#pragma once

// Benchmark mode, used by the benchmark script (Lab2/bench.py):
//   graf <algo> <mode> <n> <density> <seed> [directed]
//     algo     = traverse | paths | extremes | coloring
//     mode     = iter | rec
//     density  = 0..100 (% chance of each extra edge)
//     directed = 0 | 1 (default 0)
// Prints one line:  RESULT time_ns=<algorithm time> answer=<result>
int runBenchmark(int argc, char* argv[]);
