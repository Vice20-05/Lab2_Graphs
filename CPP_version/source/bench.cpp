#include "bench.h"
#include "generator.h"

#include <chrono>
#include <iostream>
#include <string>

using namespace std;

int runBenchmark(int argc, char* argv[]) {
    if (argc < 6) {
        cerr << "usage: " << argv[0]
             << " <traverse|paths|extremes|coloring> <iter|rec> <n> <density> <seed> [directed]\n";
        return 1;
    }
    string algo = argv[1], mode = argv[2];
    int n = stoi(argv[3]);
    int density = stoi(argv[4]);
    uint64_t seed = stoull(argv[5]);
    bool directed = argc > 6 && string(argv[6]) == "1";
    bool iter = (mode == "iter");
    if (!iter && mode != "rec") { cerr << "mode must be iter or rec\n"; return 1; }

    Graf g = randomGraph(n, density, seed, directed);
    string answer;

    // only the algorithm itself is timed (not the graph building)
    auto start = chrono::steady_clock::now();
    if (algo == "traverse") {
        vector<int> order = iter ? g.bfsOrder(1) : g.dfsOrder(1);
        answer = to_string(order.size());
    } else if (algo == "paths") {
        long long count = iter ? g.allPathsIter(1, n, false) : g.allPathsRec(1, n, false);
        answer = to_string(count);
    } else if (algo == "extremes") {
        if (iter) g.findExtremesIter(1, n); else g.findExtremesRec(1, n);
        answer = to_string(g.getPathCount()) + "/" + to_string(g.getMinCost()) + "/" + to_string(g.getMaxCost());
    } else if (algo == "coloring") {
        if (iter) g.findColoringsIter(); else g.findColorings();
        answer = to_string(g.getMinColorCost()) + "/" + to_string(g.getMaxColorCost());
    } else {
        cerr << "unknown algo: " << algo << "\n";
        return 1;
    }
    auto end = chrono::steady_clock::now();

    long long ns = chrono::duration_cast<chrono::nanoseconds>(end - start).count();
    cout << "RESULT time_ns=" << ns << " answer=" << answer << endl;
    return 0;
}
