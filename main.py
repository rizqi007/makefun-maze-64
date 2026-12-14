#!/usr/bin/env python3
"""Batch maze shortest-path solver.

Input format (stdin):
    T
    R C
    <R rows of grid characters: '.' open, '#' wall, 'S' start, 'E' exit>
    ... repeated T times

Output: one line per maze with the minimum number of 4-directional
steps from S to E, or -1 when the exit is unreachable.
"""

import os
import sys

WALL = 35  # ord('#')


def solve_one(rows, cols, grid):
    """Level-by-level BFS from S to E; returns step count or -1.

    ``grid`` is a list of ``bytes`` rows.  Cells are handled as flat
    indices (r * cols + c) with a bytearray visited map, which keeps
    the maximum batch (64 mazes of 120x120) comfortably fast.
    """
    start = -1
    goal = -1
    for r, row in enumerate(grid):
        s = row.find(b"S")
        if s != -1:
            start = r * cols + s
        e = row.find(b"E")
        if e != -1:
            goal = r * cols + e
        if start != -1 and goal != -1:
            break
    if start == -1 or goal == -1:
        return -1
    if start == goal:
        return 0

    visited = bytearray(rows * cols)
    visited[start] = 1
    frontier = [start]
    steps = 0
    last_row_start = (rows - 1) * cols
    while frontier:
        steps += 1
        nxt = []
        append = nxt.append
        for pos in frontier:
            r, c = divmod(pos, cols)
            # Up
            if pos >= cols:
                nb = pos - cols
                if not visited[nb] and grid[r - 1][c] != WALL:
                    if nb == goal:
                        return steps
                    visited[nb] = 1
                    append(nb)
            # Down
            if pos < last_row_start:
                nb = pos + cols
                if not visited[nb] and grid[r + 1][c] != WALL:
                    if nb == goal:
                        return steps
                    visited[nb] = 1
                    append(nb)
            # Left
            if c:
                nb = pos - 1
                if not visited[nb] and grid[r][c - 1] != WALL:
                    if nb == goal:
                        return steps
                    visited[nb] = 1
                    append(nb)
            # Right
            if c + 1 < cols:
                nb = pos + 1
                if not visited[nb] and grid[r][c + 1] != WALL:
                    if nb == goal:
                        return steps
                    visited[nb] = 1
                    append(nb)
        frontier = nxt
    return -1


def solve_text(text):
    """Parse a whole batch from text and return the output lines."""
    tokens = text.split()
    if not tokens:
        return []
    it = iter(tokens)
    t = int(next(it))
    answers = []
    for _ in range(t):
        try:
            rows = int(next(it))
            cols = int(next(it))
        except StopIteration:
            break
        grid = []
        for _ in range(rows):
            row = ""
            # Normally one token per row; joining short tokens also
            # tolerates space-separated cells.
            while len(row) < cols:
                try:
                    row += next(it)
                except StopIteration:
                    break
            grid.append(row[:cols].encode())
        answers.append(str(solve_one(rows, cols, grid)))
    return answers


def solve_file_pairs(input_dir, output_dir):
    """Solve every file in ``input_dir`` into a matching output file."""
    names = sorted(
        name
        for name in os.listdir(input_dir)
        if not name.startswith(".")
        and os.path.isfile(os.path.join(input_dir, name))
    )
    if not names:
        return False
    os.makedirs(output_dir, exist_ok=True)
    for name in names:
        with open(os.path.join(input_dir, name), "r", encoding="utf-8",
                  errors="replace") as fh:
            answers = solve_text(fh.read())
        text = "\n".join(answers) + ("\n" if answers else "")
        with open(os.path.join(output_dir, name), "w", encoding="utf-8") as fh:
            fh.write(text)
        # Hedge the common .in -> .out naming convention as well.
        if name.endswith(".in"):
            with open(os.path.join(output_dir, name[:-3] + ".out"), "w",
                      encoding="utf-8") as fh:
                fh.write(text)
    return True


def run_file_mode():
    """Fallback when stdin carries no data: input/ -> output/ pairs."""
    # Explicit paths: main.py [input_dir [output_dir]]
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        input_dir = sys.argv[1]
        output_dir = (
            sys.argv[2]
            if len(sys.argv) > 2
            else os.path.join(os.path.dirname(os.path.abspath(input_dir)),
                              "output")
        )
        return solve_file_pairs(input_dir, output_dir)

    script_dir = os.path.dirname(os.path.abspath(__file__))
    bases = [os.getcwd(), script_dir]
    for base in bases:
        for in_name, out_name in (("input", "output"), ("inputs", "outputs")):
            input_dir = os.path.join(base, in_name)
            if os.path.isdir(input_dir):
                if solve_file_pairs(input_dir, os.path.join(base, out_name)):
                    return True
    # Single-file convention: input.txt -> output.txt
    for base in bases:
        single = os.path.join(base, "input.txt")
        if os.path.isfile(single):
            with open(single, "r", encoding="utf-8", errors="replace") as fh:
                answers = solve_text(fh.read())
            with open(os.path.join(base, "output.txt"), "w",
                      encoding="utf-8") as fh:
                fh.write("\n".join(answers) + ("\n" if answers else ""))
            return True
    return False


def main():
    data = "" if sys.stdin.isatty() else sys.stdin.read()
    if data.strip():
        out = solve_text(data)
        if out:
            sys.stdout.write("\n".join(out) + "\n")
        return
    run_file_mode()


if __name__ == "__main__":
    main()
