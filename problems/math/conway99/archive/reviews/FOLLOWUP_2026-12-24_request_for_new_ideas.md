# Conway 99: what happened to your ideas, and a request for new ones

24 December 2026. Section numbers refer to Part I of CONWAY99_HANDOFF_FULL.md, which you have. Everything below is newer than that file.

## 1. Why we are writing

We tested your review. Most of what we could check is correct, and none of it moves the existence question. The way it failed is informative, so we describe it first. Then we ask for something different: two or three ideas with a real mechanism, taken from wherever in mathematics the right tool lives.

The goal is to settle whether srg(99,14,1,2) exists, or to get a decisive partial result. We are not asking for audits, for more relaxations of the kind in section 6.5, or for a longer list of directions.

## 2. What we checked in your review

| Your item | What we did | Result |
|---|---|---|
| 3a. Bachoc-Vallentin blocks for V_3 (dim 54) and ker N (dim 132) on the same triple counts | Implemented. Control twin243: your closed forms match the numeric projectors to 1e-15 and the true triple counts pass | Feasible at P = 0 at degrees 4, 6, 10, 14, slack 7e-11 to 2e-9, the same size as the control. Every subset of the three blocks is feasible at degree 10. Nothing is excluded |
| Section 2. dim ker_F7(Q_L) = 2 + dim ker_F7(3I - S) | Tested on our 30 benchmark layers | Correct on 30 of 30. The four connected layers of rank 35 are exactly the ones where 7 divides the number of spanning trees of S |
| Section 2. Q_LW R = 0 and R^2 = 0 mod 7, the five outer equations | Algebra checked by hand | Correct. Not implemented. As you say, they do not reduce the census |
| Lemma 1 (norm at least 22 in H outside L) and Lemma 2 (coordinates at most 2 at norm 28, at most 3 at norm 42) | Proofs checked by hand | Correct, but not new information for the solver. Davis's harmonic script already allows exactly these coordinate ranges on those two shells (we printed them), and as far as we can read it, its translation rule for the triangle frame already gives your triangle bound |
| Idea 1, foundation: Healy-Gardner Theorem 4.2 | Read the paper | It is there as quoted. It is a lower bound on short dual vectors (your text calls it a ceiling). It is unrefereed and uses Beckmann's unrefereed lemma U >= 0 |
| Idea 1, second test: put the type classification into the harmonic system | Ran Davis's system at r = 42 (order 16, degrees 4 to 10, all four frames) with extra constraints as options | Satisfiable. The first model found already has y1 = 0, zero prisms, and every class-0 vector of norm 4 flat (no coordinate +-2). So Lemma 3, even in the form "Type 0 only", cannot make this system infeasible |
| Idea 1: are the norm-28 fields forced at all? | Same system with y1 = 0 and y2(0) = 0 imposed | Satisfiable. The system forces 1,000 vectors of norm 4 in K (462 triangles and 538 others, which matches Healy-Gardner Corollary 4.4) but lets all of them sit in classes +-1. The floor of 238 needs the five-glue rows, which we have not reproduced |
| Idea 1, third test: a packing bound below 238 | Argument | No packing bound can do this. sqrt(2) D_44 has 3,784 vectors of norm 4 with pairwise inner products in {0, +-2}. The review gives no upper bound on the fields |
| 3b. Lemma 1 sieve on 10 to 12 vertices | Not run | It restates that K has no norm-2 vectors in classes +-1, so it removes only very dense subgraphs. Your example needs 25 edges on 12 vertices, and even a rook grid plus three vertices has at most 24. An SDP over all 12-vertex types is out of reach |
| 3c. S_opp on the oriented double cover | Not run | Cube and Wagner counts were tried by Afshan (waves 157, 165 to 169) and stalled on cross-root compatibility. Your trace formulas are unchecked |
| Q2, Q3, Q6 and the two traps | Read. Edge row of the anchor table checked by hand | They agree with our conclusions |

Not checked: the case analysis in Lemma 3, Lemma 4, and the Venkov evaluation on the determinant-126 gluing.

## 3. Why these did not work

1. A floor was answered with a floor. A contradiction needs two bounds that cross, or one quantity computed two ways with different answers. Idea 1 had only lower bounds on the norm-28 fields. This is the wall of section 8, point 1, and the review walked into it while saying it had gone through.
2. The new lemmas were true and already satisfied by solutions we have. Before proposing a constraint, ask whether the satisfying solutions of the existing systems violate it. Ours did not.
3. Averaged relaxations see only the parameters. The eight srg(243,22,1,2) pass every SDP and theta test, as they must. A hypothetical srg(99) looks the same to these tests. A relaxation helps only if one of its inputs is different at 99, and none was.
4. Scope. The best case of Idea 1 removed one of the three surviving ranks.
5. Status of claims. The review stated guesses and derivations in the same confident voice ("100% true", "pierce the walls"). We had to redo each one to learn which kind it was.

## 4. What we are asking for

Find two or three ideas, at most, that could really decide the question, and develop each far enough that we can test it. One idea with a fully worked first lemma is worth more to us than ten directions. Depth matters here much more than coverage, so think for as long as you need.

Any of these would count:

- (a) Nonexistence outright.
- (b) An argument that treats r = 38, 40 and 42 together, or does not use r at all.
- (c) A ceiling: a theorem that forces a prism, a rook graph, a coclique of size 22, a short field, or r < 42. Even one forced object with few isomorphism types would give an exhaustive search an anchor.
- (d) A construction principle that does not rely on symmetry. A real graph has at most two automorphisms, and probably only the identity (section 6.2).

We do not know which way the answer goes. Please do not assume nonexistence.

The methods tried so far come from a narrow band: spectral identities, counting, SDP, and theta series of one lattice at a time. We would like you to look outside it: number theory, arithmetic geometry, tensors, finite geometry, representation theory, coding theory, topology, mathematical physics. Section 7 lists objects attached to the graph that these fields could act on. Section 8 is about one new tool in particular, OpenAI's arithmetic tensor geometry, which we would like you to try seriously.

The one clean proof in this subject is a model for what we mean. Djematene's exclusion of order-3 automorphisms (section 6.2) takes two lattices attached to a quotient matrix, one over Z and one over the Eisenstein integers. Their determinants must agree modulo 3 and are 2 and 1. Two pages, no computer, and it uses the numbers 7 and 11 that belong to 99. We are looking for an argument of that kind that does not need a group.

## 5. What an idea has to contain

1. The mechanism in one sentence: which quantity is bounded above and which below, or which invariant is computed in two ways.
2. What it does at 9 and at 243. Graphs exist there, so the argument has to fail there, and you should say where it fails. If it does not use anything that separates 99 from 243, it is wrong or it is a relaxation.
3. The first nontrivial lemma, with a complete proof we can check by hand.
4. A test that runs on a laptop in under a day, with the outcome expected if the idea is right and if it is wrong. If you can run code, run the test on the control graphs yourself before sending it.
5. Which unrefereed results it relies on (section 5 table, section 6.3).
6. Your probability that it works, and the most likely way it fails.

Label every claim as proved, computed, or guessed. Do not report a number you did not compute. If after real effort you find nothing that meets these six points, say so, and say what single missing statement would unlock the problem.

## 6. Facts an argument can use

Standing notation: A^2 + A = 12I + 2J, eigenvalues 14, 3 (54 times), -4 (44 times). 231 triangles, every edge in exactly one. Q = I + 2A - J has Q^2 = 49(I + J). r = rank of Q over F7.

Things that separate 99 from the rest of the family:

- The family is v = 9, 99, 243, 6273, 494019, with eigenvalue gap 3, 7, 9, 21, 63 (the divisors of 63 above 1). Only at 99 is the gap a prime other than 3. So at 99 the prime 3 (v = 9 * 11, det L = 9 * 7^r) and the prime of the gap are different primes. At 243 they are the same prime.
- 243 = 3^5 and all eight known graphs live in AG(5,3). 99 is not a prime power, so there is no linear representation.
- The signed triangle operator Z = 2 A_3 + A_2 - A_0 on the 231 triangles has only two eigenvalues, 4 (187 times) and -17 (44 times). This happens at 99 and not at 243 (section 9.3).
- r is even, at most 42, and one of 38, 40, 42 if the unrefereed exclusions hold.
- The Krein conditions are strict and the absolute bound is far from tight (section 2.4).
- The extreme profile nobody can exclude: no prism, no rook graph, r = 42, trivial group.

## 7. Objects and fields to connect

"Mined" means others or we have worked it and it is feasible or stalled. "Open" means we found no use of it in our survey. These are pointers. The best idea may come from none of them.

Number theory and modular forms

- Mined: scalar and harmonic theta series of H and K, weight 22 + h on Gamma_0(7). All linear in the shell counts. Satisfiable for r >= 38 (Healy-Gardner Theorem 4.7, our runs).
- Open: constraints that are not linear in shell counts. Siegel theta series of degree 2 count pairs of lattice vectors with a given Gram matrix. The four pair types of triangles (I, D0, D1, D2) are exactly pairs of norm-4 vectors of K with inner product 0, 1, 0, -1, so degree 2 sees the triangle-pair structure that degree 1 averages away. We found no attempt on H or K. Route M9 mentions it only for the rank-32 lattice.
- Open: the Siegel mass and the Siegel-Weil average for the genus of L at r = 38, 40, 42. Is a lattice with minimum 14 and the forced dual shells far from the genus average in a way that can be quantified?
- Open: structure tied to Q(sqrt(-7)), the CM field of level 7. The basis of the weight-22 space is built from the theta series of x^2 + xy + 2y^2. Is there a forced Hermitian or 7-adic module structure on L, H or K?
- Mined: local invariants (2-adic, 7-adic, genus, Milgram). They do not see r.

Arithmetic and finite geometry

- The image C of Q modulo 7 is a totally isotropic subspace of dimension r in F7^99 with the standard form. It is spanned by 99 vectors with entries in {0, +-1}. C-perp / C is a nondegenerate space of dimension 99 - 2r, that is 23, 19 or 15. At r = 42 the plane H / 7H* is anisotropic (your remark; Davis's script uses the same fact).
- Open: the graph as a rational point. It is a rank-44 projector with diagonal 4/9 and off-diagonal entries 1/63 or -8/63, so a point of a subvariety of the Grassmannian Gr(44, 98) cut out by quadrics. Is any p-adic or mod-p shadow of the two-value condition computable?
- Known: the graph is the point graph of a partial quadrangle PQ(2,6,2) in Cameron's sense, with the triangles as lines. 243 is PQ(2,10,2) from the 11-cap in PG(4,3), and 9 is the grid GQ(2,1). We have not searched the literature on partial quadrangles and semipartial geometries for tools (derivation, embeddings, hemisystems). Mined: a 22-coclique gives a 2-(22,4,2) design, and such designs exist.

Tensors and invariant theory

- Open: the triangle tensor X in S^3(Z^99), with X_abc = 1 on triangles. Each slice X_a is a perfect matching on the 14 neighbours of a, and the slices sum to A. Every one-leg flattening is sqrt(14) times an isometry (sum over a, b of X_abc X_abd = 14 if c = d and 0 otherwise), so all three flattening ranks are 99.
- Its cubic form is f(x) = sum over triangles of x_a x_b x_c. On the eigenspace of eigenvalue t we have 6 f(x) + 2 ch(x) = t (t - 1) sum x_a^3, where ch sums x_a x_b x_c over paths b - a - c with b, c not adjacent (computed: residual 1e-12 on twin243 and on the 3 x 3 grid). On twin243 f is not a multiple of sum x^3, so f is an independent cubic invariant of the eigenlattices. Every lattice test so far uses the quadratic form and harmonics along frame vectors. None uses this cubic form.
- Mined: Krein parameters, Terwilliger-type and multipoint SDPs. Feasible.

Codes: ordinary and complete weight enumerators of the F7 and F3 codes are mined and feasible.

Topology: the triangle complex collapses to a graph, because every edge lies in one triangle. Its H_1 has rank 364 and nothing else. A 4-cycle-consistent edge orientation was excluded by Pedrero (ch. 04).

## 8. Arithmetic tensor geometry (OpenAI, November and December 2026)

You may not know this framework, so here is what its two base manuscripts say. They are in the public repository github.com/openai/math, written by an internal OpenAI model. We read the introductions and the statements below, not the proofs. If you can open the files, read them. If you cannot, work from this summary and mark where you are guessing at what the theory says.

- "Euclidean geometry in the asymptotic spectrum of tensors", 24 November 2026, 86 pages: `preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf`
- "Arithmetic tensor geometry", 11 December 2026 edition (first page dated 9 December), 104 pages: `preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf`
- Raw files are under https://raw.githubusercontent.com/openai/math/main/

What they state:

1. Setting. Strassen's asymptotic spectrum of tensors. A spectral point is a function on tensors that cannot increase under restriction (a linear map on each leg), multiplies under tensor product, adds under direct sum, and takes 0 to 0 and 1 to 1. Flattening ranks are examples. If phi(X) < phi(Y) at every spectral point, then the n-th power of X is a restriction of a bounded number of copies of the n-th power of Y.
2. Euclidean prices (first paper, Theorem 1.1, over any field). Place the legs of a tensor at points of a real Hilbert space. There are compatible spectral functionals H for which an index with q values shared among a point set S costs W(S) log2 q, where W is the mean width of the convex hull: the distance for two points, half the perimeter for three. A sum of m tensors costs at most the largest cost plus W(S) log2 m. These functionals see more than flattening ranks. The diagonal tensor and the little Coppersmith-Winograd tensor have equal ranks across every cut and different costs.
3. Two-error bound (ATG paper, Theorem 1.1). Let Y be a product of shared indices and Y = Z + G + L, where Z has b binary fractional digits, G is divisible by 2^q entrywise and L is small in Frobenius norm. Then (1 - alpha - beta)(P(Y) - P(Z)) <= (alpha + beta) diam(S) log D_Y + Delta(S) log 3, with alpha = log(1 + 3 |L| / |Y|) and beta = b / (b + q). So Z cannot be much cheaper than Y. The matrix case (Theorem 2.1) is a rank bound, proved by bounding a minor from below by divisibility and from above by singular values.
4. Transfer across places (Theorems 16.4 and 16.7). Under size and accuracy conditions, a tensor over a number field that is very close to Y at one embedding cannot have cheap approximations at other places (16.4 for archimedean places, 16.7 for places above a prime). The proof takes a field trace. A companion paper, "Adelic comparison for tensors and Hodge filtrations", bounds a weighted sum of local comparison gaps by the height of the tensor, and for scalars this is the product formula.
5. Appendix A. For the code tensor of a subgroup C of a product of finite abelian groups, the cost is exactly a Gaussian average of the logarithms of the cut ranks |pi_S C| |pi_{J-S} C| / |C|.

Status. OpenAI describes the manuscripts as raw research data. They are not refereed. Some dependent results were replayed in Lean by outside mathematicians, who note that this does not show the formal statements match the papers. The repository's history records three manuscripts withdrawn in October over a sign error. Bryant and Tupper have pointed out overlap with their diversity theory. Count every ATG theorem as an unrefereed dependency.

Why it might bear on Conway 99. These are our guesses. We found nobody who has tried.

- Everything arithmetic done on Conway 99 uses matrices: ranks over Q and F7, determinants, Smith forms. At the prime 7 the matrix Q has elementary divisors 1 (r times), 7 (99 - 2r times) and 49 (r times), and det L = 9 * 7^r. In ATG terms these are cut ranks, and the arguments are of the same kind as the minor argument of Theorem 2.1. ATG claims functionals that see what cut ranks miss. The question is whether a two-error bound or an adelic comparison applied to a genuine 3-tensor of the graph constrains r, or the graph, in a way matrices cannot.
- The natural 3-tensor is the triangle tensor X of section 7. Exact decompositions with errors of both kinds exist already: 693 I = 7J + 9 (44I + 11A - 2J) + 11 (27I - 9A + J), and I = Q/7 + 2 P_{-4} + J/9. Applied to the three legs they write X as a sum of 27 pieces in products of eigenspaces of dimension 1, 54 and 44, with denominators at 3, 7 and 11 only. X has full flattening ranks. Is there a cost that X must have and that such a sum cannot reach?
- Modulo 7 there is a three-step filtration C inside C-perp inside F7^99, with pieces of dimension r, 99 - 2r, r. Restricting X to it gives invariants nobody has computed, for instance the cubic form on C. Does a comparison in the style of the Hodge filtration paper tie these to the real dimensions 44 and 54 and to the primes 3 and 11, the way the product formula ties det L to r?
- Controls. The classical 243 graph comes from the ternary Golay code, so its tensors are close to the code tensors of Appendix A, where costs are known exactly. That is where to compute what a proposed invariant equals when a graph exists.
- ATG statements are asymptotic in tensor powers, and Conway 99 is one finite object. A finite tensor still has asymptotic invariants, so this is not fatal, but the argument has to name the exact identity of the graph that is being powered.
- The same repository has two existence results of our type that do not use ATG: the circulant Hadamard conjecture (family 179) and the bound of three mutually unbiased bases in dimension six (family 266, a certified computation). If you can read them, say whether either method transfers.

## 9. Closed. Please do not propose these again

Full table in section 11.2. In short:

- Multipoint spherical or counting SDP through order 9, in both eigenspaces.
- Two-point and three-point SDP on the 231 triangles, with exact identities, now in all three eigenspaces.
- Scalar theta and maximal-extension LPs for r >= 36. Harmonic theta, degrees 4 to 10, four frames, r = 38, 40, 42. The five-lattice system of the rank-36 proof for r >= 38.
- At r = 42: type classification of norm-28 fields inside the harmonic system (section 2 above).
- Local invariants: genus, discriminant form, Milgram, 2-adic and 7-adic symbols.
- Ordinary weight enumerators. Equiangular-line bounds. The Wilbrink-Brouwer argument for (57,14,1,4).
- Venkov degree-2 identity on the rank-32 lattice. Diagonal brackets of the two eigenlattices (your trap 1).
- Local search, symmetric families, projection methods, eleven disjoint rook graphs.
- Exhaustive search from a triangle: 1.4e11 layers, 1e7 to 1e13 nodes each. Other anchors: your table in Q3.
- Automorphisms of order 3, 5, 7, 11, 13 and involutions with 3 or more fixed points.

## 10. How to answer

For each idea, in this order: the mechanism (one sentence), the statement, behaviour at 9 and 243, the first lemma with proof, the laptop test, dependencies, probability and failure mode. Plain statements, each with its status. No more than three ideas. If two of your ideas share a mechanism, merge them.

## 11. What we can run for you

A laptop: 8 processes, 16 GB of memory, a many hours per run. Exact arithmetic in Python or C, SDP (cvxpy with Clarabel), z3, Davis's theta scripts, the eight srg(243) graphs, our 30 benchmark layers and the layer extension code (Parts III and IV of the handoff, with the extractor in Part V). Send a test as a precise specification or as code, and we will run it and send back the output.

## 12. Also
At the end, also suggest a moonshot. if we had a lot more compute, gpus or whatever, what would be the best way to find or disprove conway 99. 