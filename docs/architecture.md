# Architecture

## Cube representation (M2)

Code: `solver/src/turn_by_turn/cube.py`. Tests: `solver/tests/test_cube.py`.

### State

A state is a `CubieState`: four tuples of small integers.

| Field | Length | Values | Meaning |
|---|---|---|---|
| `cp` | 8 | 0–7 | which corner cubie sits in each corner slot |
| `co` | 8 | 0–2 | that corner's twist |
| `ep` | 12 | 0–11 | which edge cubie sits in each edge slot |
| `eo` | 12 | 0–1 | that edge's flip |

Slot numbering (Kociemba's standard order):

```text
corners: 0 URF  1 UFL  2 ULB  3 UBR  4 DFR  5 DLF  6 DBL  7 DRB
edges:   0 UR   1 UF   2 UL   3 UB   4 DR   5 DF   6 DL   7 DB
         8 FR   9 FL  10 BL  11 BR
```

Solved is `cp = 0..7`, `ep = 0..11`, all orientations 0.

**Orientation.** A slot's name lists its faces in order, such as `URF`. A
cubie's orientation is the position in that name of the face its reference
sticker sits on. The reference sticker is a corner's U or D sticker, or an
edge's first named sticker. So a corner whose U/D sticker faces U or D has
twist 0. F and B quarter turns flip the four edges they move. U, D, R and L
quarter turns never flip edges.

The state is a `NamedTuple` of tuples, so it is immutable and hashable and can
be used directly as a dict key or set member during search.

### Moves

The metric is the half-turn metric (HTM): 18 moves, `X`, `X2` and `X'` for each
face `X` in U R F D L B. A move is stored as the state it produces from solved,
so applying a move and composing two states are the same operation
(`multiply`):

```text
cp[i] = a.cp[b.cp[i]]
co[i] = (a.co[b.cp[i]] + b.co[i]) mod 3      (edges likewise, mod 2)
```

Slot `i` after move `b` receives the cubie from slot `b.cp[i]`. That cubie
keeps the twist it had and gains the twist `b` adds there.

Only the six clockwise quarter turns are entered by hand. `X2` and `X'` are
built by composing them two and three times, so the moves cannot contradict
one another.

### Why this is trusted

The move tables are checked against an independent oracle in the tests. The
oracle rebuilds each quarter turn by rotating cubie positions and sticker
directions in 3D, and the two must match entry by entry.

The tests also cover the SPEC §9 invariants:

- every move applied 4 times is the identity
- every move followed by its inverse is the identity
- R U R' U' repeated 6 times is the identity

They also check known sequence orders: R U = 105, R F = 105, and
R U2 D' B D' = 1260. Finally, random 50-move sequences must keep the
physical laws:

- the corner twists always sum to a multiple of 3
- the number of flipped edges is always even
- the corner and edge permutations always have equal parity

Order checks alone were not enough. During M2, inverting L's twists or
dropping F's edge flips passed every order and invariant test. Only the
geometric oracle caught them.

## Notation, scrambles, and validation (M3)

Code: `solver/src/turn_by_turn/notation.py` and
`solver/src/turn_by_turn/scramble.py`. Tests: `solver/tests/test_notation.py`
and `solver/tests/test_scramble.py`.

### Notation

A move sequence is a whitespace-separated string of the 18 HTM move names,
such as `R U2 R'`. `parse` turns it into a list of names and `format_moves`
turns the list back into the string. Anything else raises `ValueError` and
names the bad token: lowercase or wide moves, slices, rotations, and `R2'`.
`invert` reverses the sequence and inverts each move, so it undoes the
sequence.

### Scrambles

`random_scramble(length, rng)` picks random moves with two rules:

- no face is turned twice in a row (`R R'` would cancel)
- opposite faces always come in the order U-D, R-L, F-B (`U D` and `D U` are
  the same state, and `U D U` is really `U2 D`)

A seeded `random.Random` makes a scramble reproducible. **A scramble of
length n is at most n moves from solved, and it can be fewer.** Anything that
reports results "by depth" (M6, M8, M9) must measure the true distance, not
assume it.

### Validation: what a real cube can reach

`validate(state)` checks that the shape and ranges are right. It then checks
three laws that every move preserves, so every reachable state obeys them:

| Law | Why every move preserves it | Breaking it by hand |
|---|---|---|
| Corner twists sum to 0 mod 3 | Each quarter turn adds twists 1+2+1+2 or 0 | twist one corner |
| Edge flips sum to 0 mod 2 | A quarter turn flips 0 or 4 edges | flip one edge |
| Corner and edge permutation parity match | A quarter turn is a 4-cycle on corners *and* a 4-cycle on edges: odd and odd | swap two edges |

Solved obeys all three, so a state that breaks any of them cannot be reached
from solved. Together they show that only 1 in 12 of the ways to assemble
the pieces is reachable (3 × 2 × 2). The tests build each broken state by
hand and check that `validate` rejects it. They also check that no random
move sequence can repair the break.

### Replay checking

`check_solution(start, moves, claimed_length)` replays the moves from
scratch. It returns true only if they reach solved in exactly
`claimed_length` moves. It uses the move engine but none of the search
code, so a solver bug cannot vouch for its own output. The move engine
itself is checked by the geometric oracle in M2.

### Not here yet

- Integer encoding of states for BFS tables: M4.
- Measuring a scramble's true distance: M5 (2x2) and M8 (3x3).
- Sticker (facelet) output for the visualizer: M10.
