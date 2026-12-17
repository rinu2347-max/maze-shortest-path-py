"""Fastest maze shortest-path solver (Python 3.13, standard library only).

Input : the single /input/<id>.in file -- one or more rectangular mazes
        ('#' wall, '.' open, 'S' start, 'E' exit), mazes separated by one
        empty line. With no /input directory it reads stdin instead,
        which is handy for local checks.
Output: /output/<id>.out -- one line per maze, in order: the number of
        moves in a shortest 4-directional S->E path, or -1 if unreachable.

Method, chosen per maze because the hidden set mixes open grids, perfect
mazes, serpentines, random walls and no-path traps:

* No walls at all  -> the Manhattan distance is exact.
* Dense walls (>= 44% of cells: perfect mazes, serpentines) -> plain
  level-by-level BFS on a flat padded byte grid. A* heuristics mislead
  there and only add overhead.
* Otherwise -> A* with the Manhattan heuristic in two buckets. A move
  changes g+h by 0 (toward the exit) or +2 (away), so two lists replace
  a heap. If A* expands too many cells without finishing (the signature
  of a no-path wall line / staircase trap, where it would flood the
  whole reachable side at bucket overhead), it bails out to the plain
  BFS, which floods the same side more cheaply.

The grid is padded with a wall row above and below and uses the newline
column as a wall on both sides, so every cell has four in-range
neighbours (p-1, p+1, p-stride, p+stride) with no bounds checks and no
wrap-around. Cells are translated to 1 = open, 0 = blocked/visited.
"""

import os
import sys

_TABLE = bytes(0 if c in (35, 10) else 1 for c in range(256))  # '#' and '\n' block


def _bfs(grid, start, goal, stride):
    """Level-by-level BFS; marks visited cells 0 in `grid`. Returns distance or -1."""
    grid[start] = 0
    front = [start]
    depth = 0
    while front:
        nxt = []
        append = nxt.append
        depth += 1
        for p in front:
            q = p - 1
            if grid[q]:
                if q == goal:
                    return depth
                grid[q] = 0
                append(q)
            q = p + 1
            if grid[q]:
                if q == goal:
                    return depth
                grid[q] = 0
                append(q)
            q = p - stride
            if grid[q]:
                if q == goal:
                    return depth
                grid[q] = 0
                append(q)
            q = p + stride
            if grid[q]:
                if q == goal:
                    return depth
                grid[q] = 0
                append(q)
        front = nxt
    return -1


def _astar(grid, start, goal, stride, soft_cap, hard_cap):
    """Bucket A* (Manhattan heuristic). Returns distance, -1, or None if an
    expansion cap is hit first (caller then falls back to _bfs; `grid` is
    left untouched). The soft cap only bails while the closest approach to
    the exit is still far (min h > 60): that is the no-path trap signature,
    whereas a twisting but real path keeps closing in. Queue entries encode
    (cell << 19) | g; g < 2**19 because a maze has at most 400,000 cells."""
    goal_r, goal_c = divmod(goal, stride)
    start_r, start_c = divmod(start, stride)
    dist = [999999999] * len(grid)
    dist[start] = 0
    cur = [start << 19]  # cells whose f = g + h is the current value
    nxt = []             # cells whose f is current + 2
    f = abs(start_r - goal_r) + abs(start_c - goal_c)
    min_h = f
    expanded = 0
    while cur or nxt:
        cur_append = cur.append
        nxt_append = nxt.append
        while cur:
            code = cur.pop()
            p = code >> 19
            g = code & 524287
            if dist[p] != g:
                continue  # stale entry, a cheaper route was found later
            if p == goal:
                return g
            expanded += 1
            h = f - g
            if h < min_h:
                min_h = h
            if expanded > hard_cap or (expanded > soft_cap and min_h > 60):
                return None
            r, c = divmod(p, stride)
            ng = g + 1
            q = p - 1
            if grid[q] and ng < dist[q]:
                dist[q] = ng
                (cur_append if c > goal_c else nxt_append)(q << 19 | ng)
            q = p + 1
            if grid[q] and ng < dist[q]:
                dist[q] = ng
                (cur_append if c < goal_c else nxt_append)(q << 19 | ng)
            q = p - stride
            if grid[q] and ng < dist[q]:
                dist[q] = ng
                (cur_append if r > goal_r else nxt_append)(q << 19 | ng)
            q = p + stride
            if grid[q] and ng < dist[q]:
                dist[q] = ng
                (cur_append if r < goal_r else nxt_append)(q << 19 | ng)
        cur, nxt = nxt, []
        f += 2
    return -1


def solve_maze(maze):
    """Shortest S->E path length in one maze (bytes, rows joined by b'\\n'), or -1."""
    nl = maze.find(b"\n")
    cols = len(maze) if nl < 0 else nl
    if cols == 0:
        return -1
    rows = maze.count(b"\n") + 1
    stride = cols + 1
    start = maze.find(b"S") + stride
    goal = maze.find(b"E") + stride
    if start < stride or goal < stride:
        return -1
    walls = maze.count(b"#")
    if walls == 0:
        sr, sc = divmod(start, stride)
        gr, gc = divmod(goal, stride)
        return abs(sr - gr) + abs(sc - gc)
    pad = b"\n" * stride
    # A list of small ints indexes faster than a bytearray in CPython,
    # enough to pay for the conversion on large mazes.
    grid = list((pad + maze + b"\n" + pad).translate(_TABLE))
    cells = rows * cols
    if walls * 100 >= cells * 44:
        return _bfs(grid, start, goal, stride)
    answer = _astar(
        grid, start, goal, stride, max(12000, cells // 10), max(30000, cells // 4)
    )
    if answer is None:
        answer = _bfs(grid, start, goal, stride)
    return answer


def main():
    data = None
    out_path = None
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    for name in names:
        if name.endswith(".in"):
            with open("/input/" + name, "rb") as fh:
                data = fh.read()
            out_path = "/output/" + name[:-3] + ".out"
            break
    if data is None:  # local use: stdin -> stdout
        data = sys.stdin.buffer.read()
    answers = []
    for maze in data.strip(b"\n").split(b"\n\n"):
        if maze:
            answers.append(str(solve_maze(maze.rstrip(b"\n"))))
    text = "\n".join(answers)
    if text:
        text += "\n"
    if out_path is None:
        sys.stdout.write(text)
    else:
        with open(out_path, "w") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
