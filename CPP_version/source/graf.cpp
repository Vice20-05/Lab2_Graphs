#include "graf.h"

#include <iostream>
#include <queue>

using namespace std;

const char* colorName[NCOLORS + 1]  = { "", "White", "Black", "Red", "Green", "Blue" };
int         colorPrice[NCOLORS + 1] = { 0, 10, 20, 30, 40, 50 };
const char* colorFill[NCOLORS + 1]  = { "", "white", "black", "#d62828", "#2a9d4b", "#1f5fbf" };


Graf::Graf(int n, bool directed)
    : n(n),
      a(n + 1, vector<int>(n + 1, 0)),
      price(n + 1, 0),
      directed(directed),
      pathCount(0), minCost(-1), maxCost(-1),
      color(n + 1, 0), minColor(n + 1, 0), maxColor(n + 1, 0),
      minColorCost(-1), maxColorCost(-1) {}

void Graf::addEdge(int x, int y) {
    a[x][y] = 1;
    if (!directed) a[y][x] = 1;   // undirected = both ways
}

void Graf::setPrice(int node, int p) {
    price[node] = p;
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

// cost of a path = sum of the prices of its nodes
int Graf::pathCost(const vector<int>& path) const {
    int sum = 0;
    for (int x : path)
        sum += price[x];
    return sum;
}

// ---------------- a) + b) traversal ----------------

// the teacher's BFS (iterative, with a queue array)
vector<int> Graf::bfsOrder(int start) {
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

// recursive DFS: visit v, then go deep into every unvisited neighbour
void Graf::dfsRec(int v, vector<int>& viz, vector<int>& order) {
    viz[v] = 1;
    order.push_back(v);
    for (int i = 1; i <= n; i++)
        if (a[v][i] && !viz[i])
            dfsRec(i, viz, order);
}

vector<int> Graf::dfsOrder(int start) {
    vector<int> viz(n + 1, 0), order;
    dfsRec(start, viz, order);
    return order;
}

void Graf::bfs(int start) {
    for (int v : bfsOrder(start)) cout << v << " ";
    cout << endl;
}

void Graf::dfs(int start) {
    for (int v : dfsOrder(start)) cout << v << " ";
    cout << endl;
}

// ---------------- c) all paths ----------------

// iterative: a queue of unfinished paths
long long Graf::allPathsIter(int from, int to, bool print) {
    long long count = 0;
    queue<vector<int>> q;
    q.push({ from });
    while (!q.empty()) {
        vector<int> path = q.front();
        q.pop();
        int last = path.back();

        if (last == to) {
            count++;
            if (print) {
                printPath(path);
                cout << "  (cost " << pathCost(path) << ")" << endl;
            }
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
    return count;
}

// recursive backtracking: extend the path by one node, go deeper, then undo
void Graf::allPathsStep(int to, vector<int>& path, vector<int>& onPath,
                        bool print, long long& count) {
    int last = path.back();
    if (last == to) {
        count++;
        if (print) {
            printPath(path);
            cout << "  (cost " << pathCost(path) << ")" << endl;
        }
        return;
    }
    for (int i = 1; i <= n; i++) {
        if (a[last][i] && !onPath[i]) {
            path.push_back(i); onPath[i] = 1;
            allPathsStep(to, path, onPath, print, count);
            path.pop_back();   onPath[i] = 0;
        }
    }
}

long long Graf::allPathsRec(int from, int to, bool print) {
    long long count = 0;
    vector<int> path = { from }, onPath(n + 1, 0);
    onPath[from] = 1;
    allPathsStep(to, path, onPath, print, count);
    return count;
}

// ---------------- d) + e) cheapest and most expensive path ----------------

void Graf::checkPath(const vector<int>& path) {
    pathCount++;
    int c = pathCost(path);
    if (minCost == -1 || c < minCost) { minCost = c; cheapest = path; }
    if (maxCost == -1 || c > maxCost) { maxCost = c; priciest = path; }
}

void Graf::findExtremesIter(int from, int to) {
    pathCount = 0;
    minCost = maxCost = -1;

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

void Graf::extremesStep(int to, vector<int>& path, vector<int>& onPath) {
    int last = path.back();
    if (last == to) {
        checkPath(path);
        return;
    }
    for (int i = 1; i <= n; i++) {
        if (a[last][i] && !onPath[i]) {
            path.push_back(i); onPath[i] = 1;
            extremesStep(to, path, onPath);
            path.pop_back();   onPath[i] = 0;
        }
    }
}

void Graf::findExtremesRec(int from, int to) {
    pathCount = 0;
    minCost = maxCost = -1;
    vector<int> path = { from }, onPath(n + 1, 0);
    onPath[from] = 1;
    extremesStep(to, path, onPath);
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

// prints Graphviz text -> render with:  dot -Tpng graf.dot -o graf.png
// every node is colored by its price: cheapest = green, priciest = red
void Graf::printDot() const {
    int lo = price[1], hi = price[1];
    for (int i = 2; i <= n; i++) {
        if (price[i] < lo) lo = price[i];
        if (price[i] > hi) hi = price[i];
    }

    cout << (directed ? "digraph G {\n" : "graph G {\n");
    cout << "  node [style=filled, fontcolor=black];\n";
    for (int i = 1; i <= n; i++) {
        // 0.0 = cheapest, 1.0 = most expensive
        double t = (hi == lo) ? 0.0 : (double)(price[i] - lo) / (hi - lo);
        // Graphviz HSV color: hue 0.33 = green ... 0.0 = red
        double hue = 0.33 * (1.0 - t);
        cout << "  " << i << " [label=\"" << i << "\\n$" << price[i]
             << "\", fillcolor=\"" << hue << " 0.6 0.95\"];\n";
    }
    for (int i = 1; i <= n; i++)
        for (int j = 1; j <= n; j++) {
            if (!a[i][j]) continue;
            if (!directed && j < i) continue;   // don't print undirected edges twice
            cout << "  " << i << (directed ? " -> " : " -- ") << j << ";\n";
        }
    cout << "}\n";
}

// ---------------- g) graph coloring ----------------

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
