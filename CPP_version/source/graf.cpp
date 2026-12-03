#include "graf.h"

#include <iostream>
#include <queue>
#include <stdexcept>

using namespace std;

const char* colorName[NCOLORS + 1]  = { "", "White", "Black", "Red", "Green", "Blue" };
int         colorPrice[NCOLORS + 1] = { 0, 10, 20, 30, 40, 50 };
const char* colorFill[NCOLORS + 1]  = { "", "white", "black", "#d62828", "#2a9d4b", "#1f5fbf" };

const long long MOD = 1000000007;   // keeps the path checksum small


Graf::Graf(int n, bool directed)
    : n(n), directed(directed),
      pathCount(0), pathChecksum(0), minCost(-1), maxCost(-1),
      minColorCost(-1), maxColorCost(-1) {
    if (n < 1) throw invalid_argument("a graph needs at least 1 node (got " + to_string(n) + ")");
    a.assign(n + 1, vector<int>(n + 1, 0));
    color.assign(n + 1, 0);
    minColor.assign(n + 1, 0);
    maxColor.assign(n + 1, 0);
}

void Graf::checkNode(int x) const {
    if (x < 1 || x > n)
        throw invalid_argument("node " + to_string(x) + " is not between 1 and " + to_string(n));
}

void Graf::addEdge(int x, int y, int cost) {
    checkNode(x);
    checkNode(y);
    if (cost < 1) throw invalid_argument("edge cost must be at least 1 (0 means \"no edge\")");
    a[x][y] = cost;
    if (!directed) a[y][x] = cost;   // undirected = both ways
}

bool Graf::inPath(const vector<int>& path, int node) const {
    for (int x : path)
        if (x == node) return true;
    return false;
}

void Graf::printPath(const vector<int>& path) const {
    for (int k = 0; k < (int)path.size(); k++) {
        cout << path[k];
        if (k < (int)path.size() - 1) cout << " -> ";
    }
}

// cost of a path = sum of the costs of its edges
int Graf::pathCost(const vector<int>& path) const {
    int sum = 0;
    for (int k = 0; k + 1 < (int)path.size(); k++)
        sum += a[path[k]][path[k + 1]];
    return sum;
}

// ---------------- a) + b) BFS ----------------

// the teacher's BFS (iterative, with a queue array)
vector<int> Graf::bfsOrder(int start) {
    checkNode(start);
    vector<int> viz(n + 1, 0), coada(n + 2), order;
    int p = 1, u = 1;
    coada[1] = start;
    viz[start] = 1;
    while (p <= u) {
        int v = coada[p++];
        order.push_back(v);
        for (int i = 1; i <= n; i++) {
            if (a[v][i] && !viz[i]) {
                u++;
                coada[u] = i;
                viz[i] = 1;
            }
        }
    }
    return order;
}

// recursive BFS: every call handles one whole level, then calls itself with the next level
void Graf::bfsLevel(const vector<int>& level, vector<int>& viz, vector<int>& order) {
    if (level.empty()) return;          // no more nodes -> done
    vector<int> next;
    for (int v : level) {
        order.push_back(v);
        for (int i = 1; i <= n; i++) {
            if (a[v][i] && !viz[i]) {
                viz[i] = 1;
                next.push_back(i);
            }
        }
    }
    bfsLevel(next, viz, order);
}

vector<int> Graf::bfsOrderRec(int start) {
    checkNode(start);
    vector<int> viz(n + 1, 0), order;
    viz[start] = 1;
    bfsLevel({ start }, viz, order);
    return order;
}

// extra: recursive DFS (go deep into the first unvisited neighbour)
void Graf::dfsRec(int v, vector<int>& viz, vector<int>& order) {
    viz[v] = 1;
    order.push_back(v);
    for (int i = 1; i <= n; i++)
        if (a[v][i] && !viz[i])
            dfsRec(i, viz, order);
}

vector<int> Graf::dfsOrder(int start) {
    checkNode(start);
    vector<int> viz(n + 1, 0), order;
    dfsRec(start, viz, order);
    return order;
}

static void printOrder(const vector<int>& order) {
    for (int v : order) cout << v << " ";
    cout << endl;
}

void Graf::bfs(int start)    { printOrder(bfsOrder(start)); }
void Graf::bfsRec(int start) { printOrder(bfsOrderRec(start)); }
void Graf::dfs(int start)    { printOrder(dfsOrder(start)); }

// ---------------- c) all paths (BFS) ----------------

void Graf::resetPaths() {
    pathCount = 0;
    pathChecksum = 0;
    minCost = maxCost = -1;
    cheapest.clear();
    priciest.clear();
}

// one finished path: count it, add it to the checksum, print it if asked
void Graf::foundPath(const vector<int>& path, bool print) {
    pathCount++;
    long long h = 0;
    for (int k = 0; k < (int)path.size(); k++)
        h = (h + (long long)(k + 1) * path[k]) % MOD;
    pathChecksum = (pathChecksum + (pathCount % MOD) * h) % MOD;
    if (print) {
        printPath(path);
        cout << "  (cost " << pathCost(path) << ")" << endl;
    }
}

// iterative BFS: a queue of unfinished paths
long long Graf::allPathsIter(int from, int to, bool print) {
    checkNode(from);
    checkNode(to);
    resetPaths();
    queue<vector<int>> q;
    q.push({ from });
    while (!q.empty()) {
        vector<int> path = q.front();
        q.pop();
        int last = path.back();

        if (last == to) {
            foundPath(path, print);
            continue;
        }

        for (int i = 1; i <= n; i++) {
            if (a[last][i] && !inPath(path, i)) {
                vector<int> next = path;
                next.push_back(i);
                q.push(next);
            }
        }
    }
    return pathCount;
}

// recursive BFS: every call handles all paths of one length, then calls itself
// with the paths that are one edge longer (same order as the queue version)
void Graf::pathsLevel(const vector<vector<int>>& level, int to, bool print) {
    if (level.empty()) return;
    vector<vector<int>> next;
    for (const vector<int>& path : level) {
        int last = path.back();
        if (last == to) {
            foundPath(path, print);
            continue;
        }
        for (int i = 1; i <= n; i++) {
            if (a[last][i] && !inPath(path, i)) {
                next.push_back(path);
                next.back().push_back(i);
            }
        }
    }
    pathsLevel(next, to, print);
}

long long Graf::allPathsRec(int from, int to, bool print) {
    checkNode(from);
    checkNode(to);
    resetPaths();
    pathsLevel({ { from } }, to, print);
    return pathCount;
}

// ---------------- d) + e) cheapest and most expensive path (BFS) ----------------

// strict < and > keep the path found FIRST when costs are equal;
// BFS finds shorter paths first, so ties go to fewer edges, then smaller node numbers
void Graf::checkPath(const vector<int>& path) {
    pathCount++;
    int c = pathCost(path);
    if (minCost == -1 || c < minCost) { minCost = c; cheapest = path; }
    if (maxCost == -1 || c > maxCost) { maxCost = c; priciest = path; }
}

void Graf::findExtremesIter(int from, int to) {
    checkNode(from);
    checkNode(to);
    resetPaths();

    queue<vector<int>> q;
    q.push({ from });
    while (!q.empty()) {
        vector<int> path = q.front();
        q.pop();
        int last = path.back();

        if (last == to) {
            checkPath(path);
            continue;
        }

        for (int i = 1; i <= n; i++) {
            if (a[last][i] && !inPath(path, i)) {
                vector<int> next = path;
                next.push_back(i);
                q.push(next);
            }
        }
    }
}

void Graf::extremesLevel(const vector<vector<int>>& level, int to) {
    if (level.empty()) return;
    vector<vector<int>> next;
    for (const vector<int>& path : level) {
        int last = path.back();
        if (last == to) {
            checkPath(path);
            continue;
        }
        for (int i = 1; i <= n; i++) {
            if (a[last][i] && !inPath(path, i)) {
                next.push_back(path);
                next.back().push_back(i);
            }
        }
    }
    extremesLevel(next, to);
}

void Graf::findExtremesRec(int from, int to) {
    checkNode(from);
    checkNode(to);
    resetPaths();
    extremesLevel({ { from } }, to);
}

void Graf::printExtremes(int from, int to) const {
    if (minCost == -1) {
        cout << "No path from " << from << " to " << to << endl;
        return;
    }
    cout << "Cheapest:       ";
    printPath(cheapest);
    cout << " = " << minCost << endl;
    cout << "Most expensive: ";
    printPath(priciest);
    cout << " = " << maxCost << endl;
}

// ---------------- f) Graphviz ----------------

// render with:  sed -n '/graph G {/,/^}/p' out.txt | dot -Tpng -o graf.png
void Graf::printDot(const string& name) const {
    cout << (directed ? "digraph " : "graph ") << name << " {\n";
    cout << "  node [shape=circle, style=filled, fillcolor=\"#dce9f9\", color=gray40];\n";
    cout << "  edge [color=gray40, fontcolor=\"#b03030\"];\n";
    for (int i = 1; i <= n; i++)          // every node, also the ones without edges
        cout << "  " << i << ";\n";
    for (int i = 1; i <= n; i++)
        for (int j = 1; j <= n; j++) {
            if (!a[i][j]) continue;
            if (!directed && j < i) continue;   // don't print undirected edges twice
            cout << "  " << i << (directed ? " -> " : " -- ") << j
                 << " [label=\"" << a[i][j] << "\"];\n";
        }
    cout << "}\n";
}

// ---------------- extra: graph coloring ----------------

// can node get color c? (no neighbour may already have it)
bool Graf::canUse(int node, int c) const {
    for (int i = 1; i <= n; i++)
        if ((a[node][i] || a[i][node]) && color[i] == c) return false;
    return true;
}

void Graf::checkColoring(int cost) {
    if (minColorCost == -1 || cost < minColorCost) {
        minColorCost = cost;
        minColor = color;
    }
    if (maxColorCost == -1 || cost > maxColorCost) {
        maxColorCost = cost;
        maxColor = color;
    }
}

// backtracking: color node, node+1, ... n; cost = price of the colors so far
void Graf::tryColor(int node, int cost) {
    if (node > n) {   // every node has a color -> one complete valid coloring
        checkColoring(cost);
        return;
    }
    for (int c = 1; c <= NCOLORS; c++) {
        if (!canUse(node, c)) continue;     // a neighbour has it -> skip
        color[node] = c;                     // try it
        tryColor(node + 1, cost + colorPrice[c]);
        color[node] = 0;                     // undo, try the next color
    }
}

// tries every valid coloring, keeps the cheapest and the most expensive
void Graf::findColorings() {
    color.assign(n + 1, 0);
    minColorCost = maxColorCost = -1;
    tryColor(1, 0);
}

// same search as tryColor, but with a loop: color[node] remembers which
// color we are at, "node--" is the same as returning from the recursion
void Graf::findColoringsIter() {
    color.assign(n + 1, 0);
    minColorCost = maxColorCost = -1;
    int node = 1, cost = 0;
    while (node >= 1) {
        // take back the old color of this node, look for the next usable one
        int c = color[node];
        if (c) cost -= colorPrice[c];
        color[node] = 0;
        c++;
        while (c <= NCOLORS && !canUse(node, c)) c++;

        if (c > NCOLORS) {   // no colors left -> go back to the previous node
            node--;
            continue;
        }
        color[node] = c;
        cost += colorPrice[c];
        if (node == n) checkColoring(cost);   // complete coloring, stay and try the next color
        else node++;                          // go to the next node
    }
}

void Graf::printOneColoring(const vector<int>& col) const {
    for (int i = 1; i <= n; i++) {
        cout << i << ": " << colorName[col[i]];
        if (i < n) cout << ", ";
    }
    cout << endl;
}

void Graf::printColorings() const {
    if (minColorCost == -1) {
        cout << "No valid coloring" << endl;
        return;
    }
    cout << "Cheapest coloring - cost: " << minColorCost << endl;
    printOneColoring(minColor);
    cout << "Most expensive coloring - cost: " << maxColorCost << endl;
    printOneColoring(maxColor);
}

// one cluster of the coloring dot; prefix makes node names unique (a1, b1, ...)
void Graf::printColoringCluster(const string& prefix, const string& title,
                                const vector<int>& col) const {
    cout << "  subgraph cluster_" << prefix << " {\n";
    cout << "    label=\"" << title << "\";\n";
    for (int i = 1; i <= n; i++) {
        const char* text = (col[i] == 1) ? "black" : "white";   // black text only on White
        cout << "    " << prefix << i << " [label=\"" << i << "\\n" << colorName[col[i]]
             << "\", fillcolor=\"" << colorFill[col[i]] << "\", fontcolor=" << text << "];\n";
    }
    for (int i = 1; i <= n; i++)
        for (int j = i + 1; j <= n; j++)   // each edge once
            if (a[i][j] || a[j][i])
                cout << "    " << prefix << i << " -- " << prefix << j << ";\n";
    cout << "  }\n";
}

// Graphviz text with both colorings side by side
// render with:  sed -n '/graph Coloring {/,/^}/p' out.txt | dot -Tpng -o coloring.png
void Graf::printColoringDot() const {
    cout << "graph Coloring {\n";
    cout << "  node [shape=circle, style=filled, color=gray40];\n";
    cout << "  edge [color=gray60, penwidth=1];\n";
    printColoringCluster("a", "Cheapest coloring - cost: " + to_string(minColorCost), minColor);
    printColoringCluster("b", "Most expensive coloring - cost: " + to_string(maxColorCost), maxColor);
    cout << "}\n";
}
