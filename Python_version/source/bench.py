"""Benchmark mode, used by the benchmark script (Lab2/bench.py):
    python3 main.py <algo> <mode> <n> <density> <seed> [directed]
      algo     = traverse | paths | extremes | coloring
      mode     = iter | rec
      density  = 0..100 (% chance of each extra edge)
      directed = 0 | 1 (default 0)
Prints one line:  RESULT time_ns=<algorithm time> answer=<result>
"""
import sys
import time

from generator import random_graph


def run_benchmark(args):
    if len(args) < 5:
        print("usage: main.py <traverse|paths|extremes|coloring> <iter|rec> <n> <density> <seed> [directed]",
              file=sys.stderr)
        return 1
    algo, mode = args[0], args[1]
    n, density, seed = int(args[2]), int(args[3]), int(args[4])
    directed = len(args) > 5 and args[5] == "1"
    if mode not in ("iter", "rec"):
        print("mode must be iter or rec", file=sys.stderr)
        return 1
    it = mode == "iter"

    g = random_graph(n, density, seed, directed)

    # only the algorithm itself is timed (not the graph building)
    start = time.perf_counter_ns()
    if algo == "traverse":
        order = g.bfs_order(1) if it else g.dfs_order(1)
        end = time.perf_counter_ns()
        answer = str(len(order))
    elif algo == "paths":
        count = g.all_paths_iter(1, n, False) if it else g.all_paths_rec(1, n, False)
        end = time.perf_counter_ns()
        answer = str(count)
    elif algo == "extremes":
        if it:
            g.find_extremes_iter(1, n)
        else:
            g.find_extremes_rec(1, n)
        end = time.perf_counter_ns()
        answer = f"{g.path_count}/{g.min_cost}/{g.max_cost}"
    elif algo == "coloring":
        if it:
            g.find_colorings_iter()
        else:
            g.find_colorings()
        end = time.perf_counter_ns()
        answer = f"{g.min_color_cost}/{g.max_color_cost}"
    else:
        print(f"unknown algo: {algo}", file=sys.stderr)
        return 1

    print(f"RESULT time_ns={end - start} answer={answer}")
    return 0
