# Exact certificates for the Kalai cascade proof

This supplement accompanies the computer-assisted proof for
`(d,n) = (3,8), (4,9)` in ICM problem `1994-geom-242`.
It contains only two finite checks. Every result is computed from scratch:
there are no input datasets, preset witnesses used as certificates, solver
dependencies, floating-point decisions, or historical search logs.

## Reproduction

Use CPython or a compatible Python 3.10+ interpreter. Do not use `-O`.
From this directory run:

    python verify_all.py

This runs a source AST audit, then both certificate modules. An error or
failed assertion exits nonzero. For an isolated smoke test, use
`python -E -s -S -B verify_all.py`. The source audit distinguishes local
imports from standard-library imports and rejects floating/complex
literals, true division and conversion calls. Timers use integer
nanoseconds; timing does not enter any mathematical test.

The recorded run in `expected_output.txt` uses CPython 3.12.16 on Linux
x86_64. Timings vary. The SHA-256 manifest covers the sources, this README,
and the recorded output (not the manifest itself).

## Mathematical scope

The following parts of the paper are theoretical and do not call this code:
the all-dimensional `n=d+4` theorem, contraction of coincident Gale marks,
the Type A Gale–Sylvester–Gallai three-coloring theorem, the rank-five
left-kernel obstruction for an induced seven-cycle with at least eight
distinct marks, and the direct open-star Borsuk–Ulam argument. That last
argument uses the graph obstructions established elsewhere in the proof;
the open-star step itself requires no enumeration.

Here **K counts distinct marks in a four-dimensional dual polytope**. Marks
need not be vertices. The proofs never assume that the original point
configuration has no repeated positions or is in general position.
The main proof uses the two certificates below only when K is 8 or 9.
Its K≤7 branch is treated separately by contraction and the lower-dimensional
argument.

## 1. Five-cycle certificate

For an induced five-cycle in the covering graph, choose its five facet
slacks. Their nonzero supports lie on vertices or open edges of the
complementary pentagon. Each of its five edges must receive a marked point.
Taking one such column per edge gives a cyclic bidiagonal determinant with
two positive terms. Thus the slack map is invertible in homogeneous
coordinates, and it is legitimate to normalize the marks into the standard
4-simplex by dividing by the sum of the slack coordinates.

`verify_c5_layouts.py` starts with one mark per open edge and enumerates all
multisets of K−5 extra types, with at most one per endpoint. On a given open
edge, indices denote increasing position, not prescribed sample positions.
For each number e of extra endpoints there are C(5,e) endpoint choices and
C(K−5−e+4,4) ways to distribute remaining marks among five edges. The
raw totals are 170 and 450. The five coordinate-zero sets must be actual
facets, so each must have homogeneous rank four. Applying that exact test
leaves 140 and 410 layouts, respectively. No rotations or reflections are
identified. Additional facet coincidences need not be assumed or tested.

For every nonadjacent coordinate pair a,b, all marks incident with a go on
the positive side and all marks incident with b on the negative side.
The remaining coordinates form an isolated endpoint and a bridge edge.
At most one sign change along the ordered bridge makes strict separation
possible. After assigning those coefficients, choose the coefficient at a
large positive, and solve for the coefficient at b so the separating
functional vanishes at the center. It is then large negative since every
center coordinate is positive.

Each side misses the other side's coordinate. On the remaining four
coordinates, the script finds a four-column perfect matching and checks
every support component. It is a tree with one singleton column, or a tree
with one doubled edge. Leaf expansion gives a nonzero product in the first
case and reduces the second to the determinant of two distinct ordered
marks on the doubled edge. Appending the center gives a five-column minor
equal, up to sign, to the four-column minor times the positive omitted
center coordinate. This proves rank after centering for **every** permitted
continuous realization. Disjoint partitions are counted without orientation.

## 2. Long-cycle certificate

`verify_long_odd_cycles.py` works with omission sets: two selected facets
are adjacent in the covering graph exactly when their omission sets are
disjoint. Rows are distinct and incomparable, and have size at most K−4,
since a facet contains at least four homogeneous independent marks. They
have size at least two: a singleton would force two consecutive nonneighbors
of its row both to contain that singleton. Empty omission sets are
impossible for proper facets. An induced odd cycle of length at least 11
contains an induced ten-vertex path among ten consecutive vertices.

Four, five, or six slack rows that vanish on at least two, one, or zero
distinct marks, respectively, must be linearly dependent. For a nonnegative
matrix with nonzero rows, any dependence splits into positive and negative
parts with the same union of supports. This is a necessary test for
dependence; the program never treats it as sufficient for realization.

Two complete generators are compared on their full sets of surviving row
sequences. The first splits classes of columns with the same prefix. The
second appends candidate omission bitmasks and imposes canonical order
within each equal-prefix class. Equal histories are not collapsed into one
mark. The dependence tests are also independent: one uses a map of unions
to subfamilies, and the other tests pairs of disjoint submasks. Prefix
pruning is valid because all necessary constraints already tested concern
unchanged rows on the same K marks. No combinatorial search is time-capped.

For K=8,9 neither C9 nor P10 survives. Four-dimensional spanning requires
K≥5; the program also checks K=5,6,7 to clarify the scope. For K=7 the
remaining row sequences all have triple omissions. In the rank-two affine
Gale diagram each is a strict positive circuit. A small perturbation may
make all projective lines distinct without changing the required triple
signs. Cut the projective order just before the first label, enumerate the
other six, and solve the exact parity constraints: in each triple the
endpoints of the order have the same sign and the middle has the opposite
sign.

**The unrestricted claim “P10 is impossible for all K≤9” is false.**
The K=7 check finds realizable row sequences and prints one integer Gale
witness generated from scratch. To obtain its affine configuration, take
as homogeneous rows a basis of the orthogonal complement of the two Gale
columns, using the all-ones row first. The program scales the Gale rows
positively so they sum to zero, by summing the positive bracket
coefficients of the selected triples. All pairs of Gale rows are
independent, so the homogeneous configuration has distinct marks. Each
selected triple is a minimal positive dependence and hence the omission
set of a true facet. Their disjointness pattern is the induced P10.
It does not affect the K=8,9 exclusions used in the paper.

In the output, **States** counts layout candidates for C5, or recursion
visits across the two independent generators plus tested projective orders
for the long-graph module. **Support** counts the surviving canonical
omission sequences before the seven-mark Gale filter. **Solutions** is
the count of those sequences after that filter, not a count of geometric
realizations or a quotient by path reversal.

## Complete example output

```text
Python 3.12.16 (CPython, Linux x86_64)
AST: stdlib only [ast, collections, functools, itertools, pathlib, platform, sys, time]; 2 local modules; no floating-point syntax or calls
Module / case     States  Check        Result
C5/K=8               170  140/140 (100%) min splits=2
C5/K=9               450  410/410 (100%) min splits=4
verify_c5_layouts: 0.486783079 s
C9/K=5                 2  agree        support=0; solutions=0
C9/K=6                12  agree        support=0; solutions=0
C9/K=7              2548  agree        support=3; solutions=0
C9/K=8              1950  agree        support=0; solutions=0
C9/K=9              5838  agree        support=0; solutions=0
P10/K=5                2  agree        support=0; solutions=0
P10/K=6               12  agree        support=0; solutions=0
P10/K=7             6914  agree        support=9; solutions=3
P10/K=8             1976  agree        support=0; solutions=0
P10/K=9             5862  agree        support=0; solutions=0
verify_long_odd_cycles: 1.815381997 s
P10/K=7 witness (omission masks): (112, 14, 97, 28, 67, 44, 82, 41, 70, 25)
P10/K=7 witness (integer Gale rows): ((7, 0), (-8, -8), (-10, -60), (17, 85), (-9, -36), (-10, -20), (13, 39))
PASS: both paper certificates verified in 2.319621839 s total
```
