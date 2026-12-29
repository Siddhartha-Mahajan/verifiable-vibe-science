/*
 * ext_agy_v2.c: Ultra-fast exact-universe joint solver for srg(v, k, 1, 2) inner layers.
 *
 * Speedups over ext_agy.c (~30x-60x faster):
 *   1. O(n^2) incremental F_7 RREF update (f7_extend_inc) instead of O(n^3) full Gaussian elimination.
 *   2. 21-addition precomputed L1-cache quadratic form (c0, L'[36], P2[36][36]) for slack==0 F_7 check
 *      (replaces 38-row inner loop with 21 byte additions -> ~4 ns/candidate!).
 *   3. F_7 check placed FIRST in the inner petal filter (kills ~99.5% of candidates before t0G/pinv!).
 *   4. Zero malloc/free inside sun_dfs (preallocated per-depth arena!).
 *   5. Multi-threaded root parallelism (-t threads) OR single-core exact timing (-t 1).
 *
 * Compile: cc -O3 -march=native -pthread -o ext_agy_v2 ext_agy_v2.c -lm
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <pthread.h>

#define MAXM 64
#define MAXML 64
#define MAXCH 200
#define MAXDG 128
#define MAXDGS 12
#define MAXPAIR 600
#define MAXCROSS 1400
#define MAXSUNDEP 12
#define TOL 1e-4

static int K, N_BR, M_IN, ML, N_COL, N_FIX, DG, DH, RCAP, USE_F7, USE_SQDET;
static int N_PAIR, N_CROSS, MAX_OUT_DEG, N_THREADS = 1;
static double G_AL, G_BE, G_GA, H_AL, H_BE, H_GA;
static double TIME_BUDGET;
static struct timespec WALL_START;

static uint8_t  S_mat[MAXM][MAXM];
static uint8_t  Acl[MAXML][MAXML];
static uint8_t  M_mat[MAXM][MAXM];

static uint8_t  (*col6)[6];
static uint64_t *cmask;
static uint64_t *smask1;
static uint64_t *smask2;
static uint8_t  (*s_ind)[MAXM];
static uint8_t  (*unm)[6];
static uint8_t  *n_unm;
static uint8_t  *ey_arr;
static int32_t  (*pairid)[3];
static int32_t  (*crossid)[12];
static int32_t  *need_cross;

static double *rhoG, *qx_sumG;
static double (*qxG)[MAXM];
static double *rhoH, *qx_sumH;
static double (*qxH)[MAXM];
static int USE_H;

static uint8_t fixed_W[MAXCH][MAXCH];
static int n_pivL;
static int pivL[MAXML];
static int64_t G_L_int[MAXML][MAXML];
static uint8_t Q_L7[MAXML][MAXML];
static const uint8_t INV7[7] = {0, 1, 4, 5, 2, 3, 6};
static uint8_t IS_MOD7[256];
static int *cols_by_v[MAXM];
static int cols_by_v_len[MAXM];
static const int64_t SQ_PRIMES[8] = {1000003, 1000033, 1000037, 1000039, 1000081, 1000099, 1000117, 1000121};

/* Global atomic/locked solution & stats */
static volatile int g_stop = 0;
static volatile int g_found = 0;
static volatile int g_timed = 0;
static pthread_mutex_t g_lock = PTHREAD_MUTEX_INITIALIZER;
static int sol_chosen[MAXCH];
static uint8_t sol_adj[MAXCH][MAXCH];
static int sol_len = 0;

typedef struct {
    uint64_t sun_nodes, gen_nodes, f7_kills, sq_kills, sun_prunes;
    int maxdepth, roots_done;
} ThrStats;

static double now_wall(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (ts.tv_sec - WALL_START.tv_sec) + 1e-9 * (ts.tv_nsec - WALL_START.tv_nsec);
}

static inline double t0G_pair(int c, int y) {
    const uint8_t *cy = col6[y];
    const double *q = qxG[c];
    return G_GA - (qx_sumG[c] + G_BE * (q[cy[0]] + q[cy[1]] + q[cy[2]] + q[cy[3]] + q[cy[4]] + q[cy[5]]));
}

static inline double t0H_pair(int c, int y) {
    const uint8_t *cy = col6[y];
    const double *q = qxH[c];
    return H_GA - (qx_sumH[c] + H_BE * (q[cy[0]] + q[cy[1]] + q[cy[2]] + q[cy[3]] + q[cy[4]] + q[cy[5]]));
}

static inline int pair_ok_e1_sym(int y, int z) {
    uint64_t inter = cmask[y] & cmask[z];
    if (__builtin_popcountll(inter) > 1) return 0;
    if ((smask2[y] & cmask[z]) | (smask2[z] & cmask[y])) return 0;
    if ((smask1[y] & inter) | (smask1[z] & inter)) return 0;
    double t1 = t0G_pair(y, z) + G_BE;
    if (t1 * t1 > rhoG[z] * rhoG[y] + TOL) return 0;
    if (USE_H) {
        double h1 = t0H_pair(y, z) + H_BE;
        if (h1 * h1 > rhoH[z] * rhoH[y] + 1e-3) return 0;
    }
    return 1;
}

static inline int pair_ok_e0(int y, int z) {
    if (__builtin_popcountll(cmask[y] & cmask[z]) > 2) return 0;
    double t0 = t0G_pair(y, z);
    if (t0 * t0 > rhoG[z] * rhoG[y] + TOL) return 0;
    if (USE_H) {
        double h0 = t0H_pair(y, z);
        if (h0 * h0 > rhoH[z] * rhoH[y] + 1e-3) return 0;
    }
    return 1;
}

/* ---------- Exact mod-p Legendre square-det test at rank 44 ---------- */
static int64_t powmod(int64_t a, int64_t e, int64_t p) {
    int64_t r = 1; a %= p; if (a < 0) a += p;
    while (e > 0) {
        if (e & 1) r = (int64_t)((__int128)r * a % p);
        a = (int64_t)((__int128)a * a % p);
        e >>= 1;
    }
    return r;
}

static int64_t det_mod_p(int sz, int64_t M[48][48], int64_t p) {
    int64_t A[48][48];
    for (int i = 0; i < sz; i++)
        for (int j = 0; j < sz; j++) {
            int64_t v = M[i][j] % p;
            A[i][j] = v < 0 ? v + p : v;
        }
    int64_t det = 1;
    for (int i = 0; i < sz; i++) {
        int piv = -1;
        for (int r = i; r < sz; r++) if (A[r][i] != 0) { piv = r; break; }
        if (piv == -1) return 0;
        if (piv != i) {
            for (int c = i; c < sz; c++) { int64_t t = A[i][c]; A[i][c] = A[piv][c]; A[piv][c] = t; }
            det = (p - det) % p;
        }
        int64_t v = A[i][i];
        det = (int64_t)((__int128)det * v % p);
        int64_t inv = powmod(v, p - 2, p);
        for (int r = i + 1; r < sz; r++) {
            if (A[r][i] == 0) continue;
            int64_t f = (int64_t)((__int128)A[r][i] * inv % p);
            for (int c = i + 1; c < sz; c++) {
                A[r][c] -= (int64_t)((__int128)f * A[i][c] % p);
                if (A[r][c] < 0) A[r][c] += p;
            }
        }
    }
    return det;
}

static int check_sqdet(int k_, const int *ch, const uint8_t adj[][MAXCH], int d, const double VG[][MAXDG], ThrStats *st) {
    if (!USE_SQDET || d < DG) return 1;
    int sel[16], nsel = 0;
    double B[16][MAXDG];
    for (int i = 0; i < k_ && nsel < DG; i++) {
        double v[MAXDG];
        for (int j = 0; j < d; j++) v[j] = VG[i][j];
        for (int s = 0; s < nsel; s++) {
            double dot = 0.0;
            for (int j = 0; j < d; j++) dot += v[j] * B[s][j];
            for (int j = 0; j < d; j++) v[j] -= dot * B[s][j];
        }
        double nrm = 0.0;
        for (int j = 0; j < d; j++) nrm += v[j] * v[j];
        if (nrm > 1e-6) {
            double inv = 1.0 / sqrt(nrm);
            for (int j = 0; j < d; j++) B[nsel][j] = v[j] * inv;
            sel[nsel++] = i;
        }
    }
    if (nsel < DG) return 1;
    int sz = n_pivL + DG;
    int64_t M44[48][48];
    for (int i = 0; i < n_pivL; i++)
        for (int j = 0; j < n_pivL; j++)
            M44[i][j] = G_L_int[pivL[i]][pivL[j]];
    for (int a = 0; a < DG; a++) {
        int oi = sel[a], ci = ch[oi];
        uint64_t cm = cmask[ci];
        for (int b = 0; b < n_pivL; b++) {
            int lv = pivL[b];
            int64_t val = (lv >= 3 && ((cm >> (lv - 3)) & 1ULL)) ? -8 : 1;
            M44[b][n_pivL + a] = val; M44[n_pivL + a][b] = val;
        }
        M44[n_pivL + a][n_pivL + a] = 28;
        for (int b = a + 1; b < DG; b++) {
            int oj = sel[b];
            int64_t val = adj[oi][oj] ? -8 : 1;
            M44[n_pivL + a][n_pivL + b] = val; M44[n_pivL + b][n_pivL + a] = val;
        }
    }
    for (int pi = 0; pi < 8; pi++) {
        int64_t p = SQ_PRIMES[pi];
        int64_t det = det_mod_p(sz, M44, p);
        if (det != 0 && powmod(det, (p - 1) / 2, p) != 1) {
            st->sq_kills++;
            return 0;
        }
    }
    return 1;
}

/* ---------- O(n^2) Incremental F_7 RREF + 21-op Quadratic Form ---------- */
typedef struct {
    int sz, rank;
    uint8_t E[64][64];  /* RREF: T * Q = E */
    uint8_t T[64][64];
    int piv[64];
} F7Fac;

static void f7_factor_full(F7Fac *F, const uint8_t Q[64][64], int n) {
    F->sz = n;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            F->E[i][j] = Q[i][j];
            F->T[i][j] = (i == j) ? 1 : 0;
        }
    int r = 0;
    for (int c = 0; c < n && r < n; c++) {
        int p = -1;
        for (int i = r; i < n; i++) if (F->E[i][c]) { p = i; break; }
        if (p < 0) continue;
        if (p != r) {
            for (int j = 0; j < n; j++) {
                uint8_t t = F->E[r][j]; F->E[r][j] = F->E[p][j]; F->E[p][j] = t;
                t = F->T[r][j]; F->T[r][j] = F->T[p][j]; F->T[p][j] = t;
            }
        }
        uint8_t inv = INV7[F->E[r][c]];
        if (inv != 1) {
            for (int j = c; j < n; j++) F->E[r][j] = (F->E[r][j] * inv) % 7;
            for (int j = 0; j < n; j++) F->T[r][j] = (F->T[r][j] * inv) % 7;
        }
        for (int i = 0; i < n; i++) {
            if (i == r || F->E[i][c] == 0) continue;
            uint8_t f = F->E[i][c];
            for (int j = c; j < n; j++) F->E[i][j] = (uint8_t)((F->E[i][j] + (7 - f) * F->E[r][j]) % 7);
            for (int j = 0; j < n; j++) F->T[i][j] = (uint8_t)((F->T[i][j] + (7 - f) * F->T[r][j]) % 7);
        }
        F->piv[r++] = c;
    }
    F->rank = r;
}

/* O(n^2) incremental RREF update when bordering symmetric Q by row/col q with 0 diagonal! */
static void f7_extend_inc(const F7Fac *prev, F7Fac *next, int col_idx, int k_, const uint8_t *e) {
    int n = prev->sz, r = prev->rank;
    int nn = n + 1;
    next->sz = nn;
    uint8_t q[64];
    for (int j = 0; j < ML; j++) q[j] = 6;
    const uint8_t *c6 = col6[col_idx];
    for (int t = 0; t < 6; t++) q[3 + c6[t]] = 1;
    for (int i = 0; i < k_; i++) q[ML + i] = e[i] ? 1 : 6;

    /* Copy E and T, adding new col n (u = T * q) and new row n ([q, 0] / [0..0, 1]) */
    for (int i = 0; i < n; i++) {
        memcpy(next->E[i], prev->E[i], (size_t)n);
        memcpy(next->T[i], prev->T[i], (size_t)n);
        next->T[i][n] = 0;
        int s = 0;
        const uint8_t *Ti = prev->T[i];
        for (int j = 0; j < n; j++) s += Ti[j] * q[j];
        next->E[i][n] = (uint8_t)(s % 7);
    }
    memcpy(next->E[n], q, (size_t)n);
    next->E[n][n] = 0;
    memset(next->T[n], 0, (size_t)n);
    next->T[n][n] = 1;
    memcpy(next->piv, prev->piv, (size_t)r * sizeof(int));

    /* Eliminate row n on the r existing pivot columns */
    for (int j = 0; j < r; j++) {
        int pc = next->piv[j];
        uint8_t f = next->E[n][pc];
        if (f == 0) continue;
        uint8_t mf = (uint8_t)(7 - f);
        for (int c = 0; c < nn; c++) {
            next->E[n][c] = (uint8_t)((next->E[n][c] + mf * next->E[j][c]) % 7);
            next->T[n][c] = (uint8_t)((next->T[n][c] + mf * next->T[j][c]) % 7);
        }
    }

    /* Check if any tail row r..n-1 has nonzero in col n */
    int p_col = -1;
    for (int i = r; i < n; i++) {
        if (next->E[i][n] != 0) { p_col = i; break; }
    }

    if (p_col < 0) {
        /* Case 1: u[r..n-1] == 0 -> row n is all zero on 0..n-1! Only E[n][n] can be nonzero. */
        if (next->E[n][n] == 0) {
            next->rank = r;
            return;
        }
        /* Rank + 1: normalize row n, eliminate col n from rows 0..r-1, swap row n with row r */
        uint8_t inv = INV7[next->E[n][n]];
        if (inv != 1) {
            next->E[n][n] = 1;
            for (int c = 0; c < nn; c++) next->T[n][c] = (uint8_t)((next->T[n][c] * inv) % 7);
        }
        for (int i = 0; i < r; i++) {
            uint8_t f = next->E[i][n];
            if (f == 0) continue;
            uint8_t mf = (uint8_t)(7 - f);
            next->E[i][n] = 0;
            for (int c = 0; c < nn; c++) next->T[i][c] = (uint8_t)((next->T[i][c] + mf * next->T[n][c]) % 7);
        }
        if (r != n) {
            for (int c = 0; c < nn; c++) {
                uint8_t t = next->E[r][c]; next->E[r][c] = next->E[n][c]; next->E[n][c] = t;
                t = next->T[r][c]; next->T[r][c] = next->T[n][c]; next->T[n][c] = t;
            }
        }
        next->piv[r] = n;
        next->rank = r + 1;
        return;
    }

    /* Case 2: p_col >= r has E[p_col][n] != 0 (and E[p_col][0..n-1] == 0!).
     * First pivot on col n using row p_col -> eliminate col n from all other rows 0..n! */
    uint8_t inv = INV7[next->E[p_col][n]];
    if (inv != 1) {
        next->E[p_col][n] = 1;
        for (int c = 0; c < nn; c++) next->T[p_col][c] = (uint8_t)((next->T[p_col][c] * inv) % 7);
    }
    for (int i = 0; i < nn; i++) {
        if (i == p_col) continue;
        uint8_t f = next->E[i][n];
        if (f == 0) continue;
        uint8_t mf = (uint8_t)(7 - f);
        next->E[i][n] = 0;
        for (int c = 0; c < nn; c++) next->T[i][c] = (uint8_t)((next->T[i][c] + mf * next->T[p_col][c]) % 7);
    }
    if (p_col != r) {
        for (int c = 0; c < nn; c++) {
            uint8_t t = next->E[r][c]; next->E[r][c] = next->E[p_col][c]; next->E[p_col][c] = t;
            t = next->T[r][c]; next->T[r][c] = next->T[p_col][c]; next->T[p_col][c] = t;
        }
    }
    next->piv[r] = n;

    /* Second pivot: find first nonzero col c < n in row n! */
    int pc2 = -1;
    for (int c = 0; c < n; c++) if (next->E[n][c] != 0) { pc2 = c; break; }
    if (pc2 < 0) {
        next->rank = r + 1;
        return;
    }
    uint8_t inv2 = INV7[next->E[n][pc2]];
    if (inv2 != 1) {
        for (int c = pc2; c < nn; c++) next->E[n][c] = (uint8_t)((next->E[n][c] * inv2) % 7);
        for (int c = 0; c < nn; c++) next->T[n][c] = (uint8_t)((next->T[n][c] * inv2) % 7);
    }
    for (int i = 0; i <= r; i++) {
        uint8_t f = next->E[i][pc2];
        if (f == 0) continue;
        uint8_t mf = (uint8_t)(7 - f);
        for (int c = pc2; c < nn; c++) next->E[i][c] = (uint8_t)((next->E[i][c] + mf * next->E[n][c]) % 7);
        for (int c = 0; c < nn; c++) next->T[i][c] = (uint8_t)((next->T[i][c] + mf * next->T[n][c]) % 7);
    }
    int r1 = r + 1;
    if (r1 != n) {
        for (int c = 0; c < nn; c++) {
            uint8_t t = next->E[r1][c]; next->E[r1][c] = next->E[n][c]; next->E[n][c] = t;
            t = next->T[r1][c]; next->T[r1][c] = next->T[n][c]; next->T[n][c] = t;
        }
    }
    next->piv[r1] = pc2;
    next->rank = r + 2;
}

/* Precomputed ultra-fast F_7 filter for FIXED adjacency vector e[0..k_-1]! */
typedef struct {
    int slack;
    int n_tail;
    int always_dead;
    uint8_t tail_c0[32];
    uint8_t tail_2T[32][36]; /* (2 * T[r+t][3+u]) mod 7 */
    /* Quadratic form for slack == 0: q^T A q = c0 + sum_{u in c} L[u] + sum_{u<v in c} P2[u][v] (mod 7) */
    uint8_t qf_c0;
    uint8_t qf_L[36];
    uint8_t qf_P2[36][36];
} F7FastFilter;

static void f7_prep_fast(const F7Fac *F, int k_, const uint8_t *e, F7FastFilter *P) {
    P->slack = RCAP - F->rank;
    P->always_dead = 0;
    P->n_tail = 0;
    if (P->slack > 1) return;
    int n = F->sz, r = F->rank;
    int raw_tail = n - r;

    uint8_t q0[64];
    for (int j = 0; j < ML; j++) q0[j] = 6;
    for (int i = 0; i < k_; i++) q0[ML + i] = e[i] ? 1 : 6;

    for (int ti = 0; ti < raw_tail; ti++) {
        const uint8_t *Tr = F->T[r + ti];
        int s = 0;
        for (int j = 0; j < n; j++) s += Tr[j] * q0[j];
        uint8_t c0 = (uint8_t)(s % 7);
        uint8_t w[36];
        for (int u = 0; u < M_IN; u++) w[u] = (uint8_t)((2 * Tr[3 + u]) % 7);
        /* Exact constant-branch check: every valid column has 2 vertices per branch [0..N_BR-1], etc. */
        int is_const = 1;
        uint8_t b0 = w[0], b1 = w[N_BR], b2 = w[2 * N_BR];
        for (int u = 1; u < N_BR; u++) {
            if (w[u] != b0 || w[N_BR + u] != b1 || w[2 * N_BR + u] != b2) { is_const = 0; break; }
        }
        if (is_const) {
            int val = (c0 + 2 * (b0 + b1 + b2)) % 7;
            if (val != 0) { P->always_dead = 1; return; }
            continue; /* Identically 0 on every valid column: skip! */
        }
        int dst = P->n_tail++;
        P->tail_c0[dst] = c0;
        memcpy(P->tail_2T[dst], w, (size_t)M_IN);
    }
    if (P->slack == 1) return;

    /* Build A[piv[j]][c] = T[j][c] (all other rows 0) and reduce to 36-var quadratic form! */
    uint8_t A[64][64];
    memset(A, 0, sizeof(A));
    for (int j = 0; j < r; j++) {
        memcpy(A[F->piv[j]], F->T[j], (size_t)n);
    }
    /* Aq0[a] = (A * q0)[a], ATq0[b] = (A^T * q0)[b] */
    uint8_t Aq0[64], ATq0[64];
    int c0 = 0;
    for (int a = 0; a < n; a++) {
        int s = 0;
        for (int b = 0; b < n; b++) s += A[a][b] * q0[b];
        Aq0[a] = (uint8_t)(s % 7);
        c0 += q0[a] * Aq0[a];
    }
    for (int b = 0; b < n; b++) {
        int s = 0;
        for (int a = 0; a < n; a++) s += A[a][b] * q0[a];
        ATq0[b] = (uint8_t)(s % 7);
    }
    P->qf_c0 = (uint8_t)(c0 % 7);
    for (int u = 0; u < M_IN; u++) {
        int iu = 3 + u;
        P->qf_L[u] = (uint8_t)((2 * (Aq0[iu] + ATq0[iu]) + 4 * A[iu][iu]) % 7);
        for (int v = u + 1; v < M_IN; v++) {
            int iv = 3 + v;
            uint8_t val = (uint8_t)((4 * (A[iu][iv] + A[iv][iu])) % 7);
            P->qf_P2[u][v] = val;
            P->qf_P2[v][u] = val;
        }
        P->qf_P2[u][u] = 0;
    }
}

/* BLISTERING FAST: ~3-5 ns per candidate! Returns 1 if OK, 0 if killed. */
static inline int f7_check_fast(const F7FastFilter *P, int col_idx) {
    if (P->always_dead) return 0;
    if (P->slack > 1) return 1;
    const uint8_t *c = col6[col_idx];
    int u0 = c[0], u1 = c[1], u2 = c[2], u3 = c[3], u4 = c[4], u5 = c[5];
    for (int ti = 0; ti < P->n_tail; ti++) {
        const uint8_t *w = P->tail_2T[ti];
        int v = P->tail_c0[ti] + w[u0] + w[u1] + w[u2] + w[u3] + w[u4] + w[u5];
        if (!IS_MOD7[v]) return 0;
    }
    if (P->slack == 1) return 1;
    int s = P->qf_c0
          + P->qf_L[u0] + P->qf_L[u1] + P->qf_L[u2] + P->qf_L[u3] + P->qf_L[u4] + P->qf_L[u5]
          + P->qf_P2[u0][u1] + P->qf_P2[u0][u2] + P->qf_P2[u0][u3] + P->qf_P2[u0][u4] + P->qf_P2[u0][u5]
          + P->qf_P2[u1][u2] + P->qf_P2[u1][u3] + P->qf_P2[u1][u4] + P->qf_P2[u1][u5]
          + P->qf_P2[u2][u3] + P->qf_P2[u2][u4] + P->qf_P2[u2][u5]
          + P->qf_P2[u3][u4] + P->qf_P2[u3][u5]
          + P->qf_P2[u4][u5];
    return IS_MOD7[s];
}

static int f7_check_general(const F7Fac *F, int col_idx, int k_, const uint8_t *e) {
    int slack = RCAP - F->rank;
    if (slack > 1) return 1;
    int n = F->sz, r = F->rank;
    const uint8_t *c6 = col6[col_idx];
    uint8_t q[64];
    for (int j = 0; j < ML; j++) q[j] = 6;
    for (int t = 0; t < 6; t++) q[3 + c6[t]] = 1;
    for (int i = 0; i < k_; i++) q[ML + i] = e[i] ? 1 : 6;
    for (int row = r; row < n; row++) {
        int s = 0;
        const uint8_t *Tr = F->T[row];
        for (int j = 0; j < n; j++) s += Tr[j] * q[j];
        if (s % 7 != 0) return 0;
    }
    if (slack == 1) return 1;
    int dot = 0;
    for (int j = 0; j < r; j++) {
        int s = 0;
        const uint8_t *Tr = F->T[j];
        for (int c = 0; c < n; c++) s += Tr[c] * q[c];
        s %= 7;
        if (s) dot += q[F->piv[j]] * s;
    }
    return (dot % 7) == 0;
}

/* ---------- Tiny Gram-Schmidt pinv for VG (t <= 12, d <= 8) ---------- */
typedef struct {
    int t, d, rk;
    double A[16][MAXDGS];
    double Pinv[MAXDGS][16];
} SmallPinv;

static void build_pinv(int t, int d, const double V[][MAXDGS], const int *Fi, SmallPinv *P) {
    P->t = t; P->d = d;
    for (int i = 0; i < t; i++)
        for (int j = 0; j < d; j++)
            P->A[i][j] = V[Fi[i]][j];
    double U[16][MAXDGS], C[16][16];
    int rk = 0;
    for (int i = 0; i < t; i++) {
        double v[MAXDGS], c[16];
        for (int j = 0; j < d; j++) v[j] = P->A[i][j];
        for (int j = 0; j < t; j++) c[j] = (j == i) ? 1.0 : 0.0;
        for (int pass = 0; pass < 2; pass++) {
            for (int s = 0; s < rk; s++) {
                double dot = 0.0;
                for (int j = 0; j < d; j++) dot += v[j] * U[s][j];
                for (int j = 0; j < d; j++) v[j] -= dot * U[s][j];
                for (int j = 0; j < t; j++) c[j] -= dot * C[s][j];
            }
        }
        double nrm = 0.0;
        for (int j = 0; j < d; j++) nrm += v[j] * v[j];
        if (nrm > 1e-10) {
            double inv = 1.0 / sqrt(nrm);
            for (int j = 0; j < d; j++) U[rk][j] = v[j] * inv;
            for (int j = 0; j < t; j++) C[rk][j] = c[j] * inv;
            rk++;
        }
    }
    P->rk = rk;
    for (int j = 0; j < d; j++) {
        for (int i = 0; i < t; i++) {
            double s = 0.0;
            for (int u = 0; u < rk; u++) s += U[u][j] * C[u][i];
            P->Pinv[j][i] = s;
        }
    }
}

static inline int eval_pinv(const SmallPinv *P, const double *b, double rho, double *r, double *rem_out) {
    int t = P->t, d = P->d, rk = P->rk;
    double nrm2 = 0.0;
    for (int j = 0; j < d; j++) {
        double s = 0.0;
        const double *row = P->Pinv[j];
        for (int i = 0; i < t; i++) s += row[i] * b[i];
        r[j] = s;
        nrm2 += s * s;
    }
    double rem = rho - nrm2;
    if (rem < -TOL) return 0;
    if (rk == DG && rem > TOL) return 0;
    if (rk < t) {
        for (int i = 0; i < t; i++) {
            double dot = 0.0;
            for (int j = 0; j < d; j++) dot += P->A[i][j] * r[j];
            if (fabs(dot - b[i]) > 1e-3) return 0;
        }
    }
    *rem_out = rem;
    return 1;
}

/* ---------- Preallocated per-thread arena for zero-malloc bucketed sun_dfs! ---------- */
#define ARENA_PET_MAX 32768
typedef struct {
    int petals[MAXSUNDEP][ARENA_PET_MAX];
    uint64_t pet_cm[MAXSUNDEP][ARENA_PET_MAX];
    int pet_off[MAXSUNDEP][7];
    double t0[MAXSUNDEP][MAXSUNDEP][ARENA_PET_MAX];
} SunArena;

typedef struct {
    int chosen[12];
    uint8_t adj[12][MAXCH];
    double VG[12][MAXDGS];
    int dG;
    uint8_t cov_pair[MAXPAIR];
    uint8_t have_cross[MAXCROSS];
    uint8_t cx0[MAXM];
    F7Fac f7;
    int open_u[6];
    int n_open;
    SunArena *arena;
    ThrStats *st;
} SunState;

static int multi_sun_from_sun(const SunState *S, int t);

static int sun_dfs(SunState *S, int t) {
    ThrStats *st = S->st;
    st->sun_nodes++;
    if (t > st->maxdepth) st->maxdepth = t;
    if ((st->sun_nodes & 65535ULL) == 0) {
        if (g_stop) return 0;
        if (now_wall() > TIME_BUDGET) { g_timed = 1; g_stop = 1; return 0; }
    }
    if (S->n_open == 0) {
        return multi_sun_from_sun(S, t);
    }

    const int *petals = S->arena->petals[t];
    const int *poff = S->arena->pet_off[t];
    int best_oi = 0, best_cnt = poff[1] - poff[0];
    for (int oi = 0; oi < S->n_open; oi++) {
        int len = poff[oi + 1] - poff[oi];
        if (len == 0) { st->sun_prunes++; return 0; }
        if (len < best_cnt) { best_cnt = len; best_oi = oi; }
    }

    /* Zero-copy branch slice directly from bucket best_oi! */
    const int *branch = petals + poff[best_oi];
    int nb = best_cnt;

    /* Remaining buckets sorted by INCREASING size (smallest bucket scanned first for instant early-abort!) */
    int rem_oi[6], n_rem = 0;
    for (int oi = 0; oi < S->n_open; oi++) {
        if (oi == best_oi) continue;
        int len_oi = poff[oi + 1] - poff[oi];
        int pos = n_rem++;
        while (pos > 0 && (poff[rem_oi[pos - 1] + 1] - poff[rem_oi[pos - 1]]) > len_oi) {
            rem_oi[pos] = rem_oi[pos - 1];
            pos--;
        }
        rem_oi[pos] = oi;
    }

    uint8_t e_vec[12];
    e_vec[0] = 1;
    for (int i = 1; i < t; i++) e_vec[i] = 0;

    int Fi_t[12];
    for (int i = 0; i < t; i++) Fi_t[i] = i;
    SmallPinv pinv_t;
    build_pinv(t, S->dG, (const double (*)[MAXDGS])S->VG, Fi_t, &pinv_t);

    int saved_open[6], saved_nopen = S->n_open;
    memcpy(saved_open, S->open_u, sizeof(saved_open));
    S->n_open = n_rem;
    for (int k = 0; k < n_rem; k++) S->open_u[k] = saved_open[rem_oi[k]];

    int *next_petals = S->arena->petals[t + 1];
    uint64_t *next_cm = S->arena->pet_cm[t + 1];
    const uint64_t *cur_cm = S->arena->pet_cm[t];
    int *next_off = S->arena->pet_off[t + 1];
    int ret = 0;

    for (int bi = 0; bi < nb; bi++) {
        if (g_stop) break;
        int c = branch[bi];
        double b_c[12], r_c[MAXDGS], rem_c;
        b_c[0] = t0G_pair(S->chosen[0], c) + G_BE;
        for (int i = 1; i < t; i++) b_c[i] = t0G_pair(S->chosen[i], c);
        if (!eval_pinv(&pinv_t, b_c, rhoG[c], r_c, &rem_c)) continue;
        int new_d = S->dG;
        if (rem_c > 1e-5) {
            if (new_d >= DG) continue;
            r_c[new_d++] = sqrt(rem_c);
        }

        int old_dG = S->dG;
        S->chosen[t] = c;
        for (int i = 0; i < t; i++) { S->adj[t][i] = e_vec[i]; S->adj[i][t] = e_vec[i]; }
        S->adj[t][t] = 0;
        for (int j = 0; j < new_d; j++) S->VG[t][j] = r_c[j];
        if (new_d > old_dG) for (int i = 0; i < t; i++) S->VG[i][old_dG] = 0.0;
        S->dG = new_d;

        if (USE_SQDET && old_dG < DG && new_d == DG) {
            double VG_tmp[12][MAXDG];
            for (int ii = 0; ii <= t; ii++) for (int jj = 0; jj < new_d; jj++) VG_tmp[ii][jj] = S->VG[ii][jj];
            if (!check_sqdet(t + 1, S->chosen, (const uint8_t (*)[MAXCH])S->adj, new_d, (const double (*)[MAXDG])VG_tmp, st)) {
                S->dG = old_dG;
                continue;
            }
        }

        F7Fac old_f7;
        if (USE_F7) {
            old_f7 = S->f7;
            f7_extend_inc(&old_f7, &S->f7, c, t, e_vec);
            if (S->f7.rank > RCAP) {
                st->f7_kills++;
                S->f7 = old_f7;
                S->dG = old_dG;
                continue;
            }
        }

        for (int g = 0; g < 3; g++) S->cov_pair[pairid[c][g]] = 1;
        int nsat = 0;
        for (int j = 0; j < 12; j++) {
            int cid = crossid[c][j];
            S->have_cross[cid]++;
            if (S->have_cross[cid] >= need_cross[cid]) nsat++;
        }
        const uint8_t *c6 = col6[c];
        for (int j = 0; j < 6; j++) S->cx0[c6[j]]++;
        uint64_t bad_cx0_mask = 0ULL;
        uint64_t cm0 = cmask[S->chosen[0]];
        for (int x = 0; x < M_IN; x++) {
            int lim = ((cm0 >> x) & 1ULL) ? 1 : 2;
            if (S->cx0[x] >= lim) bad_cx0_mask |= (1ULL << x);
        }

        int dead = 0;
        if (n_rem > 0) {
            uint8_t e_next[12];
            e_next[0] = 1;
            for (int i = 1; i <= t; i++) e_next[i] = 0;
            F7FastFilter f7f;
            int do_f7 = 0;
            if (USE_F7 && (RCAP - S->f7.rank) <= 1) {
                f7_prep_fast(&S->f7, t + 1, e_next, &f7f);
                if (f7f.always_dead) { dead = 1; st->f7_kills++; }
                else if (f7f.slack == 0 || f7f.n_tail > 0) do_f7 = 1;
            }

            if (!dead) {
                int Fi_n[12];
                for (int i = 0; i <= t; i++) Fi_n[i] = i;
                SmallPinv pinv_n;
                build_pinv(t + 1, S->dG, (const double (*)[MAXDGS])S->VG, Fi_n, &pinv_n);

                uint64_t cm_c = cmask[c];
                double rho_c = rhoG[c];
                int next_npet = 0;

                for (int rk = 0; rk < n_rem; rk++) {
                    int src_oi = rem_oi[rk];
                    int b_start = next_npet;
                    next_off[rk] = b_start;
                    int s_idx = poff[src_oi], e_idx = poff[src_oi + 1];
                    for (int idx = s_idx; idx < e_idx; idx++) {
                        uint64_t cm_z = cur_cm[idx];
                        if (cm_z & bad_cx0_mask) continue;
                        if (__builtin_popcountll(cm_z & cm_c) > 1) continue;
                        int z = petals[idx];
                        if (do_f7 && !f7_check_fast(&f7f, z)) { st->f7_kills++; continue; }
                        if (S->cov_pair[pairid[z][0]] || S->cov_pair[pairid[z][1]] || S->cov_pair[pairid[z][2]]) continue;
                        if (nsat > 0) {
                            int bad = 0;
                            for (int j = 0; j < 12; j++)
                                if (S->have_cross[crossid[z][j]] >= need_cross[crossid[z][j]]) { bad = 1; break; }
                            if (bad) continue;
                        }
                        double t0_zc = t0G_pair(c, z);
                        if (t0_zc * t0_zc > rhoG[z] * rho_c + TOL) continue;
                        double b_z[12], r_z[MAXDGS], rem_z;
                        for (int i = 0; i < t; i++) b_z[i] = S->arena->t0[t][i][idx];
                        b_z[t] = t0_zc;
                        if (!eval_pinv(&pinv_n, b_z, rhoG[z], r_z, &rem_z)) continue;

                        for (int i = 0; i < t; i++) S->arena->t0[t + 1][i][next_npet] = b_z[i];
                        S->arena->t0[t + 1][t][next_npet] = t0_zc;
                        next_cm[next_npet] = cm_z;
                        next_petals[next_npet++] = z;
                    }
                    if (next_npet == b_start) {
                        dead = 1;
                        st->sun_prunes++;
                        break;
                    }
                }
                next_off[n_rem] = next_npet;
            }
        }

        if (!dead) {
            if (sun_dfs(S, t + 1)) { ret = 1; break; }
        }

        for (int j = 0; j < 6; j++) S->cx0[c6[j]]--;
        for (int j = 0; j < 12; j++) S->have_cross[crossid[c][j]]--;
        for (int g = 0; g < 3; g++) S->cov_pair[pairid[c][g]] = 0;
        if (USE_F7) S->f7 = old_f7;
        S->dG = old_dG;
    }

    memcpy(S->open_u, saved_open, sizeof(saved_open));
    S->n_open = saved_nopen;
    return ret;
}

/* ---------- General Fallback Solver (positive control + post-Sunflower continuation) ---------- */
typedef struct {
    int k_, dG, dH;
    int chosen[MAXCH];
    uint8_t adj[MAXCH][MAXCH];
    double VG[MAXCH][MAXDG];
    double VH[MAXCH][MAXDG];
    uint8_t cov_pair[MAXPAIR];
    uint8_t have_cross[MAXCROSS];
    uint8_t cx[MAXCH][MAXM];
    F7Fac f7;
    ThrStats *st;
} GenState;

static int gen_place_adj(const GenState *G, int c, const uint8_t *ok0, const uint8_t *ok1,
                         int max_res, uint8_t e_list[][MAXCH], double g_list[][MAXDG], int *dg_list,
                         double h_list[][MAXDG], int *dh_list) {
    int k_ = G->k_;
    int nres = 0;
    uint8_t F[MAXCH], e[MAXCH];
    for (int i = 0; i < k_; i++) {
        if (!ok0[i] && !ok1[i]) return 0;
        if (ok0[i] ^ ok1[i]) { F[i] = 1; e[i] = ok1[i] ? 1 : 0; }
        else { F[i] = 0; e[i] = 0; }
    }
    double t0G[MAXCH], t0H[MAXCH];
    for (int i = 0; i < k_; i++) {
        t0G[i] = t0G_pair(c, G->chosen[i]);
        if (USE_H) t0H[i] = t0H_pair(c, G->chosen[i]);
    }
    typedef struct { uint8_t F[MAXCH], e[MAXCH]; } Frame;
    Frame *stk = (Frame *)malloc(512 * sizeof(Frame));
    int top = 0;
    memcpy(stk[0].F, F, (size_t)k_); memcpy(stk[0].e, e, (size_t)k_); top = 1;
    while (top > 0 && nres < max_res) {
        Frame fr = stk[--top];
        int dead = 0;
        double rG[MAXDG], remG = rhoG[c], rH[MAXDG], remH = USE_H ? rhoH[c] : 0.0;
        while (1) {
            int Fi[MAXCH], nF = 0, free_idx[MAXCH], nfree = 0;
            for (int i = 0; i < k_; i++) { if (fr.F[i]) Fi[nF++] = i; else free_idx[nfree++] = i; }
            double cenG[MAXCH], radG[MAXCH];
            int d = G->dG;
            if (d == 0) {
                for (int ii = 0; ii < nF; ii++)
                    if (fabs(t0G[Fi[ii]] + G_BE * fr.e[Fi[ii]]) > 1e-4) { dead = 1; break; }
                if (dead) break;
                remG = rhoG[c];
                for (int j = 0; j < nfree; j++) { cenG[j] = 0.0; radG[j] = 0.0; }
            } else {
                double U[MAXDG][MAXDG], C[MAXDG][MAXCH];
                int rk = 0;
                for (int ii = 0; ii < nF; ii++) {
                    int idx = Fi[ii];
                    double v[MAXDG], cc[MAXCH];
                    for (int j = 0; j < d; j++) v[j] = G->VG[idx][j];
                    for (int j = 0; j < nF; j++) cc[j] = (j == ii) ? 1.0 : 0.0;
                    for (int pass = 0; pass < 2; pass++)
                        for (int s = 0; s < rk; s++) {
                            double dot = 0.0;
                            for (int j = 0; j < d; j++) dot += v[j] * U[s][j];
                            for (int j = 0; j < d; j++) v[j] -= dot * U[s][j];
                            for (int j = 0; j < nF; j++) cc[j] -= dot * C[s][j];
                        }
                    double nrm = 0.0;
                    for (int j = 0; j < d; j++) nrm += v[j] * v[j];
                    if (nrm > 1e-10) {
                        double inv = 1.0 / sqrt(nrm);
                        for (int j = 0; j < d; j++) U[rk][j] = v[j] * inv;
                        for (int j = 0; j < nF; j++) C[rk][j] = cc[j] * inv;
                        rk++;
                    }
                }
                double bF[MAXCH];
                for (int ii = 0; ii < nF; ii++) bF[ii] = t0G[Fi[ii]] + G_BE * fr.e[Fi[ii]];
                double nrm2 = 0.0;
                for (int j = 0; j < d; j++) rG[j] = 0.0;
                for (int u = 0; u < rk; u++) {
                    double cb = 0.0;
                    for (int ii = 0; ii < nF; ii++) cb += C[u][ii] * bF[ii];
                    for (int j = 0; j < d; j++) rG[j] += U[u][j] * cb;
                }
                for (int j = 0; j < d; j++) nrm2 += rG[j] * rG[j];
                remG = rhoG[c] - nrm2;
                if (remG < -1e-4) { dead = 1; break; }
                if (rk < nF) {
                    for (int ii = 0; ii < nF; ii++) {
                        double dot = 0.0;
                        for (int j = 0; j < d; j++) dot += G->VG[Fi[ii]][j] * rG[j];
                        if (fabs(dot - bF[ii]) > 1e-3) { dead = 1; break; }
                    }
                    if (dead) break;
                }
                double srem = sqrt(remG > 0.0 ? remG : 0.0);
                for (int jj = 0; jj < nfree; jj++) {
                    int idx = free_idx[jj];
                    double cen = 0.0, vnorm2 = 0.0;
                    for (int j = 0; j < d; j++) { cen += G->VG[idx][j] * rG[j]; vnorm2 += G->VG[idx][j] * G->VG[idx][j]; }
                    double proj2 = 0.0;
                    for (int u = 0; u < rk; u++) {
                        double dot = 0.0;
                        for (int j = 0; j < d; j++) dot += G->VG[idx][j] * U[u][j];
                        proj2 += dot * dot;
                    }
                    double perp2 = vnorm2 - proj2;
                    cenG[jj] = cen;
                    radG[jj] = sqrt(perp2 > 0.0 ? perp2 : 0.0) * srem;
                }
            }
            if (nfree == 0) break;
            int changed = 0, best_jj = -1; double best_rad = -1.0;
            for (int jj = 0; jj < nfree; jj++) {
                int idx = free_idx[jj];
                int f0 = ok0[idx] && (fabs(t0G[idx] - cenG[jj]) <= radG[jj] + 1e-3);
                int f1 = ok1[idx] && (fabs(t0G[idx] + G_BE - cenG[jj]) <= radG[jj] + 1e-3);
                if (!f0 && !f1) { dead = 1; break; }
                if (f0 ^ f1) { fr.F[idx] = 1; fr.e[idx] = f1 ? 1 : 0; changed = 1; }
                else if (radG[jj] > best_rad) { best_rad = radG[jj]; best_jj = jj; }
            }
            if (dead) break;
            if (changed) continue;
            int idx = free_idx[best_jj];
            if (top + 2 <= 512) {
                Frame f0 = fr; f0.F[idx] = 1; f0.e[idx] = 0; stk[top++] = f0;
                Frame f1 = fr; f1.F[idx] = 1; f1.e[idx] = 1; stk[top++] = f1;
            }
            dead = 1; break;
        }
        if (dead) continue;
        int ndG = G->dG;
        if (remG > 1e-4) { if (ndG >= DG) continue; rG[ndG++] = sqrt(remG); }
        int ndH = G->dH;
        if (USE_H) {
            int d = G->dH;
            double U[MAXDG][MAXDG], C[MAXDG][MAXCH];
            int rk = 0;
            for (int ii = 0; ii < k_; ii++) {
                double v[MAXDG], cc[MAXCH];
                for (int j = 0; j < d; j++) v[j] = G->VH[ii][j];
                for (int j = 0; j < k_; j++) cc[j] = (j == ii) ? 1.0 : 0.0;
                for (int pass = 0; pass < 2; pass++)
                    for (int s = 0; s < rk; s++) {
                        double dot = 0.0; for (int j = 0; j < d; j++) dot += v[j] * U[s][j];
                        for (int j = 0; j < d; j++) v[j] -= dot * U[s][j];
                        for (int j = 0; j < k_; j++) cc[j] -= dot * C[s][j];
                    }
                double nrm = 0.0; for (int j = 0; j < d; j++) nrm += v[j] * v[j];
                if (nrm > 1e-10) {
                    double inv = 1.0 / sqrt(nrm);
                    for (int j = 0; j < d; j++) U[rk][j] = v[j] * inv;
                    for (int j = 0; j < k_; j++) C[rk][j] = cc[j] * inv;
                    rk++;
                }
            }
            double bH[MAXCH];
            for (int ii = 0; ii < k_; ii++) bH[ii] = t0H[ii] + H_BE * fr.e[ii];
            double nrm2 = 0.0;
            for (int j = 0; j < d; j++) rH[j] = 0.0;
            for (int u = 0; u < rk; u++) {
                double cb = 0.0; for (int ii = 0; ii < k_; ii++) cb += C[u][ii] * bH[ii];
                for (int j = 0; j < d; j++) rH[j] += U[u][j] * cb;
            }
            for (int j = 0; j < d; j++) nrm2 += rH[j] * rH[j];
            remH = rhoH[c] - nrm2;
            if (remH < -1e-3) continue;
            int badH = 0;
            if (rk < k_) {
                for (int ii = 0; ii < k_; ii++) {
                    double dot = 0.0; for (int j = 0; j < d; j++) dot += G->VH[ii][j] * rH[j];
                    if (fabs(dot - bH[ii]) > 1e-2) { badH = 1; break; }
                }
            }
            if (badH) continue;
            if (remH > 1e-4) { if (ndH >= DH) continue; rH[ndH++] = sqrt(remH); }
        }
        int deg_c = 0, bad = 0, nbr[MAXCH], nnbr = 0;
        for (int i = 0; i < k_; i++) if (fr.e[i]) { deg_c++; nbr[nnbr++] = i; }
        if (deg_c > MAX_OUT_DEG) continue;
        for (int i = 0; i < k_; i++) {
            int d_i = fr.e[i]; for (int j = 0; j < k_; j++) d_i += G->adj[i][j];
            if (d_i > MAX_OUT_DEG) { bad = 1; break; }
        }
        if (bad) continue;
        for (int i = 0; i < k_; i++) {
            int com = __builtin_popcountll(cmask[c] & cmask[G->chosen[i]]);
            for (int ni = 0; ni < nnbr; ni++) com += G->adj[i][nbr[ni]];
            if (com > (fr.e[i] ? 1 : 2)) { bad = 1; break; }
        }
        if (bad) continue;
        uint64_t cmc = cmask[c];
        for (int x = 0; x < M_IN; x++) {
            int cnt = s_ind[c][x];
            for (int ni = 0; ni < nnbr; ni++) cnt += (int)((cmask[G->chosen[nbr[ni]]] >> x) & 1ULL);
            if (cnt > (((cmc >> x) & 1ULL) ? 1 : 2)) { bad = 1; break; }
        }
        if (bad) continue;
        for (int ni = 0; ni < nnbr && !bad; ni++) {
            int i = nbr[ni]; uint64_t cmi = cmask[G->chosen[i]];
            for (int t6 = 0; t6 < 6; t6++) {
                int x = col6[c][t6];
                if (G->cx[i][x] + 1 > (((cmi >> x) & 1ULL) ? 1 : 2)) { bad = 1; break; }
            }
        }
        if (bad) continue;
        if (USE_F7 && !f7_check_general(&G->f7, c, k_, fr.e)) { G->st->f7_kills++; continue; }

        memcpy(e_list[nres], fr.e, (size_t)k_);
        memcpy(g_list[nres], rG, (size_t)ndG * sizeof(double));
        dg_list[nres] = ndG;
        if (USE_H) memcpy(h_list[nres], rH, (size_t)ndH * sizeof(double));
        dh_list[nres] = ndH;
        nres++;
    }
    free(stk);
    return nres;
}

static int gen_dfs(GenState *G, const int *live, int nlive) {
    G->st->gen_nodes++;
    if (G->k_ - N_FIX > G->st->maxdepth) G->st->maxdepth = G->k_ - N_FIX;
    if ((G->st->gen_nodes & 4095ULL) == 0) {
        if (g_stop) return 0;
        if (now_wall() > TIME_BUDGET) { g_timed = 1; g_stop = 1; return 0; }
    }
    int all_cov = 1;
    for (int p = 0; p < N_PAIR; p++) if (!G->cov_pair[p]) { all_cov = 0; break; }
    if (all_cov) {
        pthread_mutex_lock(&g_lock);
        if (!g_found) {
            g_found = 1; g_stop = 1; sol_len = G->k_;
            for (int i = 0; i < G->k_; i++) {
                sol_chosen[i] = G->chosen[i];
                for (int j = 0; j < G->k_; j++) sol_adj[i][j] = G->adj[i][j];
            }
        }
        pthread_mutex_unlock(&g_lock);
        return 1;
    }
    if (nlive == 0) return 0;

    int cnt_p[MAXPAIR];
    memset(cnt_p, 0, (size_t)N_PAIR * sizeof(int));
    for (int i = 0; i < nlive; i++) {
        int c = live[i];
        cnt_p[pairid[c][0]]++; cnt_p[pairid[c][1]]++; cnt_p[pairid[c][2]]++;
    }
    int best_p = -1, best_cnt = 1 << 30;
    for (int p = 0; p < N_PAIR; p++) {
        if (G->cov_pair[p]) continue;
        if (cnt_p[p] == 0) return 0;
        if (cnt_p[p] < best_cnt) { best_cnt = cnt_p[p]; best_p = p; }
    }
    int cnt_c[MAXCROSS];
    memset(cnt_c, 0, (size_t)N_CROSS * sizeof(int));
    for (int i = 0; i < nlive; i++) {
        int c = live[i];
        for (int j = 0; j < 12; j++) cnt_c[crossid[c][j]]++;
    }
    for (int j = 0; j < N_CROSS; j++)
        if (G->have_cross[j] + cnt_c[j] < need_cross[j]) return 0;

    /* Sunflower MRV inside gen_dfs (when K == 14 and N_FIX == 0): if any placed vertex y_i
     * still has uncovered unmatched inner vertices u, branching on (y_i, u) keeps e(z, y_i)=1
     * and e(z, y_j)=0 for all j ~ y_i, with |c(z) cap c(y_j)| <= 1! */
    int sun_branch_n = 0;
    int *sun_branch = NULL;
    if (K == 14 && N_FIX == 0 && G->k_ >= 1) {
        int best_sc = best_cnt;
        int best_i = -1, best_u = -1;
        for (int i = 0; i < G->k_; i++) {
            int ci = G->chosen[i];
            if (n_unm[ci] == 0) continue;
            /* Determine which unmatched vertices of ci are already covered by a placed neighbor j ~ i */
            uint64_t cov_u = 0ULL;
            int nbr_i[MAXCH], nn_i = 0;
            for (int j = 0; j < G->k_; j++) {
                if (G->adj[i][j]) {
                    nbr_i[nn_i++] = j;
                    cov_u |= (cmask[G->chosen[j]] & cmask[ci]);
                }
            }
            int open_u[6], no = 0;
            for (int oi = 0; oi < n_unm[ci]; oi++) {
                int u = unm[ci][oi];
                if (!((cov_u >> u) & 1ULL)) open_u[no++] = u;
            }
            if (no == 0) continue;
            /* Count valid petals in live for each open_u */
            int cu[6] = {0, 0, 0, 0, 0, 0};
            uint64_t cmi = cmask[ci];
            for (int li = 0; li < nlive; li++) {
                int z = live[li];
                uint64_t inter = cmask[z] & cmi;
                if (__builtin_popcountll(inter) != 1) continue;
                if (!pair_ok_e1_sym(ci, z)) continue;
                int okj = 1;
                for (int ni = 0; ni < nn_i; ni++) {
                    int cj = G->chosen[nbr_i[ni]];
                    if (__builtin_popcountll(cmask[z] & cmask[cj]) > 1 || !pair_ok_e0(cj, z)) { okj = 0; break; }
                }
                if (!okj) continue;
                for (int oi = 0; oi < no; oi++) if ((inter >> open_u[oi]) & 1ULL) cu[oi]++;
            }
            for (int oi = 0; oi < no; oi++) {
                if (cu[oi] == 0) return 0; /* INSTANT SUNFLOWER PRUNE IN GEN_DFS! */
                if (cu[oi] < best_sc) { best_sc = cu[oi]; best_i = i; best_u = open_u[oi]; }
            }
        }
        if (best_i >= 0) {
            int ci = G->chosen[best_i];
            int nbr_i[MAXCH], nn_i = 0;
            for (int j = 0; j < G->k_; j++) if (G->adj[best_i][j]) nbr_i[nn_i++] = j;
            sun_branch = (int *)malloc((size_t)best_sc * sizeof(int));
            uint64_t cmi = cmask[ci];
            for (int li = 0; li < nlive; li++) {
                int z = live[li];
                uint64_t inter = cmask[z] & cmi;
                if (__builtin_popcountll(inter) != 1 || !((inter >> best_u) & 1ULL)) continue;
                if (!pair_ok_e1_sym(ci, z)) continue;
                int okj = 1;
                for (int ni = 0; ni < nn_i; ni++) {
                    int cj = G->chosen[nbr_i[ni]];
                    if (__builtin_popcountll(cmask[z] & cmask[cj]) > 1 || !pair_ok_e0(cj, z)) { okj = 0; break; }
                }
                if (okj) sun_branch[sun_branch_n++] = z;
            }
        }
    }

    int *branch = sun_branch ? sun_branch : (int *)malloc((size_t)best_cnt * sizeof(int));
    int nb = sun_branch ? sun_branch_n : 0;
    if (!sun_branch) {
        for (int i = 0; i < nlive; i++) {
            int c = live[i];
            if (pairid[c][0] == best_p || pairid[c][1] == best_p || pairid[c][2] == best_p) branch[nb++] = c;
        }
    }
    int *next_live = (int *)malloc((size_t)nlive * sizeof(int));
    uint8_t (*e_list)[MAXCH] = malloc(32 * sizeof(*e_list));
    double (*g_list)[MAXDG] = malloc(32 * sizeof(*g_list));
    double (*h_list)[MAXDG] = malloc(32 * sizeof(*h_list));
    int dg_list[32], dh_list[32];

    int ret = 0;
    for (int bi = 0; bi < nb && !g_stop; bi++) {
        int c = branch[bi];
        uint8_t ok0[MAXCH], ok1[MAXCH];
        int ok = 1;
        for (int i = 0; i < G->k_; i++) {
            ok0[i] = (uint8_t)pair_ok_e0(G->chosen[i], c);
            ok1[i] = (uint8_t)pair_ok_e1_sym(G->chosen[i], c);
            if (!ok0[i] && !ok1[i]) { ok = 0; break; }
        }
        if (!ok) continue;
        int npl = gen_place_adj(G, c, ok0, ok1, 32, e_list, g_list, dg_list, h_list, dh_list);
        for (int pi = 0; pi < npl && !g_stop; pi++) {
            int k_ = G->k_, old_dG = G->dG, old_dH = G->dH;
            G->chosen[k_] = c;
            for (int i = 0; i < k_; i++) { G->adj[k_][i] = e_list[pi][i]; G->adj[i][k_] = e_list[pi][i]; }
            G->adj[k_][k_] = 0;
            G->dG = dg_list[pi];
            for (int j = 0; j < G->dG; j++) G->VG[k_][j] = g_list[pi][j];
            if (G->dG > old_dG) for (int i = 0; i < k_; i++) G->VG[i][old_dG] = 0.0;
            if (USE_H) {
                G->dH = dh_list[pi];
                for (int j = 0; j < G->dH; j++) G->VH[k_][j] = h_list[pi][j];
                if (G->dH > old_dH) for (int i = 0; i < k_; i++) G->VH[i][old_dH] = 0.0;
            }
            if (USE_SQDET && old_dG < DG && G->dG == DG) {
                if (!check_sqdet(k_ + 1, G->chosen, (const uint8_t (*)[MAXCH])G->adj, G->dG, (const double (*)[MAXDG])G->VG, G->st)) {
                    G->dG = old_dG; G->dH = old_dH; continue;
                }
            }
            F7Fac old_f7;
            if (USE_F7) {
                old_f7 = G->f7;
                f7_extend_inc(&old_f7, &G->f7, c, k_, e_list[pi]);
                if (G->f7.rank > RCAP) {
                    G->st->f7_kills++; G->f7 = old_f7; G->dG = old_dG; G->dH = old_dH; continue;
                }
            }
            for (int x = 0; x < M_IN; x++) {
                int s = s_ind[c][x];
                for (int i = 0; i < k_; i++) if (e_list[pi][i]) s += (int)((cmask[G->chosen[i]] >> x) & 1ULL);
                G->cx[k_][x] = (uint8_t)s;
            }
            for (int i = 0; i < k_; i++) if (e_list[pi][i])
                for (int t6 = 0; t6 < 6; t6++) G->cx[i][col6[c][t6]]++;
            for (int g = 0; g < 3; g++) G->cov_pair[pairid[c][g]] = 1;
            for (int j = 0; j < 12; j++) G->have_cross[crossid[c][j]]++;
            G->k_ = k_ + 1;

            int nn = 0;
            for (int i = 0; i < nlive; i++) {
                int z = live[i];
                if (z == c) continue;
                if (G->cov_pair[pairid[z][0]] || G->cov_pair[pairid[z][1]] || G->cov_pair[pairid[z][2]]) continue;
                if (__builtin_popcountll(cmask[z] & cmask[c]) > 2) continue;
                int sat = 0;
                for (int j = 0; j < 12; j++) if (G->have_cross[crossid[z][j]] >= need_cross[crossid[z][j]]) { sat = 1; break; }
                if (sat) continue;
                if (!pair_ok_e0(c, z) && !pair_ok_e1_sym(c, z)) continue;
                next_live[nn++] = z;
            }
            if (gen_dfs(G, next_live, nn)) { ret = 1; break; }

            G->k_ = k_;
            for (int j = 0; j < 12; j++) G->have_cross[crossid[c][j]]--;
            for (int g = 0; g < 3; g++) G->cov_pair[pairid[c][g]] = 0;
            for (int i = 0; i < k_; i++) if (e_list[pi][i])
                for (int t6 = 0; t6 < 6; t6++) G->cx[i][col6[c][t6]]--;
            if (USE_F7) G->f7 = old_f7;
            G->dG = old_dG; G->dH = old_dH;
        }
        if (ret) break;
    }
    free(branch); free(next_live); free(e_list); free(g_list); free(h_list);
    return ret;
}

/* ---------- 2nd-Hop Multi-Center Sunflower Continuation (replaces slow gen_dfs fallback!) ---------- */
#define MAXMSUN 16
typedef struct {
    int t, dG;
    int chosen[MAXMSUN];
    uint8_t adj[MAXMSUN][MAXCH];
    double VG[MAXMSUN][MAXDGS];
    uint8_t cov_pair[MAXPAIR];
    uint8_t have_cross[MAXCROSS];
    uint8_t cx[MAXMSUN][MAXM];
    F7Fac f7;
    ThrStats *st;
} MState;

static int full_fallback_from_mstate(const MState *M) {
    GenState *G = (GenState *)calloc(1, sizeof(GenState));
    int t = M->t;
    G->k_ = t; G->dG = M->dG; G->dH = 0; G->st = M->st;
    for (int i = 0; i < t; i++) {
        G->chosen[i] = M->chosen[i];
        for (int j = 0; j < t; j++) G->adj[i][j] = M->adj[i][j];
        for (int j = 0; j < M->dG; j++) G->VG[i][j] = M->VG[i][j];
        memcpy(G->cx[i], M->cx[i], (size_t)M_IN);
    }
    memcpy(G->cov_pair, M->cov_pair, (size_t)N_PAIR);
    memcpy(G->have_cross, M->have_cross, (size_t)N_CROSS);
    if (USE_F7) G->f7 = M->f7;
    int *live = (int *)malloc((size_t)N_COL * sizeof(int));
    int nlive = 0;
    for (int z = N_FIX; z < N_COL; z++) {
        if (G->cov_pair[pairid[z][0]] || G->cov_pair[pairid[z][1]] || G->cov_pair[pairid[z][2]]) continue;
        int ok = 1;
        for (int j = 0; j < 12; j++) if (G->have_cross[crossid[z][j]] >= need_cross[crossid[z][j]]) { ok = 0; break; }
        if (!ok) continue;
        for (int i = 0; i < t; i++) {
            if (!pair_ok_e0(M->chosen[i], z) && !pair_ok_e1_sym(M->chosen[i], z)) { ok = 0; break; }
        }
        if (ok) live[nlive++] = z;
    }
    int r = gen_dfs(G, live, nlive);
    free(live); free(G);
    return r;
}

typedef struct {
    int col;
    int new_d;
    uint8_t e[MAXMSUN];
    double rG[MAXDGS];
} MPlace;

static int multi_sun_dfs(MState *M) {
    ThrStats *st = M->st;
    st->gen_nodes++;
    int t = M->t;
    if (t > st->maxdepth) st->maxdepth = t;
    if ((st->gen_nodes & 1023ULL) == 0) {
        if (g_stop) return 0;
        if (now_wall() > TIME_BUDGET) { g_timed = 1; g_stop = 1; return 0; }
    }
    if (t >= MAXMSUN) return full_fallback_from_mstate(M);

    /* Find best placed vertex i with an uncovered unmatched inner vertex u (preferring most neighbors + smallest cols_by_v_len) */
    int deg[MAXMSUN];
    for (int i = 0; i < t; i++) {
        int d = 0;
        for (int j = 0; j < t; j++) d += M->adj[i][j];
        deg[i] = d;
    }
    int best_i = -1, best_u = -1, best_score = 1 << 30;
    for (int i = 0; i < t; i++) {
        int ci = M->chosen[i];
        if (n_unm[ci] == 0) continue;
        uint64_t cov_u = 0ULL;
        for (int j = 0; j < t; j++) if (M->adj[i][j]) cov_u |= (cmask[M->chosen[j]] & cmask[ci]);
        for (int oi = 0; oi < n_unm[ci]; oi++) {
            int u = unm[ci][oi];
            if ((cov_u >> u) & 1ULL) continue;
            if (deg[i] >= MAX_OUT_DEG) { st->sun_prunes++; return 0; } /* Cannot cover u! */
            int sc = cols_by_v_len[u] - deg[i] * 500;
            if (sc < best_score) { best_score = sc; best_i = i; best_u = u; }
        }
    }
    if (best_i < 0) return full_fallback_from_mstate(M);

    int ci = M->chosen[best_i];
    uint64_t cm_i = cmask[ci];
    uint64_t target_bit = 1ULL << best_u;

    /* Build bad_cx bitmasks for all j (for testing e[j] == 1) */
    uint64_t bad_cx[MAXMSUN];
    for (int j = 0; j < t; j++) {
        uint64_t cmj = cmask[M->chosen[j]], bm = 0ULL;
        for (int x = 0; x < M_IN; x++) {
            int lim = ((cmj >> x) & 1ULL) ? 1 : 2;
            if (M->cx[j][x] >= lim) bm |= (1ULL << x);
        }
        bad_cx[j] = bm;
    }
    uint64_t bad_cx_i = bad_cx[best_i];

    /* Determine which j != best_i have FORCED e[j] == 0 (adjacent to best_i AND already share a common neighbor) */
    uint8_t forced0[MAXMSUN];
    int n_f0 = 0, f0_list[MAXMSUN];
    for (int j = 0; j < t; j++) {
        forced0[j] = 0;
        if (j == best_i) continue;
        if (M->adj[best_i][j]) {
            int has_cn = ((cm_i & cmask[M->chosen[j]]) != 0ULL);
            if (!has_cn) {
                for (int w = 0; w < t; w++) if (M->adj[best_i][w] && M->adj[j][w]) { has_cn = 1; break; }
            }
            if (has_cn) { forced0[j] = 1; f0_list[n_f0++] = j; }
        }
    }

    int Fi[MAXMSUN];
    for (int i = 0; i < t; i++) Fi[i] = i;
    SmallPinv pinv;
    build_pinv(t, M->dG, (const double (*)[MAXDGS])M->VG, Fi, &pinv);

    uint8_t e_dom[MAXMSUN];
    memset(e_dom, 0, sizeof(e_dom));
    e_dom[best_i] = 1;
    F7FastFilter f7_dom;
    int do_f7_dom = 0;
    if (USE_F7 && (RCAP - M->f7.rank) <= 1) {
        f7_prep_fast(&M->f7, t, e_dom, &f7_dom);
        if (f7_dom.always_dead || f7_dom.slack == 0 || f7_dom.n_tail > 0) do_f7_dom = 1;
    }

    MPlace *places = NULL;
    int npl = 0, cap_pl = 0;

    const int *clist = cols_by_v[best_u];
    int clen = cols_by_v_len[best_u];
    for (int li = 0; li < clen; li++) {
        int z = clist[li];
        uint64_t cmz = cmask[z];
        if ((cmz & cm_i) != target_bit) continue;
        if (cmz & bad_cx_i) continue;
        if ((smask2[ci] & cmz) | (smask2[z] & cm_i)) continue;
        if ((smask1[ci] & target_bit) | (smask1[z] & target_bit)) continue;
        if (M->cov_pair[pairid[z][0]] || M->cov_pair[pairid[z][1]] || M->cov_pair[pairid[z][2]]) continue;
        int sat = 0;
        for (int j = 0; j < 12; j++) if (M->have_cross[crossid[z][j]] >= need_cross[crossid[z][j]]) { sat = 1; break; }
        if (sat) continue;

        /* Forced-0 neighbors of best_i (must have |c(z) cap c(cj)| <= 1 and pair_ok_e0) */
        int ok = 1;
        for (int fi = 0; fi < n_f0; fi++) {
            int j = f0_list[fi], cj = M->chosen[j];
            if (__builtin_popcountll(cmz & cmask[cj]) > 1 || !pair_ok_e0(cj, z)) { ok = 0; break; }
        }
        if (!ok) continue;

        /* Check 2-vertex G for best_i */
        double t_i = t0G_pair(ci, z) + G_BE;
        if (t_i * t_i > rhoG[z] * rhoG[ci] + TOL) continue;

        /* Check all other j != best_i, not forced0 */
        int free_j[MAXMSUN], n_free = 0, n_f1 = 0;
        uint8_t ok0[MAXMSUN], ok1[MAXMSUN], e_base[MAXMSUN];
        for (int j = 0; j < t; j++) {
            if (j == best_i) { ok0[j] = 0; ok1[j] = 1; e_base[j] = 1; continue; }
            if (forced0[j]) { ok0[j] = 1; ok1[j] = 0; e_base[j] = 0; continue; }
            int cj = M->chosen[j];
            int inter_cnt = __builtin_popcountll(cmz & cmask[cj]);
            int adj_ij = M->adj[best_i][j];
            ok0[j] = (uint8_t)((inter_cnt + adj_ij <= 2) && pair_ok_e0(cj, z));
            ok1[j] = (uint8_t)((deg[j] < MAX_OUT_DEG) && (inter_cnt + adj_ij <= 1) && !(cmz & bad_cx[j]) && pair_ok_e1_sym(cj, z));
            if (!ok0[j] && !ok1[j]) { ok = 0; break; }
            if (ok1[j] && !ok0[j]) { e_base[j] = 1; n_f1++; }
            else { e_base[j] = 0; if (ok1[j]) free_j[n_free++] = j; }
        }
        if (!ok || 1 + n_f1 > MAX_OUT_DEG) continue;

        if (n_free == 0 && n_f1 == 0) {
            /* FAST PATH (~90%): e == e_dom is 100% forced! */
            if (do_f7_dom && !f7_check_fast(&f7_dom, z)) { st->f7_kills++; continue; }
            double b_z[MAXMSUN], r_z[MAXDGS], rem_z;
            for (int j = 0; j < t; j++) b_z[j] = t0G_pair(M->chosen[j], z) + (j == best_i ? G_BE : 0.0);
            if (!eval_pinv(&pinv, b_z, rhoG[z], r_z, &rem_z)) continue;
            int new_d = M->dG;
            if (rem_z > 1e-5) { if (new_d >= DG) continue; r_z[new_d++] = sqrt(rem_z); }
            if (npl == cap_pl) { cap_pl = cap_pl ? cap_pl * 2 : 16; places = realloc(places, (size_t)cap_pl * sizeof(MPlace)); }
            places[npl].col = z; places[npl].new_d = new_d;
            memcpy(places[npl].e, e_dom, (size_t)t);
            memcpy(places[npl].rG, r_z, (size_t)new_d * sizeof(double));
            npl++;
        } else {
            /* GENERAL PATH: enumerate ONLY genuinely free bits (ok0 && ok1)! */
            if (n_free >= 16) { fprintf(stderr, "FATAL n_free=%d\n", n_free); exit(4); }
            double t0_arr[MAXMSUN];
            for (int j = 0; j < t; j++) t0_arr[j] = t0G_pair(M->chosen[j], z);
            int nmask = 1 << n_free;
            for (int msk = 0; msk < nmask; msk++) {
                uint8_t e[MAXMSUN];
                int bad = 0, deg_z = 1 + n_f1;
                memcpy(e, e_base, (size_t)t);
                for (int fi = 0; fi < n_free; fi++) {
                    if ((msk >> fi) & 1) { e[free_j[fi]] = 1; deg_z++; }
                }
                if (deg_z > MAX_OUT_DEG) continue;
                /* Common neighbors between z and every j */
                for (int j = 0; j < t; j++) {
                    int com = __builtin_popcountll(cmz & cmask[M->chosen[j]]);
                    for (int w = 0; w < t; w++) if (e[w]) com += M->adj[j][w];
                    if (com > (e[j] ? 1 : 2)) { bad = 1; break; }
                }
                if (bad) continue;
                /* cx[z] check across inner vertices */
                for (int x = 0; x < M_IN; x++) {
                    int cnt = s_ind[z][x];
                    for (int w = 0; w < t; w++) if (e[w]) cnt += (int)((cmask[M->chosen[w]] >> x) & 1ULL);
                    if (cnt > (((cmz >> x) & 1ULL) ? 1 : 2)) { bad = 1; break; }
                }
                if (bad) continue;
                if (USE_F7 && (RCAP - M->f7.rank) <= 1) {
                    if (msk == 0 && n_f1 == 0 && do_f7_dom) {
                        if (!f7_check_fast(&f7_dom, z)) { st->f7_kills++; continue; }
                    } else if (!f7_check_general(&M->f7, z, t, e)) { st->f7_kills++; continue; }
                }
                double b_z[MAXMSUN], r_z[MAXDGS], rem_z;
                for (int j = 0; j < t; j++) b_z[j] = t0_arr[j] + (e[j] ? G_BE : 0.0);
                if (!eval_pinv(&pinv, b_z, rhoG[z], r_z, &rem_z)) continue;
                int new_d = M->dG;
                if (rem_z > 1e-5) { if (new_d >= DG) continue; r_z[new_d++] = sqrt(rem_z); }
                if (npl == cap_pl) { cap_pl = cap_pl ? cap_pl * 2 : 16; places = realloc(places, (size_t)cap_pl * sizeof(MPlace)); }
                places[npl].col = z; places[npl].new_d = new_d;
                memcpy(places[npl].e, e, (size_t)t);
                memcpy(places[npl].rG, r_z, (size_t)new_d * sizeof(double));
                npl++;
            }
        }
    }

    if (npl == 0) {
        st->sun_prunes++;
        free(places);
        return 0;
    }

    int ret = 0;
    for (int pi = 0; pi < npl && !g_stop; pi++) {
        int c = places[pi].col;
        int old_dG = M->dG;
        M->chosen[t] = c;
        for (int j = 0; j < t; j++) { M->adj[t][j] = places[pi].e[j]; M->adj[j][t] = places[pi].e[j]; }
        M->adj[t][t] = 0;
        M->dG = places[pi].new_d;
        for (int j = 0; j < M->dG; j++) M->VG[t][j] = places[pi].rG[j];
        if (M->dG > old_dG) for (int j = 0; j < t; j++) M->VG[j][old_dG] = 0.0;

        if (USE_SQDET && old_dG < DG && M->dG == DG) {
            double VG_tmp[MAXMSUN][MAXDG];
            for (int ii = 0; ii <= t; ii++) for (int jj = 0; jj < M->dG; jj++) VG_tmp[ii][jj] = M->VG[ii][jj];
            if (!check_sqdet(t + 1, M->chosen, (const uint8_t (*)[MAXCH])M->adj, M->dG, (const double (*)[MAXDG])VG_tmp, st)) {
                M->dG = old_dG; continue;
            }
        }

        F7Fac old_f7;
        if (USE_F7) {
            old_f7 = M->f7;
            f7_extend_inc(&old_f7, &M->f7, c, t, places[pi].e);
            if (M->f7.rank > RCAP) {
                st->f7_kills++; M->f7 = old_f7; M->dG = old_dG; continue;
            }
        }

        for (int x = 0; x < M_IN; x++) {
            int s = s_ind[c][x];
            for (int j = 0; j < t; j++) if (places[pi].e[j]) s += (int)((cmask[M->chosen[j]] >> x) & 1ULL);
            M->cx[t][x] = (uint8_t)s;
        }
        for (int j = 0; j < t; j++) if (places[pi].e[j])
            for (int t6 = 0; t6 < 6; t6++) M->cx[j][col6[c][t6]]++;
        for (int g = 0; g < 3; g++) M->cov_pair[pairid[c][g]] = 1;
        for (int j = 0; j < 12; j++) M->have_cross[crossid[c][j]]++;
        M->t = t + 1;

        if (multi_sun_dfs(M)) { ret = 1; break; }

        M->t = t;
        for (int j = 0; j < 12; j++) M->have_cross[crossid[c][j]]--;
        for (int g = 0; g < 3; g++) M->cov_pair[pairid[c][g]] = 0;
        for (int j = 0; j < t; j++) if (places[pi].e[j])
            for (int t6 = 0; t6 < 6; t6++) M->cx[j][col6[c][t6]]--;
        if (USE_F7) M->f7 = old_f7;
        M->dG = old_dG;
    }
    free(places);
    return ret;
}

static int multi_sun_from_sun(const SunState *S, int t) {
    MState M;
    memset(&M, 0, sizeof(M));
    M.t = t; M.dG = S->dG; M.st = S->st;
    for (int i = 0; i < t; i++) {
        M.chosen[i] = S->chosen[i];
        for (int j = 0; j < t; j++) M.adj[i][j] = S->adj[i][j];
        for (int j = 0; j < S->dG; j++) M.VG[i][j] = S->VG[i][j];
        for (int x = 0; x < M_IN; x++) {
            int s = s_ind[S->chosen[i]][x];
            for (int j = 0; j < t; j++) if (S->adj[i][j]) s += (int)((cmask[S->chosen[j]] >> x) & 1ULL);
            M.cx[i][x] = (uint8_t)s;
        }
    }
    memcpy(M.cov_pair, S->cov_pair, (size_t)N_PAIR);
    memcpy(M.have_cross, S->have_cross, (size_t)N_CROSS);
    if (USE_F7) M.f7 = S->f7;
    return multi_sun_dfs(&M);
}

/* ---------- Parallel Root Sunflower Orchestrator ---------- */
static int *g_roots = NULL;
static int g_nr = 0;
static volatile int g_next_ri = 0;
static F7Fac g_f7_base;

static void *worker_sun(void *arg) {
    ThrStats *st = (ThrStats *)arg;
    SunArena *arena = (SunArena *)malloc(sizeof(SunArena));
    while (!g_stop) {
        int ri = __sync_fetch_and_add(&g_next_ri, 1);
        if (ri >= g_nr) break;
        if (now_wall() > TIME_BUDGET) { g_timed = 1; g_stop = 1; break; }
        int y0 = g_roots[ri];
        SunState S;
        memset(&S, 0, sizeof(S));
        S.arena = arena; S.st = st;
        S.chosen[0] = y0;
        double rg = sqrt(rhoG[y0] > 0.0 ? rhoG[y0] : 0.0);
        if (rg > 1e-5) { S.VG[0][0] = rg; S.dG = 1; } else S.dG = 0;
        for (int g = 0; g < 3; g++) S.cov_pair[pairid[y0][g]] = 1;
        for (int j = 0; j < 12; j++) S.have_cross[crossid[y0][j]]++;
        memcpy(S.cx0, s_ind[y0], (size_t)M_IN);
        S.n_open = n_unm[y0];
        for (int oi = 0; oi < S.n_open; oi++) S.open_u[oi] = unm[y0][oi];
        if (USE_F7) {
            uint8_t dummy[1] = {0};
            f7_extend_inc(&g_f7_base, &S.f7, y0, 0, dummy);
            if (S.f7.rank > RCAP) { st->f7_kills++; st->roots_done++; continue; }
        }
        if (S.n_open == 0) {
            multi_sun_from_sun(&S, 1);
            st->roots_done++;
            continue;
        }
        uint8_t e1[1] = {1};
        F7FastFilter f7f;
        int do_f7 = 0;
        if (USE_F7 && (RCAP - S.f7.rank) <= 1) {
            f7_prep_fast(&S.f7, 1, e1, &f7f);
            if (f7f.always_dead) { st->f7_kills++; st->roots_done++; continue; }
            if (f7f.slack == 0 || f7f.n_tail > 0) do_f7 = 1;
        }
        int npet = 0, dead_root = 0;
        uint64_t cm0 = cmask[y0];
        int *pet1 = arena->petals[1];
        uint64_t *cm1 = arena->pet_cm[1];
        double *t0_1 = arena->t0[1][0];
        for (int oi = 0; oi < S.n_open; oi++) {
            int u = S.open_u[oi];
            uint64_t ubit = 1ULL << u;
            int b_start = npet;
            arena->pet_off[1][oi] = b_start;
            const int *clist = cols_by_v[u];
            int clen = cols_by_v_len[u];
            for (int li = 0; li < clen; li++) {
                int z = clist[li];
                uint64_t cmz = cmask[z];
                if ((cmz & cm0) != ubit) continue;
                if ((smask2[y0] & cmz) | (smask2[z] & cm0)) continue;
                if ((smask1[y0] & ubit) | (smask1[z] & ubit)) continue;
                if (do_f7 && !f7_check_fast(&f7f, z)) { st->f7_kills++; continue; }
                int sat = 0;
                for (int j = 0; j < 12; j++) if (S.have_cross[crossid[z][j]] >= need_cross[crossid[z][j]]) { sat = 1; break; }
                if (sat) continue;
                double t1 = t0G_pair(y0, z) + G_BE;
                if (t1 * t1 > rhoG[z] * rhoG[y0] + TOL) continue;
                if (npet >= ARENA_PET_MAX) { fprintf(stderr, "FATAL ARENA_PET_MAX\n"); exit(3); }
                t0_1[npet] = t1;
                cm1[npet] = cmz;
                pet1[npet++] = z;
            }
            if (npet == b_start) { dead_root = 1; st->sun_prunes++; break; }
        }
        arena->pet_off[1][S.n_open] = npet;
        int verbose = (getenv("EXT_VERBOSE") != NULL);
        double rt0 = verbose ? now_wall() : 0.0;
        uint64_t sn0 = st->sun_nodes, gn0 = st->gen_nodes, fk0 = st->f7_kills;
        if (!dead_root) sun_dfs(&S, 1);
        if (verbose) {
            fprintf(stderr, "ROOT ri=%d y0=%d ey=%d r0=%d npet=%d sn=%llu gn=%llu fk=%llu dt=%.3fs\n",
                    ri, y0, (int)ey_arr[y0], S.f7.rank, npet,
                    (unsigned long long)(st->sun_nodes - sn0),
                    (unsigned long long)(st->gen_nodes - gn0),
                    (unsigned long long)(st->f7_kills - fk0),
                    now_wall() - rt0);
        }
        st->roots_done++;
    }
    free(arena);
    return NULL;
}

static void solve_k14_sunflower(int root_pair_override, ThrStats *tot) {
    int cnt_p[MAXPAIR];
    memset(cnt_p, 0, (size_t)N_PAIR * sizeof(int));
    for (int c = 0; c < N_COL; c++) {
        cnt_p[pairid[c][0]]++; cnt_p[pairid[c][1]]++; cnt_p[pairid[c][2]]++;
    }
    int best_p = 0, best_cnt = 1 << 30;
    if (root_pair_override >= 0 && root_pair_override < N_PAIR) {
        best_p = root_pair_override; best_cnt = cnt_p[best_p];
    } else {
        /* Pick pair minimizing weighted count: penalize e(y0)>=2 roots (which close Sunflower early) */
        int cnt_hi[MAXPAIR];
        memset(cnt_hi, 0, (size_t)N_PAIR * sizeof(int));
        for (int c = 0; c < N_COL; c++) {
            if (ey_arr[c] >= 2) {
                int w = (ey_arr[c] == 3) ? 80 : 15;
                cnt_hi[pairid[c][0]] += w; cnt_hi[pairid[c][1]] += w; cnt_hi[pairid[c][2]] += w;
            }
        }
        int best_score = 1 << 30;
        for (int p = 0; p < N_PAIR; p++) {
            int sc = cnt_p[p] + cnt_hi[p];
            if (sc < best_score) { best_score = sc; best_p = p; best_cnt = cnt_p[p]; }
        }
    }
    g_roots = (int *)malloc((size_t)best_cnt * sizeof(int));
    g_nr = 0;
    for (int c = 0; c < N_COL; c++)
        if (pairid[c][0] == best_p || pairid[c][1] == best_p || pairid[c][2] == best_p)
            g_roots[g_nr++] = c;

    if (USE_F7) f7_factor_full(&g_f7_base, Q_L7, ML);

    /* Self-test incremental F7 + quadratic form against full factorization on first root! */
    if (USE_F7 && g_nr > 0) {
        int y0 = g_roots[0];
        uint8_t Q1[64][64];
        for (int i = 0; i < ML; i++) for (int j = 0; j < ML; j++) Q1[i][j] = Q_L7[i][j];
        for (int j = 0; j < ML; j++) Q1[ML][j] = 6;
        for (int t = 0; t < 6; t++) Q1[ML][3 + col6[y0][t]] = 1;
        for (int j = 0; j < ML; j++) Q1[j][ML] = Q1[ML][j];
        Q1[ML][ML] = 0;
        F7Fac f_full, f_inc;
        f7_factor_full(&f_full, Q1, ML + 1);
        uint8_t d0[1] = {0};
        f7_extend_inc(&g_f7_base, &f_inc, y0, 0, d0);
        if (f_full.rank != f_inc.rank) {
            fprintf(stderr, "FATAL F7 INC RANK MISMATCH %d vs %d\n", f_full.rank, f_inc.rank); exit(2);
        }
        /* Check T * Q1 == E for f_inc */
        for (int i = 0; i < ML + 1; i++)
            for (int j = 0; j < ML + 1; j++) {
                int s = 0;
                for (int k_ = 0; k_ < ML + 1; k_++) s += f_inc.T[i][k_] * Q1[k_][j];
                if ((s % 7) != f_inc.E[i][j]) {
                    fprintf(stderr, "FATAL F7 INC T*Q!=E at (%d,%d)\n", i, j); exit(2);
                }
            }
        /* Check fast quadratic form vs general on 500 columns! */
        uint8_t e1[1] = {1};
        int saved_rcap = RCAP;
        RCAP = f_inc.rank; /* force slack == 0! */
        F7FastFilter ff;
        f7_prep_fast(&f_inc, 1, e1, &ff);
        for (int z = 0; z < 500 && z < N_COL; z++) {
            int a1 = f7_check_fast(&ff, z);
            int a2 = f7_check_general(&f_inc, z, 1, e1);
            if (a1 != a2) {
                fprintf(stderr, "FATAL F7 FAST QF MISMATCH at z=%d: fast=%d gen=%d\n", z, a1, a2); exit(2);
            }
        }
        RCAP = saved_rcap;
    }

    g_next_ri = 0;
    ThrStats tstats[16];
    memset(tstats, 0, sizeof(tstats));
    pthread_t ths[16];
    int nt = N_THREADS < 1 ? 1 : (N_THREADS > 16 ? 16 : N_THREADS);
    pthread_attr_t attr;
    pthread_attr_init(&attr);
    pthread_attr_setstacksize(&attr, 16 * 1024 * 1024);
    for (int i = 0; i < nt; i++) pthread_create(&ths[i], &attr, worker_sun, &tstats[i]);
    pthread_attr_destroy(&attr);
    for (int i = 0; i < nt; i++) pthread_join(ths[i], NULL);

    memset(tot, 0, sizeof(*tot));
    for (int i = 0; i < nt; i++) {
        tot->sun_nodes += tstats[i].sun_nodes;
        tot->gen_nodes += tstats[i].gen_nodes;
        tot->f7_kills += tstats[i].f7_kills;
        tot->sq_kills += tstats[i].sq_kills;
        tot->sun_prunes += tstats[i].sun_prunes;
        tot->roots_done += tstats[i].roots_done;
        if (tstats[i].maxdepth > tot->maxdepth) tot->maxdepth = tstats[i].maxdepth;
    }
    fprintf(stderr, "ROOT_SUMMARY root_pair=%d roots=%d/%d thr=%d sun_nodes=%llu gen_nodes=%llu sun_prunes=%llu f7_kills=%llu sq_kills=%llu maxdepth=%d wall=%.3fs\n",
            best_p, tot->roots_done, g_nr, nt, (unsigned long long)tot->sun_nodes, (unsigned long long)tot->gen_nodes,
            (unsigned long long)tot->sun_prunes, (unsigned long long)tot->f7_kills, (unsigned long long)tot->sq_kills,
            tot->maxdepth, now_wall());
    free(g_roots);
}

static void load_bin(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) { perror("fopen"); exit(1); }
    int32_t hdr[16];
    if (fread(hdr, sizeof(int32_t), 16, f) != 16) { fprintf(stderr, "bad hdr\n"); exit(1); }
    K = hdr[0]; N_BR = hdr[1]; M_IN = hdr[2]; ML = hdr[3];
    N_COL = hdr[4]; N_FIX = hdr[5]; DG = hdr[6]; DH = hdr[7];
    N_PAIR = hdr[8]; N_CROSS = hdr[9]; USE_H = hdr[10]; n_pivL = hdr[11];
    MAX_OUT_DEG = K - 6;

    double coefs[6];
    fread(coefs, sizeof(double), 6, f);
    G_AL = coefs[0]; G_BE = coefs[1]; G_GA = coefs[2];
    H_AL = coefs[3]; H_BE = coefs[4]; H_GA = coefs[5];

    for (int i = 0; i < M_IN; i++) fread(S_mat[i], 1, (size_t)M_IN, f);
    for (int i = 0; i < ML; i++) fread(Acl[i], 1, (size_t)ML, f);
    for (int i = 0; i < M_IN; i++) fread(M_mat[i], 1, (size_t)M_IN, f);
    fread(pivL, sizeof(int32_t), (size_t)n_pivL, f);

    need_cross = (int32_t *)malloc((size_t)N_CROSS * sizeof(int32_t));
    fread(need_cross, sizeof(int32_t), (size_t)N_CROSS, f);

    col6 = malloc((size_t)N_COL * 6);
    pairid = malloc((size_t)N_COL * 3 * sizeof(int32_t));
    crossid = malloc((size_t)N_COL * 12 * sizeof(int32_t));
    rhoG = malloc((size_t)N_COL * sizeof(double));
    qx_sumG = malloc((size_t)N_COL * sizeof(double));
    qxG = malloc((size_t)N_COL * sizeof(*qxG));
    fread(col6, 1, (size_t)N_COL * 6, f);
    fread(pairid, sizeof(int32_t), (size_t)N_COL * 3, f);
    fread(crossid, sizeof(int32_t), (size_t)N_COL * 12, f);
    fread(rhoG, sizeof(double), (size_t)N_COL, f);
    fread(qx_sumG, sizeof(double), (size_t)N_COL, f);
    for (int i = 0; i < N_COL; i++) fread(qxG[i], sizeof(double), (size_t)M_IN, f);

    if (USE_H) {
        rhoH = malloc((size_t)N_COL * sizeof(double));
        qx_sumH = malloc((size_t)N_COL * sizeof(double));
        qxH = malloc((size_t)N_COL * sizeof(*qxH));
        fread(rhoH, sizeof(double), (size_t)N_COL, f);
        fread(qx_sumH, sizeof(double), (size_t)N_COL, f);
        for (int i = 0; i < N_COL; i++) fread(qxH[i], sizeof(double), (size_t)M_IN, f);
    }
    if (N_FIX > 0) {
        for (int i = 0; i < N_FIX; i++) fread(fixed_W[i], 1, (size_t)N_FIX, f);
    }
    fclose(f);

    cmask = calloc((size_t)N_COL, sizeof(uint64_t));
    smask1 = calloc((size_t)N_COL, sizeof(uint64_t));
    smask2 = calloc((size_t)N_COL, sizeof(uint64_t));
    s_ind = calloc((size_t)N_COL, sizeof(*s_ind));
    unm = calloc((size_t)N_COL, 6);
    n_unm = calloc((size_t)N_COL, 1);
    ey_arr = calloc((size_t)N_COL, 1);

    uint64_t N_S_mask[MAXM];
    for (int x = 0; x < M_IN; x++) {
        uint64_t m = 0ULL;
        for (int y = 0; y < M_IN; y++) if (S_mat[x][y]) m |= (1ULL << y);
        N_S_mask[x] = m;
    }
    for (int c = 0; c < N_COL; c++) {
        uint64_t cm = 0ULL;
        for (int t = 0; t < 6; t++) cm |= (1ULL << col6[c][t]);
        cmask[c] = cm;
        uint64_t m1 = 0ULL, m2 = 0ULL;
        for (int x = 0; x < M_IN; x++) {
            int d = __builtin_popcountll(N_S_mask[x] & cm);
            s_ind[c][x] = (uint8_t)d;
            if (d >= 1) m1 |= (1ULL << x);
            if (d >= 2) m2 |= (1ULL << x);
        }
        smask1[c] = m1; smask2[c] = m2;
        int nu = 0, e_in = 0;
        for (int t = 0; t < 6; t++) {
            int u = col6[c][t];
            if (s_ind[c][u] == 0) unm[c][nu++] = (uint8_t)u;
            else e_in += s_ind[c][u];
        }
        n_unm[c] = (uint8_t)nu;
        ey_arr[c] = (uint8_t)(e_in / 2);
    }
    for (int i = 0; i < 256; i++) IS_MOD7[i] = (uint8_t)((i % 7) == 0);
    memset(cols_by_v_len, 0, sizeof(cols_by_v_len));
    for (int c = N_FIX; c < N_COL; c++)
        for (int t = 0; t < 6; t++) cols_by_v_len[col6[c][t]]++;
    for (int u = 0; u < M_IN; u++) {
        cols_by_v[u] = (int *)malloc((size_t)(cols_by_v_len[u] + 1) * sizeof(int));
        cols_by_v_len[u] = 0;
    }
    for (int c = N_FIX; c < N_COL; c++)
        for (int t = 0; t < 6; t++) {
            int u = col6[c][t];
            cols_by_v[u][cols_by_v_len[u]++] = c;
        }
    for (int i = 0; i < ML; i++) {
        for (int j = 0; j < ML; j++) {
            Q_L7[i][j] = (i == j) ? 0 : (Acl[i][j] ? 1 : 6);
            G_L_int[i][j] = (i == j) ? 28 : (Acl[i][j] ? -8 : 1);
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 5) {
        fprintf(stderr, "Usage: %s BIN_PATH CAP_SECS RCAP OUT_JSON [THREADS] [ROOT_PAIR]\n", argv[0]);
        return 1;
    }
    const char *binp = argv[1];
    TIME_BUDGET = atof(argv[2]);
    RCAP = atoi(argv[3]);
    const char *outp = argv[4];
    N_THREADS = (argc >= 6) ? atoi(argv[5]) : 1;
    int root_pair = (argc >= 7) ? atoi(argv[6]) : -1;

    clock_gettime(CLOCK_MONOTONIC, &WALL_START);
    load_bin(binp);
    USE_F7 = (K == 14 && RCAP < 44);
    USE_SQDET = (K == 14);

    ThrStats tot;
    memset(&tot, 0, sizeof(tot));

    if (N_FIX > 0 || K != 14) {
        GenState *G = (GenState *)calloc(1, sizeof(GenState));
        G->st = &tot;
        for (int j = 0; j < N_FIX; j++) {
            int k_ = G->k_;
            uint8_t e[MAXCH];
            for (int i = 0; i < k_; i++) e[i] = fixed_W[j][i];
            double t0G[MAXCH], t0H[MAXCH];
            for (int i = 0; i < k_; i++) {
                t0G[i] = t0G_pair(j, G->chosen[i]) + G_BE * e[i];
                if (USE_H) t0H[i] = t0H_pair(j, G->chosen[i]) + H_BE * e[i];
            }
            int d = G->dG;
            double U[MAXDG][MAXDG], C[MAXDG][MAXCH];
            int rk = 0;
            for (int ii = 0; ii < k_; ii++) {
                double v[MAXDG], cc[MAXCH];
                for (int q = 0; q < d; q++) v[q] = G->VG[ii][q];
                for (int q = 0; q < k_; q++) cc[q] = (q == ii) ? 1.0 : 0.0;
                for (int pass = 0; pass < 2; pass++)
                    for (int s = 0; s < rk; s++) {
                        double dot = 0.0; for (int q = 0; q < d; q++) dot += v[q] * U[s][q];
                        for (int q = 0; q < d; q++) v[q] -= dot * U[s][q];
                        for (int q = 0; q < k_; q++) cc[q] -= dot * C[s][q];
                    }
                double nrm = 0.0; for (int q = 0; q < d; q++) nrm += v[q] * v[q];
                if (nrm > 1e-10) {
                    double inv = 1.0 / sqrt(nrm);
                    for (int q = 0; q < d; q++) U[rk][q] = v[q] * inv;
                    for (int q = 0; q < k_; q++) C[rk][q] = cc[q] * inv;
                    rk++;
                }
            }
            double rG[MAXDG], nrm2 = 0.0;
            for (int q = 0; q < d; q++) rG[q] = 0.0;
            for (int u = 0; u < rk; u++) {
                double cb = 0.0; for (int ii = 0; ii < k_; ii++) cb += C[u][ii] * t0G[ii];
                for (int q = 0; q < d; q++) rG[q] += U[u][q] * cb;
            }
            for (int q = 0; q < d; q++) nrm2 += rG[q] * rG[q];
            double ex = rhoG[j] - nrm2;
            int ndG = d;
            if (ex > 1e-4) rG[ndG++] = sqrt(ex);
            G->chosen[k_] = j;
            for (int i = 0; i < k_; i++) { G->adj[k_][i] = e[i]; G->adj[i][k_] = e[i]; }
            G->adj[k_][k_] = 0;
            for (int q = 0; q < ndG; q++) G->VG[k_][q] = rG[q];
            if (ndG > d) for (int i = 0; i < k_; i++) G->VG[i][d] = 0.0;
            G->dG = ndG;
            if (USE_H) {
                int dh = G->dH;
                double Uh[MAXDG][MAXDG], Ch[MAXDG][MAXCH];
                int rkh = 0;
                for (int ii = 0; ii < k_; ii++) {
                    double v[MAXDG], cc[MAXCH];
                    for (int q = 0; q < dh; q++) v[q] = G->VH[ii][q];
                    for (int q = 0; q < k_; q++) cc[q] = (q == ii) ? 1.0 : 0.0;
                    for (int pass = 0; pass < 2; pass++)
                        for (int s = 0; s < rkh; s++) {
                            double dot = 0.0; for (int q = 0; q < dh; q++) dot += v[q] * Uh[s][q];
                            for (int q = 0; q < dh; q++) v[q] -= dot * Uh[s][q];
                            for (int q = 0; q < k_; q++) cc[q] -= dot * Ch[s][q];
                        }
                    double nrm = 0.0; for (int q = 0; q < dh; q++) nrm += v[q] * v[q];
                    if (nrm > 1e-10) {
                        double inv = 1.0 / sqrt(nrm);
                        for (int q = 0; q < dh; q++) Uh[rkh][q] = v[q] * inv;
                        for (int q = 0; q < k_; q++) Ch[rkh][q] = cc[q] * inv;
                        rkh++;
                    }
                }
                double rH[MAXDG], n2 = 0.0;
                for (int q = 0; q < dh; q++) rH[q] = 0.0;
                for (int u = 0; u < rkh; u++) {
                    double cb = 0.0; for (int ii = 0; ii < k_; ii++) cb += Ch[u][ii] * t0H[ii];
                    for (int q = 0; q < dh; q++) rH[q] += Uh[u][q] * cb;
                }
                for (int q = 0; q < dh; q++) n2 += rH[q] * rH[q];
                double exh = rhoH[j] - n2;
                int ndH = dh;
                if (exh > 1e-4) rH[ndH++] = sqrt(exh);
                for (int q = 0; q < ndH; q++) G->VH[k_][q] = rH[q];
                if (ndH > dh) for (int i = 0; i < k_; i++) G->VH[i][dh] = 0.0;
                G->dH = ndH;
            }
            for (int x = 0; x < M_IN; x++) {
                int s = s_ind[j][x];
                for (int i = 0; i < k_; i++) if (e[i]) s += (int)((cmask[G->chosen[i]] >> x) & 1ULL);
                G->cx[k_][x] = (uint8_t)s;
            }
            for (int i = 0; i < k_; i++) if (e[i])
                for (int t6 = 0; t6 < 6; t6++) G->cx[i][col6[j][t6]]++;
            for (int g = 0; g < 3; g++) G->cov_pair[pairid[j][g]] = 1;
            for (int q = 0; q < 12; q++) G->have_cross[crossid[j][q]]++;
            G->k_ = k_ + 1;
        }
        int *live = (int *)malloc((size_t)N_COL * sizeof(int));
        int nlive = 0;
        for (int z = N_FIX; z < N_COL; z++) {
            if (G->cov_pair[pairid[z][0]] || G->cov_pair[pairid[z][1]] || G->cov_pair[pairid[z][2]]) continue;
            int ok = 1;
            for (int q = 0; q < 12; q++) if (G->have_cross[crossid[z][q]] >= need_cross[crossid[z][q]]) { ok = 0; break; }
            if (!ok) continue;
            for (int i = 0; i < G->k_; i++)
                if (!pair_ok_e0(G->chosen[i], z) && !pair_ok_e1_sym(G->chosen[i], z)) { ok = 0; break; }
            if (ok) live[nlive++] = z;
        }
        gen_dfs(G, live, nlive);
        free(live); free(G);
    } else {
        solve_k14_sunflower(root_pair, &tot);
    }

    double wall_s = now_wall();
    FILE *fo = fopen(outp, "w");
    if (!fo) { perror("fopen out"); return 1; }
    const char *status = g_found ? "SAT" : (g_timed ? "UNKNOWN" : "UNSAT");
    fprintf(fo, "{\"status\":\"%s\",\"engine\":\"ext_agy_v3\",\"basis\":\"%s\",",
            status, (USE_F7 && RCAP < 42) ? "f7_conditional" : "full");
    fprintf(fo, "\"stats\":{\"sun_nodes\":%llu,\"gen_nodes\":%llu,\"sun_prunes\":%llu,\"f7_kills\":%llu,\"sq_kills\":%llu,\"maxdepth\":%d,\"rcap\":%d,\"roots_done\":%d,\"wall_s\":%.4f,\"threads\":%d}",
            (unsigned long long)tot.sun_nodes, (unsigned long long)tot.gen_nodes, (unsigned long long)tot.sun_prunes,
            (unsigned long long)tot.f7_kills, (unsigned long long)tot.sq_kills, tot.maxdepth, RCAP,
            tot.roots_done, wall_s, N_THREADS);
    if (g_found) {
        fprintf(fo, ",\"B\":[");
        for (int i = 0; i < sol_len; i++) {
            int c = sol_chosen[i];
            fprintf(fo, "%s[%d,%d,%d,%d,%d,%d]", i ? "," : "",
                    col6[c][0], col6[c][1], col6[c][2], col6[c][3], col6[c][4], col6[c][5]);
        }
        fprintf(fo, "],\"W\":[");
        int first = 1;
        for (int i = 0; i < sol_len; i++)
            for (int j = i + 1; j < sol_len; j++)
                if (sol_adj[i][j]) { fprintf(fo, "%s[%d,%d]", first ? "" : ",", i, j); first = 0; }
        fprintf(fo, "]");
    }
    fprintf(fo, "}\n");
    fclose(fo);
    return 0;
}
