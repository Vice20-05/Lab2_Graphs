#include "bench.h"
#include "generator.h"

#include <chrono>
#include <cstdlib>
#include <iostream>
#include <string>

using namespace std;

static int usage(const string& why) {
    cerr << "error: " << why << "\n"
         << "usage: graf <traverse|paths|extremes|coloring> <iter|rec> <n> <density 0-100> <seed> [directed 0|1]\n";
    return 1;
}

// reads a whole number; false if the text is not one
static bool readNumber(const char* text, long long& out) {
    char* end;
    out = strtoll(text, &end, 10);
    return *text != '\0' && *end == '\0';
}

static string join(const vector<int>& v, const string& sep) {
    if (v.empty()) return "-";
    string s;
    for (size_t k = 0; k < v.size(); k++) {
        if (k) s += sep;
        s += to_string(v[k]);
    }
    return s;
}

int runBenchmark(int argc, char* argv[]) {
    if (argc < 6) return usage("not enough arguments");
    string algo = argv[1], mode = argv[2];
    long long n, density, seed, directed = 0;
    if (algo != "traverse" && algo != "paths" && algo != "extremes" && algo != "coloring")
        return usage("unknown algo: " + algo);
    if (mode != "iter" && mode != "rec") return usage("mode must be iter or rec");
    if (!readNumber(argv[3], n) || n < 1 || n > 20000) return usage("n must be a number between 1 and 20000 (the matrix needs n*n memory)");
    if (!readNumber(argv[4], density) || density < 0 || density > 100) return usage("density must be 0..100");
    if (!readNumber(argv[5], seed) || seed < 0) return usage("seed must be a number >= 0");
    if (argc > 6 && (!readNumber(argv[6], directed) || (directed != 0 && directed != 1)))
        return usage("directed must be 0 or 1");
    bool iter = (mode == "iter");

    Graf g = randomGraph((int)n, (int)density, (uint64_t)seed, directed == 1);
    string answer;
    const long long MOD = 1000000007;

    // only the algorithm itself is timed (not building the graph or the answer)
    auto start = chrono::steady_clock::now();
    auto end = start;
    if (algo == "traverse") {
        vector<int> order = iter ? g.bfsOrder(1) : g.bfsOrderRec(1);
        end = chrono::steady_clock::now();
        long long h = 0;
        for (size_t k = 0; k < order.size(); k++)
            h = (h + (long long)(k + 1) * order[k]) % MOD;
        answer = to_string(order.size()) + "/" + to_string(h);
    } else if (algo == "paths") {
        long long count = iter ? g.allPathsIter(1, (int)n, false) : g.allPathsRec(1, (int)n, false);
        end = chrono::steady_clock::now();
        answer = to_string(count) + "/" + to_string(g.getPathChecksum());
    } else if (algo == "extremes") {
        if (iter) g.findExtremesIter(1, (int)n); else g.findExtremesRec(1, (int)n);
        end = chrono::steady_clock::now();
        answer = to_string(g.getPathCount()) + "/" + to_string(g.getMinCost()) + "/" + to_string(g.getMaxCost())
               + "/" + join(g.getCheapest(), "-") + "/" + join(g.getPriciest(), "-");
    } else {   // coloring
        if (iter) g.findColoringsIter(); else g.findColorings();
        end = chrono::steady_clock::now();
        vector<int> lo(g.getMinColoring().begin() + 1, g.getMinColoring().end());
        vector<int> hi(g.getMaxColoring().begin() + 1, g.getMaxColoring().end());
        answer = to_string(g.getMinColorCost()) + "/" + to_string(g.getMaxColorCost())
               + "/" + join(lo, "") + "/" + join(hi, "");
    }

    long long ns = chrono::duration_cast<chrono::nanoseconds>(end - start).count();
    cout << "RESULT time_ns=" << ns << " answer=" << answer << endl;
    return 0;
}
