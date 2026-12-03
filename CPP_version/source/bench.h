#pragma once

// Benchmark mode, used by the benchmark script (Lab2/bench.py):
//   graf <algo> <mode> <n> <density> <seed> [directed]
//     algo     = traverse | paths | extremes | coloring
//     mode     = iter | rec
//     n        = number of nodes, 1..20000 (the matrix needs n*n memory)
//     density  = 0..100 (% chance of each extra edge)
//     seed     = 0 or more
//     directed = 0 | 1 (default 0)
// Prints one line:  RESULT time_ns=<algorithm time> answer=<result>
// The answer is the same in every language and mode if the results are the same:
//   traverse : <visited>/<checksum of the BFS order>
//   paths    : <count>/<checksum of all paths, in BFS order>
//   extremes : <count>/<min>/<max>/<cheapest path>/<most expensive path>
//   coloring : <min>/<max>/<cheapest coloring>/<most expensive coloring>
int runBenchmark(int argc, char* argv[]);
