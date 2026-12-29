# Structural probes, 23 Dec 2026

## Eleven disjoint 3x3 grids
- Facts: a grid's outside vertices each see exactly one grid vertex (90 = 9 x 10), so 11 disjoint grids partition V with a
  perfect matching between every two grids. Conditions reduce to permutation matrices P_ij with
  sum_{k != i,j} P_ik P_kj = 2J - P_ij - R P_ij - P_ij R (R = 3x3 rook graph).
  Each point's 5 crossing lines give a perfect matching on the other 10 grid labels; there are C(11,3) = 165 crossing lines,
  so if every triple of grids carries one line, each grid's 9 points form a 1-factorisation of K10.
- Prior work: 1337isnot1337 research/grids-and-triangles/affine_grids.md (affine matchings only, excluded);
  harrisonpedrero ch.07 section 2 (spectrum, at most 4 anti-isomorphic grids). The general case was not found.
- Probe (gridsa.c, 55 s each): annealing inside the grid space reached CAISc 3021 and 3039; a free 2-switch control
  reached 3061. The ansatz does not make local search easier.

## Coclique of size 22 (Hoffman bound)
- Then outside vertices = blocks of a 2-(22,4,2) design, no two blocks sharing 3 points, and the outside graph D satisfies
  (D + I) N = 2J and (D^2 + D)_{ww'} = 2 - |w cap w'|. Derived: spec D = 10, (-1)^21, 3^33, (-4)^22; D contains 77 lines
  (each block on 3); every grid meets the coclique in exactly 2 points.
- Probe: generic annealing and CP-SAT did not produce a design in 40 to 60 s; cyclic designs on Z11 x {0,1} come in < 1 s.
  For two cyclic designs: LP relaxation of the linear part feasible (fractional); CP-SAT UNKNOWN on the linear part (20 s)
  and on the full problem (60 s). Not a quick lottery; would need a dedicated solver.
