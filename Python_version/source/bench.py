"""Benchmark mode, used by the benchmark script (Lab2/bench.py):
    python3 main.py <algo> <mode> <n> <density> <seed> [directed]
      algo     = traverse | paths | extremes | coloring
      mode     = iter | rec
      n        = number of nodes, 1..20000 (the matrix needs n*n memory)
      density  = 0..100 (% chance of each extra edge)
      seed     = 0 or more
      directed = 0 | 1 (default 0)
Prints one line:  RESULT time_ns=<algorithm time> answer=<result>
The answer is the same in every language and mode if the results are the same:
  traverse : <visited>/<checksum of the BFS order>
  paths    : <count>/<checksum of all paths, in BFS order>
  extremes : <count>/<min>/<max>/<cheapest path>/<most expensive path>
  coloring : <min>/<max>/<cheapest coloring>/<most expensive coloring>
"""
import sys
import time

from generator import random_graph

MOD = 1_000_000_007
ALGOS = ("traverse", "paths", "extremes", "coloring")


def usage(why):
    print(f"error: {why}\n"
          "usage: main.py <traverse|paths|extremes|coloring> <iter|rec> <n> <density 0-100> <seed> [directed 0|1]",
          file=sys.stderr)
    return 1


def read_number(text):
    """The whole number in text, or None if it is not one."""
    try:
        return int(text)
    except ValueError:
        return None


def join(values, sep):
    return sep.join(str(v) for v in values) if values else "-"


def run_benchmark(args):
    if len(args) < 5:
        return usage("not enough arguments")
    algo, mode = args[0], args[1]
    n, density, seed = read_number(args[2]), read_number(args[3]), read_number(args[4])
    directed = read_number(args[5]) if len(args) > 5 else 0
    if algo not in ALGOS:
        return usage(f"unknown algo: {algo}")
    if mode not in ("iter", "rec"):
        return usage("mode must be iter or rec")
    if n is None or not 1 <= n <= 20000:
        return usage("n must be a number between 1 and 20000 (the matrix needs n*n memory)")
    if density is None or not 0 <= density <= 100:
        return usage("density must be 0..100")
    if seed is None or seed < 0:
        return usage("seed must be a number >= 0")
    if directed not in (0, 1):
        return usage("directed must be 0 or 1")
    it = mode == "iter"

    g = random_graph(n, density, seed, directed == 1)

    # only the algorithm itself is timed (not building the graph or the answer)
    start = time.perf_counter_ns()
    if algo == "traverse":
        order = g.bfs_order(1) if it else g.bfs_order_rec(1)
        end = time.perf_counter_ns()
        h = 0
        for k, v in enumerate(order):
            h = (h + (k + 1) * v) % MOD
        answer = f"{len(order)}/{h}"
    elif algo == "paths":
        count = g.all_paths_iter(1, n, False) if it else g.all_paths_rec(1, n, False)
        end = time.perf_counter_ns()
        answer = f"{count}/{g.path_checksum}"
    elif algo == "extremes":
        if it:
            g.find_extremes_iter(1, n)
        else:
            g.find_extremes_rec(1, n)
        end = time.perf_counter_ns()
        answer = (f"{g.path_count}/{g.min_cost}/{g.max_cost}"
                  f"/{join(g.cheapest, '-')}/{join(g.priciest, '-')}")
    else:  # coloring
        if it:
            g.find_colorings_iter()
        else:
            g.find_colorings()
        end = time.perf_counter_ns()
        answer = (f"{g.min_color_cost}/{g.max_color_cost}"
                  f"/{join(g.min_color[1:], '')}/{join(g.max_color[1:], '')}")

    print(f"RESULT time_ns={end - start} answer={answer}")
    return 0
