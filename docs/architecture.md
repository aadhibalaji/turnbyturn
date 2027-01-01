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

- Measuring a 3x3 scramble's true distance: M8. (The 2x2 has it since M5.)
- Sticker (facelet) output for the visualizer: M10.

## 2x2 distance table (M4)

Code: `solver/src/turn_by_turn/search/two_by_two.py`. Tests:
`solver/tests/test_two_by_two.py`. Results: `docs/benchmarks.md`.

### Which states count

A 2x2 is the corners of a 3x3, so it reuses the M2 move engine and ignores the
edge fields. Rotating the whole cube does not make it more or less solved, so
the DBL corner is held still and only U, R and F turn (9 moves). That leaves
7! × 3⁶ = 3,674,160 states.

`encode` raises `ValueError` for a state whose DBL corner has moved. The M5
solver rotates such a state into the fixed frame first.

### Numbering

```text
index = permutation rank * 729 + twist
```

`twist` reads six corner twists as a base-3 number. The seventh is implied,
because twists sum to 0 mod 3. Solved is 0.

A move changes the arrangement and the twists independently, so each move needs
only a 5,040-entry and a 729-entry lookup. Both are generated from the M2 move
engine, so there is no second set of moves to keep in step.

### Why this is trusted

- Every state is reached, and the deepest is 11 moves away.
- The lookups agree with the move engine on 2,000 sampled states.
- On 5,000 sampled states, using the move engine directly, neighbours differ by
  at most 1 and every unsolved state has a neighbour exactly 1 closer.
- The whole table matches a recorded checksum.

## 2x2 optimal solver (M5)

Code: `solve` in `solver/src/turn_by_turn/search/two_by_two.py`, and
`solver/src/turn_by_turn/cli.py`. Tests: `solver/tests/test_two_by_two.py`,
`solver/tests/test_scramble.py` and `solver/tests/test_cli.py`.

### Walking downhill

The table already holds every state's distance, so solving needs no search.
From a state at distance d, take any move that leads to distance d - 1, and
repeat until 0. That takes exactly d moves, which is the minimum.

### Scrambles that move DBL

The table only covers states with DBL at home, but D, L and B turns can move
it. Exactly one of the 24 whole-cube rotations brings it back, so `solve`:

1. rotates the cube into that position
2. walks downhill using U, R and F
3. renames each move to the face it is on the cube as originally held

The rotations come from the move engine: on a 2x2, U and D' together rotate
the whole cube, as do R L' and F B'.

### What counts as solved

Every face is one colour, however the cube is held (ADR 0002).
`check_solution_2x2` tests this from sticker colours. It shares the move engine
with the solver, but not the table or the rotations. The command replays every
solution through it before printing.

### The saved table

`load_distance_table` checks the saved file against its recorded checksum and
rebuilds it if it is missing or damaged.

## 3x3 blind search (M6)

Code: `solver/src/turn_by_turn/search/blind.py` and
`solver/src/turn_by_turn/benchmarks.py`. Tests: `solver/tests/test_blind.py` and
`solver/tests/test_benchmarks.py`. Results: `docs/benchmarks.md`.

The 2x2 can be mapped in full; the 3x3, with 43 quintillion states, cannot. So
`solve_blind` searches afresh for each scramble, outward from the scrambled
state until it reaches solved. The answer is a shortest solution, but every
state seen must be remembered to avoid repeating it, so memory runs out first.

- **State limit.** The search returns `solution=None` at `max_states` instead of
  exhausting memory. Giving up is never reported as an answer.
- **Counters.** `seen` is states held in memory. `expanded` is states whose
  moves were tried.
- **No separate Dijkstra.** Every move costs 1, so Dijkstra would visit the same
  layers in the same order, with a priority queue as extra work.
- **No pruning or heuristic.** This is the baseline that M8 is compared with. It
  uses the same move engine, so the comparison is about the search.

## Pattern databases (M7)

Code: `solver/src/turn_by_turn/search/pattern_db.py`. Tests:
`solver/tests/test_pattern_db.py`. Results: `docs/benchmarks.md`. Decision:
ADR 0003.

Ignoring some cubies turns the 3x3 into a puzzle small enough to map in full.
Solving the whole cube also solves that smaller puzzle, so the smaller puzzle's
exact distance is a lower bound on the full distance.

| Table | Tracks | States |
|---|---|---:|
| corners | all 8 corners | 8! × 3⁷ = 88,179,840 |
| first edges | UR UF UL UB DR DF | 12!/6! × 2⁶ = 42,577,920 |
| last edges | DL DB FR FL BL BR | 12!/6! × 2⁶ = 42,577,920 |

Each table is a lower bound by itself, so the largest of the three is too. They
are not added together: one move can advance several of them, so a sum could
overestimate.

Each table is filled by breadth-first search from solved, one byte per state.
The table doubles as the frontier: layer d is every entry equal to d.

### Why this is trusted

- Every entry is filled.
- On 3,000 sampled states per table, using the move engine directly, neighbours
  differ by at most 1 and some move always gets exactly 1 closer.
- The bound never exceeds the true distance on any state up to 4 moves from
  solved.

### Not here yet

- Saving the tables to disk, and looking up one state quickly: M8.
