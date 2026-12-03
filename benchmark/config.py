"""All the default settings of the benchmark in one place.

Everything here can also be overridden from the command line (see Lab2/bench.py --help).
"""
from pathlib import Path

BENCH_DIR = Path(__file__).resolve().parent
LAB_DIR = BENCH_DIR.parent              # Lab2/ (holds CPP_version, Java_version, Python_version)
RESULTS_DIR = LAB_DIR / "results"       # Lab2/results/, every run gets its own subfolder here

MODES = ["iter", "rec"]   # iterative / recursive
REPEATS = 3               # how many times each (language, algo, mode, n) is run
TIMEOUT_S = 30.0          # a run taking longer is killed; bigger sizes for that combo are skipped
SEED = 42                 # same seed -> same random graph in every language
GRAPH_TYPES = ["undirected", "directed"]   # every run benchmarks both kinds of graphs
DRAW_MAX_N = 20           # graphs with at most this many nodes get a picture in results/<run>/graphs/

# Per algorithm: the graph sizes (number of nodes) to test and the edge density (%).
# paths / extremes / coloring are exponential, so they get small sizes.
ALGORITHMS = {
    "traverse": {"sizes": [250, 500, 1000, 2000, 3000], "density": 10},
    "paths":    {"sizes": [8, 10, 12, 14, 16],           "density": 30},
    "extremes": {"sizes": [8, 10, 12, 14, 16],           "density": 30},
    "coloring": {"sizes": [6, 8, 10, 12, 13],           "density": 30},
}
