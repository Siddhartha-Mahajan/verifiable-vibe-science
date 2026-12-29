# Autoresearch state

Loop started: 2026-12-22 05:09 IST (stop by 08:09 IST)

## Starting bests (sprint 0 seeds; for current bests see Final summary below)
- SCORE 4103: archive/graphs/S004103_C3839_L11298_L21694_2f38a0b8c8e6.edges (Z/44, orbits 44+44+11; CAISc 3839, L1 1298, L2SQ 1694, 44 perfect neighbourhoods)
- min L2SQ 1518: archive/graphs/S004389_C3531_L11452_L21518_b6ef9a5b5b74.edges (Z/44, from orb_J fresh start)
- max CAISc 4070: archive/graphs/S007766_C4070_L11760_L25126_94baea5f3c22.edges

## Known so far (before the loop)
- Free-space 2-switch annealing from random starts tops out near CAISc 3100-3200; local moves from 3811, 4070 and 3839 found nothing (3839 is a strict 2-switch local optimum on CAISc and L1).
- Orbit-structured search is what works: Z/44 with orbits 44+44+11 gives the best graphs. orb_J.c (single orbit toggles, allows temporary degree deviation) crosses basins that fixed-degree 2-switches cannot; it reached L2SQ 1518 in seconds from a fresh Z/44 start.
- A screen of about 1,500 other orbit structures (10-40 s each) found nothing above CAISc 3,789 (orders 72, 84, 90); short screens are weak for large variable counts.
- CP-SAT (ortools) is available in the venv; cpsat_*.py in sprint_000_baseline/code are starting points for exact neighbourhood solves.

## Tried in the loop
See LEDGER.tsv, sprints/*/RESULT.md and the Final summary below.
Rule change (user, about 06:00): plateau stop is now 12 sprints without a new best SCORE; 3 h cap unchanged.

Sprints 1-6 (details in sprints/*/RESULT.md): no new best SCORE. Engine gsa.c (sprint_003+) is about 20x faster
than orb_J. Z/44 44+44+11 returns 4103 from random; relaxations and free-space LNS never go below 4103.
Sprint 6 local-frame group g42b gives new best L2SQ 1512 (S004536_*.edges).

Sprint 10 (about 06:52): NEW BEST SCORE 4074, archive/graphs/S004074_*.edges (frame + g42b, parallel tempering).
Plateau counter reset to 0. Next: exploit 4074 (sprint 11), recombination (sprint 12).

## Final summary (loop 05:09 to 07:57 IST, 22 Dec 2026; stopped because no further full sprint fits in the 3 h cap)

Numbers from verifier/verify.py. 15 sprints; audit of 46 archived graphs OK. Only sprint 10 improved the best SCORE.

Best graphs (archive/graphs/):
- SCORE 4074 (CAISc 3648, B 1302, L1 1344, L2SQ 1428, new min L2SQ): three non-isomorphic graphs, all with
  automorphism group of order 42 and orbits 1,14,42,42:
  S004074_C3648_L11344_L21428_425f6ebd4886.edges (eig>3 31, triangles 273)
  S004074_C3648_L11344_L21428_0a5cb4d62b3f.edges (eig>3 16, triangles 245, 15 perfect neighbourhoods)
  S004074_C3648_L11344_L21428_bd1b6cd34132.edges (eig>3 13, triangles 245, 15 perfect neighbourhoods)
- min L1 1298: S004103_C3839_L11298_L21694_2f38a0b8c8e6.edges (previous best SCORE 4103)
- max CAISc 4070 (unchanged): S007766_C4070_L11760_L25126_94baea5f3c22.edges
- also on the front: S004200_C3774_L11344_L21680_5ba84c8c818a.edges (|Aut| 84)

What worked:
- gsa.c (rows of A^2 only for vertex-orbit representatives): arbitrary groups, over 1M moves/s per process.
- Forcing one perfect vertex and its 84 labelled second neighbours, under signed permutations of the 7 matched
  pairs (sprint 6). The order-42 group gave 1512 L2SQ there, then 4074 under parallel tempering (sprint 10);
  plain short restarts find 4074 again from random in about 105 s (sprint 11).

What did not work:
- Z/44 (44+44+11): always 4103. CP-SAT (sprint 7) did not prove it: lower bound 396, best 4103.
- Relaxing symmetry from 4103 or 4074, free-space ruin-recreate (lns.c), crossover populations: nothing lower.
- Z/11, Z/9, Z/3, Z/33 long runs: far above (search printouts about 4700 to 5800 from fresh starts). This shows
  the search is weak there, not that nothing lower exists.
- z44_fix (sprint 4) never reached a 14-regular graph; its DONE line shows unset sentinel values, not metrics.

Suggested next sprints:
1. Other local frames: two adjacent or several perfect vertices imposed (4074 variants have 15), or a perfect
   triangle, then signed-permutation groups.
2. All cyclic and metacyclic subgroups of the frame symmetry with 2 to 3 minute runs and several seeds
   (18 s screens miss minima: g42b needed about 100 s).
3. Explain the value 4074 in the order-42 space (exact CP-SAT there; few variables).
4. Constraint weighting (prepared idea, never run).

## Round 2 (started 2026-12-22 11:48 IST, stop by 14:48 IST; numbering from sprint 016)
Plateau counter at start: 0 (round 2 counts fresh). Best SCORE at start: 4074.

- Sprint 016 (perfect15): forcing 0 and all of N(0) perfect (exact rows) on the frame is linear in the orbit
  variables, so CP-SAT can enumerate. Exact minima: g42b 5082, g42a 5082, g84 5880; several order 12/20/24 groups
  infeasible. g21/g14 not proved (best 6216/7994). Dead end under symmetry. New tools: code/perfect.py (enumerate),
  code/popt.py (CP-SAT minimise SCORE on frame space, optional exact rows, optional hint), code/pt2.c (pt.c plus
  penalty weight W on rows of a vertex set, writes _P.edges = best with those rows exact).
- Sprint 017 (exact42): CP-SAT on the g42b frame space, 11 min, 3 workers: best 4074 (hint), lower bound 504. Not
  proved; product linearisation is too weak.
- Sprint 018 (actionstemper): six next-best order-42 actions without the frame, 150 s gsa restarts each: best 4578
  (B_42-42-7-7-1, B_42-21-21-7-7-1). pt.c tempering was worse than gsa restarts there.
- Sprint 019 (cplns): exact CP-SAT large-neighbourhood search (code/cplns.py) from 4074 in g21 frame, g42b
  without frame and Z7 frame: no equal-or-better neighbour in any round, even with 110 of 498 variables free.
- Note (coordinator, 12:30): sprints_agy (separate agent) has pt_gls.c (constraint-weighted tempering; re-finds
  4074 in g42b in 36 s) and a CAISc 4134 graph in a Z/3 x Z/12 triangle frame; four of its graphs were imported
  to the archive as sprint 0. Keep to 2 own workers while load > 6.
