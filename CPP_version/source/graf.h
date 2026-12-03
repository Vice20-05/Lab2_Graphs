#pragma once
#include <vector>
#include <string>

// colors for the graph coloring (index 0 = "no color yet")
#define NCOLORS 5
extern const char* colorName[NCOLORS + 1];
extern int         colorPrice[NCOLORS + 1];
extern const char* colorFill[NCOLORS + 1];

// Graph with a cost on every edge (adjacency matrix). Nodes are numbered 1..n.
//
//   a) b) BFS            : bfsOrder (iterative, queue) / bfsOrderRec (recursive, one level per call)
//   c)    all paths      : allPathsIter                / allPathsRec        (both are BFS)
//   d) e) cheapest / most expensive path:
//                          findExtremesIter            / findExtremesRec    (both are BFS)
//   f)    Graphviz text  : printDot
//   extra: dfsOrder (recursive DFS), graph coloring (findColorings / findColoringsIter)
//
// Every function checks its node numbers and throws std::invalid_argument
// if a node is not between 1 and n.
class Graf {
private:
    int n;
    std::vector<std::vector<int>> a;   // a[x][y] = cost of the edge x -> y, 0 = no edge
    bool directed;

    // result of the last path search
    long long pathCount;               // how many paths were found
    long long pathChecksum;            // fingerprint of the paths (used by the benchmark)
    int minCost, maxCost;              // -1 = nothing found yet
    std::vector<int> cheapest, priciest;

    // graph coloring (extra)
    std::vector<int> color;              // color[x] = color of node x right now (0 = none)
    std::vector<int> minColor, maxColor; // best colorings found so far
    int minColorCost, maxColorCost;      // their costs, -1 = nothing found yet

    void checkNode(int x) const;
    bool inPath(const std::vector<int>& path, int node) const;
    void printPath(const std::vector<int>& path) const;

    void bfsLevel(const std::vector<int>& level, std::vector<int>& viz, std::vector<int>& order);
    void dfsRec(int v, std::vector<int>& viz, std::vector<int>& order);

    void resetPaths();
    void foundPath(const std::vector<int>& path, bool print);   // all paths: count + print
    void checkPath(const std::vector<int>& path);               // extremes: compare with min/max
    void pathsLevel(const std::vector<std::vector<int>>& level, int to, bool print);
    void extremesLevel(const std::vector<std::vector<int>>& level, int to);

    bool canUse(int node, int c) const;
    void tryColor(int node, int cost);
    void checkColoring(int cost);
    void printOneColoring(const std::vector<int>& col) const;
    void printColoringCluster(const std::string& prefix, const std::string& title,
                              const std::vector<int>& col) const;

public:
    Graf(int n, bool directed);

    int size() const { return n; }
    bool isDirected() const { return directed; }
    void addEdge(int x, int y, int cost = 1);
    int pathCost(const std::vector<int>& path) const;   // sum of the edge costs along the path

    // a) + b) BFS (works for undirected and directed graphs)
    std::vector<int> bfsOrder(int start);      // iterative (the teacher's queue)
    std::vector<int> bfsOrderRec(int start);   // recursive, same order
    std::vector<int> dfsOrder(int start);      // extra: recursive DFS
    void bfs(int start);                       // prints bfsOrder
    void bfsRec(int start);                    // prints bfsOrderRec
    void dfs(int start);                       // prints dfsOrder

    // c) all paths from -> to with BFS, returns how many there are
    long long allPathsIter(int from, int to, bool print);
    long long allPathsRec(int from, int to, bool print);
    void allPaths(int from, int to) { allPathsIter(from, to, true); }
    long long getPathChecksum() const { return pathChecksum; }

    // d) + e) cheapest and most expensive path with BFS
    // ties: the path found first wins = fewer edges, then smaller node numbers
    void findExtremesIter(int from, int to);
    void findExtremesRec(int from, int to);
    void printExtremes(int from, int to) const;
    void cheapestAndMostExpensive(int from, int to) { findExtremesIter(from, to); printExtremes(from, to); }
    long long getPathCount() const { return pathCount; }
    int getMinCost() const { return minCost; }
    int getMaxCost() const { return maxCost; }
    const std::vector<int>& getCheapest() const { return cheapest; }
    const std::vector<int>& getPriciest() const { return priciest; }

    // f) Graphviz text, edges labeled with their cost
    void printDot(const std::string& name = "G") const;

    // extra: graph coloring with color prices
    void findColorings();       // recursive backtracking
    void findColoringsIter();   // same search with a loop instead of recursion
    void printColorings() const;
    void printColoringDot() const;
    int getMinColorCost() const { return minColorCost; }
    int getMaxColorCost() const { return maxColorCost; }
    const std::vector<int>& getMinColoring() const { return minColor; }
    const std::vector<int>& getMaxColoring() const { return maxColor; }
};
