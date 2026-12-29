// exactcover + adjacency-free projector filter (sprint 001).
// Stage-1 exact cover with multiplicities (as xc.c) plus: Z(c,c') = t0G/63 + t0H/77 must form a rank-26 projector
// on the chosen columns, so for every chosen set F: 0 <= Z_F <= I, rank Z_F <= RZ (26), rank (I - Z_F) <= RW (34).
// Incremental Gram-Schmidt for Z (coords A) and for I - Z (coords Bw); a live candidate is killed when its residual
// goes below -MARGIN, or when the rank cap is reached and its residual is above MARGIN, or when a chosen column lies
// in the span and the candidate's inner product with it mismatches.  Float: UNSAT is reported as UNSAT_ZFLOAT.
// Input: argv: tlimit maxnodes probes seed; stdin text "n ncand RZ RW" + R + options; binary file argv[5] with per
// candidate: K, zd, w[m] (double), so that z(c,f) = K_f - sum_{i in c} w_f[i], z(c,c) = zd_c.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>

static int n, m, nopt, nitem, nwithin, ncross, RZ, RW;
static int *R;
static int (*opt)[6];
static int *oit;
#define OI 23
static int *istart, *ilist, *icnt, *need, *have, *alive, *itype, *dead, *trail, tp, *chosen, nch;
static long long nodes = 0, maxnodes = -1, zkills = 0;
static double tlimit; static clock_t t0; static int timed_out = 0, fail_flag;
// Z data
static double *K, *zd, *wv;          // wv: nopt x m
static double *KG, *rG, *wG; static unsigned long long *cmask; static long long pkills = 0;
#define PMARGIN 1e-6
static double betaG = -9;
static double *A, *Bw, *resZ, *resW; // A: nopt x RZ, Bw: nopt x RW
static int rz = 0, rw = 0;
static int *spanZ, *spanW;           // per depth: was the chosen column in span (no new direction)
static int *sv_idx; static double *sv_z, *sv_w; static long long svp = 0, svcap;
static double *zbuf; static int usez = 1;
#define MARGIN 1e-7
#define TOLC 1e-6

static inline void kill(int o) {
    if (dead[o]++ == 0) {
        int *it = oit + (size_t)o * OI;
        for (int t = 0; t < OI; t++) {
            int i = it[t];
            if (i < 0) continue;
            alive[i]--;
            if (itype[i] == 0) { if (have[i] == 0 && alive[i] == 0) fail_flag = 1; }
            else if (itype[i] == 1) { if (need[i] - have[i] > alive[i]) fail_flag = 1; }
        }
    }
    trail[tp++] = o;
}
static inline void unkill_to(int mark) {
    while (tp > mark) {
        int o = trail[--tp];
        if (--dead[o] == 0) { int *it = oit + (size_t)o * OI; for (int t = 0; t < OI; t++) if (it[t] >= 0) alive[it[t]]++; }
    }
}
static inline double zval(int c, int f) {
    double s = K[f]; const double *w = wv + (size_t)f * m; const int *cc = opt[c];
    for (int t = 0; t < 6; t++) s -= w[cc[t]];
    return s;
}
// apply the Z filter for newly chosen f; returns number of saved entries (for undo)
static void zfilter(int f) {
    double rf = resZ[f], wf = resW[f];
    int newZ = rf > MARGIN && rz < RZ, newW = wf > MARGIN && rw < RW;
    if (rf > MARGIN && rz >= RZ) { fail_flag = 1; }
    if (wf > MARGIN && rw >= RW) { fail_flag = 1; }
    double nZ = newZ ? sqrt(rf) : 0, nW = newW ? sqrt(wf) : 0;
    double *Af = A + (size_t)f * RZ, *Bf = Bw + (size_t)f * RW;
    spanZ[nch] = newZ; spanW[nch] = newW;
    for (int c = 0; c < nopt; c++) {
        if (dead[c]) continue;
        double z = zval(c, f);
        double *Ac = A + (size_t)c * RZ, *Bc = Bw + (size_t)c * RW;
        double dz = 0, dw = 0;
        for (int j = 0; j < rz; j++) dz += Ac[j] * Af[j];
        for (int j = 0; j < rw; j++) dw += Bc[j] * Bf[j];
        sv_idx[svp] = c; sv_z[svp] = resZ[c]; sv_w[svp] = resW[c]; svp++;
        int bad = 0;
        if (newZ) { double a = (z - dz) / nZ; Ac[rz] = a; resZ[c] -= a * a; }
        else if (fabs(z - dz) > TOLC) bad = 1;
        if (newW) { double b = (-z - dw) / nW; Bc[rw] = b; resW[c] -= b * b; }
        else if (fabs(-z - dw) > TOLC) bad = 1;
        if (resZ[c] < -MARGIN || resW[c] < -MARGIN) bad = 1;
        if (!bad && rz + newZ >= RZ && resZ[c] > MARGIN) bad = 1;
        if (!bad && rw + newW >= RW && resW[c] > MARGIN) bad = 1;
        zbuf[c] = bad;
    }
    rz += newZ; rw += newW;
}
// G-side 2-vertex test of live candidates against newly chosen f: kill c if both adjacency values fail
static void pfilter(int f) {
    const double *w = wG + (size_t)f * m; double rf = rG[f];
    for (int c = 0; c < nopt; c++) {
        if (dead[c] || zbuf[c]) continue;
        double t = KG[f]; const int *cc = opt[c];
        for (int q = 0; q < 6; q++) t -= w[cc[q]];
        double rr = rf * rG[c] + PMARGIN;
        int sh = __builtin_popcountll(cmask[c] & cmask[f]);
        int okN = t * t <= rr, okA = (sh <= 1) && ((t + betaG) * (t + betaG) <= rr);
        if (!okN && !okA) { zbuf[c] = 1; pkills++; }
    }
}
static void zundo(long long mark) {
    while (svp > mark) { svp--; int c = sv_idx[svp]; resZ[c] = sv_z[svp]; resW[c] = sv_w[svp]; }
    rz -= spanZ[nch]; rw -= spanW[nch];
}
static void choose(int o) {
    int *it = oit + (size_t)o * OI;
    for (int t = 0; t < OI; t++) if (it[t] >= 0) { have[it[t]]++; if (have[it[t]] > need[it[t]]) fail_flag = 1; }
    kill(o);
    for (int t = 0; t < OI; t++) {
        int i = it[t];
        if (i < 0) continue;
        if (have[i] == need[i]) for (int q = istart[i]; q < istart[i] + icnt[i]; q++) { int o2 = ilist[q]; if (!dead[o2]) kill(o2); }
    }
    chosen[nch++] = o;
}
static void unchoose(int o) { int *it = oit + (size_t)o * OI; for (int t = 0; t < OI; t++) if (it[t] >= 0) have[it[t]]--; nch--; }

// one node expansion: choose o fully (stage-1 kills, then Z filter on survivors). returns 0 if failed.
static int apply(int o, long long *zmark) {
    fail_flag = 0;
    *zmark = svp;
    choose(o);
    spanZ[nch - 1] = spanW[nch - 1] = 0;     // reset before any early return (undo reads it)
    if (fail_flag) return 0;
    if (!(usez & 1)) { for (int c = 0; c < nopt; c++) zbuf[c] = 0; }
    else { nch--; zfilter(o); nch++; if (fail_flag) return 0; }
    if (usez & 2) pfilter(o);
    if (!usez) return 1;
    for (int c = 0; c < nopt && !fail_flag; c++) if (!dead[c] && zbuf[c]) { kill(c); zkills++; }
    return !fail_flag;
}
static void unapply(int o, int mark, long long zmark) {
    unchoose(o);           // nch decremented
    if (usez & 1) zundo(zmark);
    unkill_to(mark);
}

static int pick(int *bc_out) {
    int best = -1, bc = 1 << 30;
    for (int i = 0; i < nwithin; i++) if (have[i] == 0 && alive[i] < bc) { bc = alive[i]; best = i; }
    *bc_out = bc; return best;
}

static int search(void) {
    nodes++;
    if ((nodes & 255) == 0 && (double)(clock() - t0) / CLOCKS_PER_SEC > tlimit) timed_out = 1;
    if (maxnodes >= 0 && nodes > maxnodes) timed_out = 1;
    if (timed_out) return 0;
    int bc, best = pick(&bc);
    if (best < 0) return 1;
    if (bc == 0) return 0;
    int mark_sib = tp;
    for (int q = istart[best]; q < istart[best] + icnt[best]; q++) {
        int o = ilist[q];
        if (dead[o]) continue;
        int mark = tp; long long zm;
        if (apply(o, &zm) && search()) return 1;
        if (timed_out) return 0;
        unapply(o, mark, zm);
        fail_flag = 0; kill(o);
        if (fail_flag) break;
    }
    unkill_to(mark_sib); fail_flag = 0;
    return 0;
}

// Knuth estimator: random root-to-leaf paths, estimate = sum of products of branching factors.
static double probe(unsigned *seed, int *depth_out) {
    double est = 1, prod = 1; int depth = 0;
    int marks[256]; long long zms[256]; int os[256];
    while (1) {
        int bc, best = pick(&bc);
        if (best < 0) { fprintf(stderr, "SOLUTION FOUND IN PROBE\n"); break; }
        if (bc == 0) break;
        int k = rand_r(seed) % bc, o = -1;
        for (int q = istart[best]; q < istart[best] + icnt[best]; q++) { int oo = ilist[q]; if (dead[oo]) continue; if (k-- == 0) { o = oo; break; } }
        prod *= bc; est += prod;
        marks[depth] = tp; os[depth] = o;
        int ok = apply(o, &zms[depth]);
        depth++;
        if (!ok) break;
    }
    *depth_out = depth;
    for (int d = depth - 1; d >= 0; d--) unapply(os[d], marks[d], zms[d]);
    fail_flag = 0;
    return est;
}

int main(int argc, char **argv) {
    tlimit = argc > 1 ? atof(argv[1]) : 60;
    maxnodes = argc > 2 ? atoll(argv[2]) : -1;
    int probes = argc > 3 ? atoi(argv[3]) : 0;
    unsigned seed = argc > 4 ? (unsigned)atoi(argv[4]) : 1;
    if (argc > 6) usez = atoi(argv[6]);
    if (argc > 7) betaG = atof(argv[7]);
    int nfix = 0;
    if (scanf("%d %d %d %d %d", &n, &nopt, &RZ, &RW, &nfix) != 5) return 1;
    m = 3 * n;
    R = malloc(sizeof(int) * m * m);
    for (int i = 0; i < m * m; i++) if (scanf("%d", &R[i]) != 1) return 1;
    opt = malloc(sizeof(int[6]) * nopt);
    for (int o = 0; o < nopt; o++) for (int t = 0; t < 6; t++) if (scanf("%d", &opt[o][t]) != 1) return 1;
    FILE *bf = fopen(argv[5], "rb");
    K = malloc(sizeof(double) * nopt); zd = malloc(sizeof(double) * nopt); wv = malloc(sizeof(double) * (size_t)nopt * m);
    KG = malloc(sizeof(double) * nopt); rG = malloc(sizeof(double) * nopt); wG = malloc(sizeof(double) * (size_t)nopt * m);
    for (int o = 0; o < nopt; o++) {
        double buf[2]; if (fread(buf, sizeof(double), 2, bf) != 2) return 2;
        K[o] = buf[0]; zd[o] = buf[1];
        if (fread(wv + (size_t)o * m, sizeof(double), m, bf) != (size_t)m) return 2;
        if (fread(buf, sizeof(double), 2, bf) != 2) return 2;
        KG[o] = buf[0]; rG[o] = buf[1];
        if (fread(wG + (size_t)o * m, sizeof(double), m, bf) != (size_t)m) return 2;
    }
    fclose(bf);
    int *wid = malloc(sizeof(int) * m * m), *cid = malloc(sizeof(int) * m * m), *tid = malloc(sizeof(int) * n * n * n);
    for (int i = 0; i < m * m; i++) wid[i] = cid[i] = -1;
    for (int i = 0; i < n * n * n; i++) tid[i] = -1;
    nitem = 0;
    for (int g = 0; g < 3; g++) for (int u = g * n; u < g * n + n; u++) for (int v = u + 1; v < g * n + n; v++) if (R[u * m + v] == 1) wid[u * m + v] = nitem++;
    nwithin = nitem;
    for (int u = 0; u < m; u++) for (int v = u + 1; v < m; v++) if (u / n != v / n && R[u * m + v] > 0) cid[u * m + v] = nitem++;
    ncross = nitem - nwithin; int tbase = nitem;
    oit = malloc(sizeof(int) * (size_t)nopt * OI);
    for (int o = 0; o < nopt; o++) {
        int *c = opt[o], *it = oit + (size_t)o * OI, k = 0;
        if (o < nfix) { for (int t = 0; t < OI; t++) it[t] = -1; continue; }
        for (int g = 0; g < 3; g++) it[k++] = wid[c[2 * g] * m + c[2 * g + 1]];
        for (int a = 0; a < 6; a++) for (int b = a + 1; b < 6; b++) if (c[a] / n != c[b] / n) it[k++] = cid[c[a] * m + c[b]];
        for (int a = 0; a < 2; a++) for (int b = 2; b < 4; b++) for (int d = 4; d < 6; d++) {
            int key = c[a] * n * n + (c[b] - n) * n + (c[d] - 2 * n);
            if (tid[key] < 0) tid[key] = nitem++;
            it[k++] = tid[key];
        }
    }
    itype = malloc(sizeof(int) * nitem); need = calloc(nitem, sizeof(int)); have = calloc(nitem, sizeof(int));
    alive = calloc(nitem, sizeof(int)); icnt = calloc(nitem, sizeof(int)); istart = calloc(nitem + 1, sizeof(int));
    for (int i = 0; i < nitem; i++) { itype[i] = i < nwithin ? 0 : (i < tbase ? 1 : 2); need[i] = 1; }
    for (int u = 0; u < m; u++) for (int v = u + 1; v < m; v++) if (cid[u * m + v] >= 0) need[cid[u * m + v]] = R[u * m + v];
    for (size_t q = 0; q < (size_t)nopt * OI; q++) if (oit[q] >= 0) icnt[oit[q]]++;
    for (int i = 0; i < nitem; i++) istart[i + 1] = istart[i] + icnt[i];
    ilist = malloc(sizeof(int) * (istart[nitem] + 1));
    int *fill = calloc(nitem, sizeof(int));
    for (int o = 0; o < nopt; o++) for (int t = 0; t < OI; t++) { int i = oit[(size_t)o * OI + t]; if (i >= 0) ilist[istart[i] + fill[i]++] = o; }
    for (int i = 0; i < nitem; i++) alive[i] = icnt[i];
    cmask = calloc(nopt, sizeof(unsigned long long));
    for (int o = 0; o < nopt; o++) for (int t = 0; t < 6; t++) cmask[o] |= 1ULL << opt[o][t];
    dead = calloc(nopt, sizeof(int)); trail = malloc(sizeof(int) * ((size_t)nopt * 64 + 16)); chosen = malloc(sizeof(int) * 1024);
    A = calloc((size_t)nopt * RZ, sizeof(double)); Bw = calloc((size_t)nopt * RW, sizeof(double));
    resZ = malloc(sizeof(double) * nopt); resW = malloc(sizeof(double) * nopt); zbuf = calloc(nopt, sizeof(double));
    for (int o = 0; o < nopt; o++) { resZ[o] = zd[o]; resW[o] = 1 - zd[o]; }
    spanZ = calloc(1024, sizeof(int)); spanW = calloc(1024, sizeof(int));
    svcap = (long long)nopt * (nfix + 70) + 16; sv_idx = malloc(sizeof(int) * svcap); sv_z = malloc(sizeof(double) * svcap); sv_w = malloc(sizeof(double) * svcap);
    t0 = clock();
    int rootfail = 0;
    for (int f = 0; f < nfix; f++) {            // fixed columns (positive control): Z state only
        fail_flag = 0; zfilter(f); dead[f] = 1; chosen[nch++] = f;
        for (int c = nfix; c < nopt; c++) if (!dead[c] && zbuf[c]) { kill(c); zkills++; }
        for (int c = f + 1; c < nfix; c++) if (zbuf[c]) { fprintf(stderr, "fixed column %d inconsistent\n", c); }
        if (fail_flag) rootfail = 1;
    }
    nch = 0;
    for (int i = 0; i < nwithin; i++) if (alive[i] == 0) rootfail = 1;
    for (int i = nwithin; i < tbase; i++) if (need[i] > alive[i]) rootfail = 1;
    if (probes > 0) {
        double sum = 0, sumlog = 0, mx = 0; long long dsum = 0;
        for (int p = 0; p < probes && !rootfail; p++) {
            int d; double e = probe(&seed, &d); sum += e; sumlog += log10(e); dsum += d; if (e > mx) mx = e;
            if ((double)(clock() - t0) / CLOCKS_PER_SEC > tlimit) { probes = p + 1; break; }
        }
        printf("PROBES %d mean_log10 %.3f log10_mean %.3f log10_max %.3f mean_depth %.2f\n", probes, sumlog / probes, log10(sum / probes), log10(mx), (double)dsum / probes);
        printf("nodes %lld zkills %lld pkills %lld cpu %.2f\n", nodes, zkills, pkills, (double)(clock() - t0) / CLOCKS_PER_SEC);
        return 0;
    }
    int r = rootfail ? 0 : search();
    if (r) { printf("SAT"); for (int i = 0; i < nch; i++) printf(" %d", chosen[i]); printf("\n"); }
    else if (timed_out) printf("UNKNOWN\n");
    else printf("UNSAT_ZFLOAT\n");
    printf("nodes %lld zkills %lld items %d options %d cpu %.2f\n", nodes, zkills, nitem, nopt, (double)(clock() - t0) / CLOCKS_PER_SEC);
    return 0;
}
