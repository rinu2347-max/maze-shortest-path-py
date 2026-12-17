# maze-shortest-path-py

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/rinu2347-max/maze-shortest-path-py/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/rinu2347-max/maze-shortest-path-py/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

A fast Python 3.13 maze shortest-path solver: reads the mazes in
`/input/<id>.in` (rectangular grids of `#`, `.`, `S`, `E`, separated by one
empty line) and writes one answer per maze to `/output/<id>.out` — the
number of moves in a shortest 4-directional S→E path, or `-1` when the exit
is unreachable.

## Run it

```sh
python3 main.py            # grader mode: /input/<id>.in -> /output/<id>.out
printf 'S.E\n\nS#E\n' | python3 main.py   # local mode: stdin -> stdout
# 2
# -1
```

## How it works

The method is chosen per maze, because open grids, perfect mazes,
serpentines, random walls and no-path traps each punish a different
algorithm:

- **No walls** — the Manhattan distance is exact, answered in O(1) after
  locating `S` and `E`.
- **Dense walls (≥ 44% of cells** — perfect mazes, serpentines) — plain
  level-by-level BFS. The Manhattan heuristic misleads there, so A* would
  only add overhead.
- **Otherwise** — A* with the Manhattan heuristic in two buckets instead of
  a heap: a move changes `g + h` by 0 (toward the exit) or +2 (away), so
  two lists hold the whole frontier. If A* expands many cells while its
  closest approach to the exit is still far — the signature of a no-path
  wall line or staircase trap — it bails out to the plain BFS, which floods
  the reachable side more cheaply than bucket A* would.

The grid is flattened with a wall row padded above and below and the
newline column acting as a wall on both sides, so every cell has four
in-range neighbours (`p-1`, `p+1`, `p-stride`, `p+stride`) with no bounds
checks and no wrap-around from a row end to the next row. Cells translate
to `1 = open`, `0 = blocked/visited`, held in a list of small ints (which
indexes faster than a bytearray in CPython, enough to pay for conversion).

## Verification

- All three public examples from the official kit (`ex1-brief`, `ex2-edges`,
  `p1-practice`) reproduce the reference outputs byte-for-byte.
- 3,000 random mazes (1×N to 30×30, wall shares 0–70%, including no-path,
  single-row and single-column grids) match a simple deque BFS reference.
- Edge cases checked by hand: `SE` → 1, `S#E` → -1, vertical `S/E` → 1,
  2×2 opposite corners → 2, walled-off corners → -1.
- Local benchmarks on 400×400 mazes (CPython 3.12, this machine): open grid
  with 1% walls ≈ 3 ms, lattice of pillars ≈ 1–3 ms, rooms with doors
  ≈ 2–4 ms, random 25% walls ≈ 5–7 ms, perfect maze ≈ 10–20 ms,
  serpentine ≈ 30 ms, no-path wall line ≈ 33 ms (A* bail-out + BFS).

## Edge cases and troubleshooting

- Mazes may touch the grid edge (no wall border); the padding handles it,
  and moves never wrap around.
- One-row and one-column mazes work (the stride/padding logic is uniform).
- If `/input` is missing or holds no `.in` file, the program falls back to
  stdin→stdout for local testing; under the grader it always uses the
  files and prints nothing.
- Output is plain decimal integers, one per line, with a trailing newline;
  `-1` means unreachable, never an error.
- Standard library only, no network, single file (`main.py`).

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
