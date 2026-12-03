import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Graph with a cost on every edge (adjacency matrix). Nodes are numbered 1..n.
 *
 *   a) b) BFS            : bfsOrder (iterative, queue)  / bfsOrderRec (recursive, one level per call)
 *   c)    all paths      : allPathsIter                 / allPathsRec        (both are BFS)
 *   d) e) cheapest / most expensive path:
 *                          findExtremesIter             / findExtremesRec    (both are BFS)
 *   f)    Graphviz text  : printDot
 *   extra: dfsOrder (recursive DFS), graph coloring (findColorings / findColoringsIter)
 *
 * Every method checks its node numbers and throws IllegalArgumentException
 * if a node is not between 1 and n.
 */
public class Graf {
    // colors for the graph coloring (index 0 = "no color yet")
    static final int NCOLORS = 5;
    static final String[] COLOR_NAME = { "", "White", "Black", "Red", "Green", "Blue" };
    static final int[] COLOR_PRICE = { 0, 10, 20, 30, 40, 50 };
    static final String[] COLOR_FILL = { "", "white", "black", "#d62828", "#2a9d4b", "#1f5fbf" };

    static final long MOD = 1_000_000_007L;   // keeps the path checksum small

    private final int n;
    private final int[][] a;       // a[x][y] = cost of the edge x -> y, 0 = no edge
    private final boolean directed;

    // result of the last path search
    private long pathCount = 0;
    private long pathChecksum = 0;            // fingerprint of the paths (for the benchmark)
    private int minCost = -1, maxCost = -1;   // -1 = nothing found yet
    private List<Integer> cheapest = new ArrayList<>(), priciest = new ArrayList<>();

    // graph coloring (extra)
    private int[] color;                 // color[x] = color of node x right now (0 = none)
    private int[] minColor, maxColor;    // best colorings found so far
    private int minColorCost = -1, maxColorCost = -1;

    public Graf(int n, boolean directed) {
        if (n < 1) throw new IllegalArgumentException("a graph needs at least 1 node (got " + n + ")");
        this.n = n;
        this.directed = directed;
        a = new int[n + 1][n + 1];
        color = new int[n + 1];
        minColor = new int[n + 1];
        maxColor = new int[n + 1];
    }

    public int size() { return n; }
    public boolean isDirected() { return directed; }

    private void checkNode(int x) {
        if (x < 1 || x > n)
            throw new IllegalArgumentException("node " + x + " is not between 1 and " + n);
    }

    public void addEdge(int x, int y) {
        addEdge(x, y, 1);
    }

    public void addEdge(int x, int y, int cost) {
        checkNode(x);
        checkNode(y);
        if (cost < 1) throw new IllegalArgumentException("edge cost must be at least 1 (0 means \"no edge\")");
        a[x][y] = cost;
        if (!directed) a[y][x] = cost;   // undirected = both ways
    }

    // cost of a path = sum of the costs of its edges
    public int pathCost(List<Integer> path) {
        int sum = 0;
        for (int k = 0; k + 1 < path.size(); k++)
            sum += a[path.get(k)][path.get(k + 1)];
        return sum;
    }

    private static String pathText(List<Integer> path) {
        StringBuilder sb = new StringBuilder();
        for (int k = 0; k < path.size(); k++) {
            sb.append(path.get(k));
            if (k < path.size() - 1) sb.append(" -> ");
        }
        return sb.toString();
    }

    // ---------------- a) + b) BFS ----------------

    // the teacher's BFS (iterative, with a queue array)
    public List<Integer> bfsOrder(int start) {
        checkNode(start);
        int[] viz = new int[n + 1];
        int[] coada = new int[n + 2];
        List<Integer> order = new ArrayList<>();
        int p = 1, u = 1;
        coada[1] = start;
        viz[start] = 1;
        while (p <= u) {
            int v = coada[p++];
            order.add(v);
            for (int i = 1; i <= n; i++) {
                if (a[v][i] != 0 && viz[i] == 0) {
                    u++;
                    coada[u] = i;
                    viz[i] = 1;
                }
            }
        }
        return order;
    }

    // recursive BFS: every call handles one whole level, then calls itself with the next level
    private void bfsLevel(List<Integer> level, int[] viz, List<Integer> order) {
        if (level.isEmpty()) return;          // no more nodes -> done
        List<Integer> next = new ArrayList<>();
        for (int v : level) {
            order.add(v);
            for (int i = 1; i <= n; i++) {
                if (a[v][i] != 0 && viz[i] == 0) {
                    viz[i] = 1;
                    next.add(i);
                }
            }
        }
        bfsLevel(next, viz, order);
    }

    public List<Integer> bfsOrderRec(int start) {
        checkNode(start);
        int[] viz = new int[n + 1];
        viz[start] = 1;
        List<Integer> order = new ArrayList<>();
        bfsLevel(List.of(start), viz, order);
        return order;
    }

    // extra: recursive DFS (go deep into the first unvisited neighbour)
    private void dfsRec(int v, int[] viz, List<Integer> order) {
        viz[v] = 1;
        order.add(v);
        for (int i = 1; i <= n; i++)
            if (a[v][i] != 0 && viz[i] == 0)
                dfsRec(i, viz, order);
    }

    public List<Integer> dfsOrder(int start) {
        checkNode(start);
        List<Integer> order = new ArrayList<>();
        dfsRec(start, new int[n + 1], order);
        return order;
    }

    private static void printOrder(List<Integer> order) {
        StringBuilder sb = new StringBuilder();
        for (int v : order) sb.append(v).append(' ');
        System.out.println(sb);
    }

    public void bfs(int start)    { printOrder(bfsOrder(start)); }
    public void bfsRec(int start) { printOrder(bfsOrderRec(start)); }
    public void dfs(int start)    { printOrder(dfsOrder(start)); }

    // ---------------- c) all paths (BFS) ----------------

    private void resetPaths() {
        pathCount = 0;
        pathChecksum = 0;
        minCost = maxCost = -1;
        cheapest = new ArrayList<>();
        priciest = new ArrayList<>();
    }

    // one finished path: count it, add it to the checksum, print it if asked
    private void foundPath(List<Integer> path, boolean print) {
        pathCount++;
        long h = 0;
        for (int k = 0; k < path.size(); k++)
            h = (h + (long) (k + 1) * path.get(k)) % MOD;
        pathChecksum = (pathChecksum + (pathCount % MOD) * h) % MOD;
        if (print) System.out.println(pathText(path) + "  (cost " + pathCost(path) + ")");
    }

    // iterative BFS: a queue of unfinished paths, returns how many paths there are
    public long allPathsIter(int from, int to, boolean print) {
        checkNode(from);
        checkNode(to);
        resetPaths();
        ArrayDeque<List<Integer>> q = new ArrayDeque<>();
        q.add(new ArrayList<>(List.of(from)));
        while (!q.isEmpty()) {
            List<Integer> path = q.poll();
            int last = path.get(path.size() - 1);

            if (last == to) {
                foundPath(path, print);
                continue;
            }

            for (int i = 1; i <= n; i++) {
                if (a[last][i] != 0 && !path.contains(i)) {
                    List<Integer> next = new ArrayList<>(path);
                    next.add(i);
                    q.add(next);
                }
            }
        }
        return pathCount;
    }

    // recursive BFS: every call handles all paths of one length, then calls itself
    // with the paths that are one edge longer (same order as the queue version)
    private void pathsLevel(List<List<Integer>> level, int to, boolean print) {
        if (level.isEmpty()) return;
        List<List<Integer>> next = new ArrayList<>();
        for (List<Integer> path : level) {
            int last = path.get(path.size() - 1);
            if (last == to) {
                foundPath(path, print);
                continue;
            }
            for (int i = 1; i <= n; i++) {
                if (a[last][i] != 0 && !path.contains(i)) {
                    List<Integer> longer = new ArrayList<>(path);
                    longer.add(i);
                    next.add(longer);
                }
            }
        }
        pathsLevel(next, to, print);
    }

    public long allPathsRec(int from, int to, boolean print) {
        checkNode(from);
        checkNode(to);
        resetPaths();
        pathsLevel(List.of(List.of(from)), to, print);
        return pathCount;
    }

    public void allPaths(int from, int to) {
        allPathsIter(from, to, true);
    }

    public long getPathChecksum() { return pathChecksum; }

    // ---------------- d) + e) cheapest and most expensive path (BFS) ----------------

    // strict < and > keep the path found FIRST when costs are equal;
    // BFS finds shorter paths first, so ties go to fewer edges, then smaller node numbers
    private void checkPath(List<Integer> path) {
        pathCount++;
        int c = pathCost(path);
        if (minCost == -1 || c < minCost) { minCost = c; cheapest = new ArrayList<>(path); }
        if (maxCost == -1 || c > maxCost) { maxCost = c; priciest = new ArrayList<>(path); }
    }

    public void findExtremesIter(int from, int to) {
        checkNode(from);
        checkNode(to);
        resetPaths();
        ArrayDeque<List<Integer>> q = new ArrayDeque<>();
        q.add(new ArrayList<>(List.of(from)));
        while (!q.isEmpty()) {
            List<Integer> path = q.poll();
            int last = path.get(path.size() - 1);

            if (last == to) {
                checkPath(path);
                continue;
            }

            for (int i = 1; i <= n; i++) {
                if (a[last][i] != 0 && !path.contains(i)) {
                    List<Integer> next = new ArrayList<>(path);
                    next.add(i);
                    q.add(next);
                }
            }
        }
    }

    private void extremesLevel(List<List<Integer>> level, int to) {
        if (level.isEmpty()) return;
        List<List<Integer>> next = new ArrayList<>();
        for (List<Integer> path : level) {
            int last = path.get(path.size() - 1);
            if (last == to) {
                checkPath(path);
                continue;
            }
            for (int i = 1; i <= n; i++) {
                if (a[last][i] != 0 && !path.contains(i)) {
                    List<Integer> longer = new ArrayList<>(path);
                    longer.add(i);
                    next.add(longer);
                }
            }
        }
        extremesLevel(next, to);
    }

    public void findExtremesRec(int from, int to) {
        checkNode(from);
        checkNode(to);
        resetPaths();
        extremesLevel(List.of(List.of(from)), to);
    }

    public void printExtremes(int from, int to) {
        if (minCost == -1) {
            System.out.println("No path from " + from + " to " + to);
            return;
        }
        System.out.println("Cheapest:       " + pathText(cheapest) + " = " + minCost);
        System.out.println("Most expensive: " + pathText(priciest) + " = " + maxCost);
    }

    public void cheapestAndMostExpensive(int from, int to) {
        findExtremesIter(from, to);
        printExtremes(from, to);
    }

    public long getPathCount() { return pathCount; }
    public int getMinCost() { return minCost; }
    public int getMaxCost() { return maxCost; }
    public List<Integer> getCheapest() { return cheapest; }
    public List<Integer> getPriciest() { return priciest; }

    // ---------------- f) Graphviz ----------------

    // Graphviz text, every edge labeled with its cost
    public void printDot(String name) {
        StringBuilder sb = new StringBuilder();
        sb.append(directed ? "digraph " : "graph ").append(name).append(" {\n");
        sb.append("  node [shape=circle, style=filled, fillcolor=\"#dce9f9\", color=gray40];\n");
        sb.append("  edge [color=gray40, fontcolor=\"#b03030\"];\n");
        for (int i = 1; i <= n; i++)        // every node, also the ones without edges
            sb.append("  ").append(i).append(";\n");
        for (int i = 1; i <= n; i++)
            for (int j = 1; j <= n; j++) {
                if (a[i][j] == 0) continue;
                if (!directed && j < i) continue;   // don't print undirected edges twice
                sb.append("  ").append(i).append(directed ? " -> " : " -- ").append(j)
                  .append(" [label=\"").append(a[i][j]).append("\"];\n");
            }
        sb.append("}");
        System.out.println(sb);
    }

    public void printDot() {
        printDot("G");
    }

    // ---------------- extra: graph coloring ----------------

    // can node get color c? (no neighbour may already have it)
    private boolean canUse(int node, int c) {
        for (int i = 1; i <= n; i++)
            if ((a[node][i] != 0 || a[i][node] != 0) && color[i] == c) return false;
        return true;
    }

    private void checkColoring(int cost) {
        if (minColorCost == -1 || cost < minColorCost) {
            minColorCost = cost;
            minColor = color.clone();
        }
        if (maxColorCost == -1 || cost > maxColorCost) {
            maxColorCost = cost;
            maxColor = color.clone();
        }
    }

    // backtracking: color node, node+1, ... n; cost = price of the colors so far
    private void tryColor(int node, int cost) {
        if (node > n) {   // every node has a color -> one complete valid coloring
            checkColoring(cost);
            return;
        }
        for (int c = 1; c <= NCOLORS; c++) {
            if (!canUse(node, c)) continue;   // a neighbour has it -> skip
            color[node] = c;                   // try it
            tryColor(node + 1, cost + COLOR_PRICE[c]);
            color[node] = 0;                   // undo, try the next color
        }
    }

    // tries every valid coloring (recursive), keeps the cheapest and the most expensive
    public void findColorings() {
        Arrays.fill(color, 0);
        minColorCost = maxColorCost = -1;
        tryColor(1, 0);
    }

    // same search with a loop: color[node] remembers where we are, node-- = return
    public void findColoringsIter() {
        Arrays.fill(color, 0);
        minColorCost = maxColorCost = -1;
        int node = 1, cost = 0;
        while (node >= 1) {
            // take back the old color of this node, look for the next usable one
            int c = color[node];
            if (c != 0) cost -= COLOR_PRICE[c];
            color[node] = 0;
            c++;
            while (c <= NCOLORS && !canUse(node, c)) c++;

            if (c > NCOLORS) {   // no colors left -> go back to the previous node
                node--;
                continue;
            }
            color[node] = c;
            cost += COLOR_PRICE[c];
            if (node == n) checkColoring(cost);   // complete coloring, stay and try the next color
            else node++;                          // go to the next node
        }
    }

    private String coloringText(int[] col) {
        StringBuilder sb = new StringBuilder();
        for (int i = 1; i <= n; i++) {
            sb.append(i).append(": ").append(COLOR_NAME[col[i]]);
            if (i < n) sb.append(", ");
        }
        return sb.toString();
    }

    public void printColorings() {
        if (minColorCost == -1) {
            System.out.println("No valid coloring");
            return;
        }
        System.out.println("Cheapest coloring - cost: " + minColorCost);
        System.out.println(coloringText(minColor));
        System.out.println("Most expensive coloring - cost: " + maxColorCost);
        System.out.println(coloringText(maxColor));
    }

    // one cluster of the coloring dot; prefix makes node names unique (a1, b1, ...)
    private void appendColoringCluster(StringBuilder sb, String prefix, String title, int[] col) {
        sb.append("  subgraph cluster_").append(prefix).append(" {\n");
        sb.append("    label=\"").append(title).append("\";\n");
        for (int i = 1; i <= n; i++) {
            String text = (col[i] == 1) ? "black" : "white";   // black text only on White
            sb.append("    ").append(prefix).append(i).append(" [label=\"").append(i).append("\\n")
              .append(COLOR_NAME[col[i]]).append("\", fillcolor=\"").append(COLOR_FILL[col[i]])
              .append("\", fontcolor=").append(text).append("];\n");
        }
        for (int i = 1; i <= n; i++)
            for (int j = i + 1; j <= n; j++)   // each edge once
                if (a[i][j] != 0 || a[j][i] != 0)
                    sb.append("    ").append(prefix).append(i).append(" -- ").append(prefix).append(j).append(";\n");
        sb.append("  }\n");
    }

    // Graphviz text with both colorings side by side
    public void printColoringDot() {
        StringBuilder sb = new StringBuilder();
        sb.append("graph Coloring {\n");
        sb.append("  node [shape=circle, style=filled, color=gray40];\n");
        sb.append("  edge [color=gray60, penwidth=1];\n");
        appendColoringCluster(sb, "a", "Cheapest coloring - cost: " + minColorCost, minColor);
        appendColoringCluster(sb, "b", "Most expensive coloring - cost: " + maxColorCost, maxColor);
        sb.append("}");
        System.out.println(sb);
    }

    public int getMinColorCost() { return minColorCost; }
    public int getMaxColorCost() { return maxColorCost; }
    public int[] getMinColoring() { return minColor; }
    public int[] getMaxColoring() { return maxColor; }
}
