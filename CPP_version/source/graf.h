#pragma once
#include <vector>
#include <string>

// colors for the graph coloring (index 0 = "no color yet")
#define NCOLORS 5
extern const char* colorName[NCOLORS + 1];
extern int         colorPrice[NCOLORS + 1];
extern const char* colorFill[NCOLORS + 1];

// Graph with prices on the nodes. Nodes are numbered 1..n.
// Every algorithm has an iterative and a recursive version:
//   traversal       : bfsOrder (iterative)          / dfsOrder (recursive)
//   all paths       : allPathsIter                   / allPathsRec
//   cheapest/priciest path : findExtremesIter        / findExtremesRec
//   graph coloring  : findColoringsIter              / findColorings (recursive)
class Graf {
private:
    int n;
    std::vector<std::vector<int>> a;   // a[x][y] = 1 if there is an edge x -> y, 0 = no edge
    std::vector<int> price;            // price[x] = price of node x
    bool directed;

    // result of the last cheapest / most expensive path search
    long long pathCount;
    int minCost, maxCost;              // -1 = nothing found yet
    std::vector<int> cheapest, priciest;

    // graph coloring
    std::vector<int> color;              // color[x] = color of node x right now (0 = none)
    std::vector<int> minColor, maxColor; // best colorings found so far
    int minColorCost, maxColorCost;      // their costs, -1 = nothing found yet

    bool inPath(const std::vector<int>& path, int node) const;
    void printPath(const std::vector<int>& path) const;

    void dfsRec(int v, std::vector<int>& viz, std::vector<int>& order);
    void allPathsStep(int to, std::vector<int>& path, std::vector<int>& onPath,
                      bool print, long long& count);
    void extremesStep(int to, std::vector<int>& path, std::vector<int>& onPath);
    void checkPath(const std::vector<int>& path);   // compare a finished path with min/max

    bool canUse(int node, int c) const;
    void tryColor(int node, int cost);
    void checkColoring(int cost);                    // compare a finished coloring with min/max
    void printOneColoring(const std::vector<int>& col) const;
    void printColoringCluster(const std::string& prefix, const std::string& title,
                              const std::vector<int>& col) const;

public:
    Graf(int n, bool directed);

    int size() const { return n; }
    void addEdge(int x, int y);
    void setPrice(int node, int p);
    int pathCost(const std::vector<int>& path) const;

    // a) + b) traversal
    std::vector<int> bfsOrder(int start);   // iterative (teacher's BFS)
    std::vector<int> dfsOrder(int start);   // recursive
    void bfs(int start);                    // prints bfsOrder
    void dfs(int start);                    // prints dfsOrder

    // c) all paths from -> to, returns how many there are
    long long allPathsIter(int from, int to, bool print);
    long long allPathsRec(int from, int to, bool print);
    void allPaths(int from, int to) { allPathsIter(from, to, true); }

    // d) + e) cheapest and most expensive path
    void findExtremesIter(int from, int to);
    void findExtremesRec(int from, int to);
    void printExtremes(int from, int to) const;
    void cheapestAndMostExpensive(int from, int to) { findExtremesIter(from, to); printExtremes(from, to); }
    long long getPathCount() const { return pathCount; }
    int getMinCost() const { return minCost; }
    int getMaxCost() const { return maxCost; }

    // f) Graphviz text, nodes colored by price
    void printDot() const;

    // g) graph coloring with color prices
    void findColorings();       // recursive backtracking
    void findColoringsIter();   // same search with a loop instead of recursion
    void printColorings() const;
    void printColoringDot() const;
    int getMinColorCost() const { return minColorCost; }
    int getMaxColorCost() const { return maxColorCost; }
};
