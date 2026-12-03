import java.math.BigDecimal;
import java.math.MathContext;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Graph with prices on the nodes. Nodes are numbered 1..n.
 *
 * Every algorithm has an iterative and a recursive version:
 *   traversal              : bfsOrder (iterative)   / dfsOrder (recursive)
 *   all paths              : allPathsIter           / allPathsRec
 *   cheapest/priciest path : findExtremesIter       / findExtremesRec
 *   graph coloring         : findColoringsIter      / findColorings (recursive)
 */
public class Graf {
    // colors for the graph coloring (index 0 = "no color yet")
    static final int NCOLORS = 5;
    static final String[] COLOR_NAME = { "", "White", "Black", "Red", "Green", "Blue" };
    static final int[] COLOR_PRICE = { 0, 10, 20, 30, 40, 50 };
    static final String[] COLOR_FILL = { "", "white", "black", "#d62828", "#2a9d4b", "#1f5fbf" };

    private final int n;
    private final int[][] a;       // a[x][y] = 1 if there is an edge x -> y, 0 = no edge
    private final int[] price;     // price[x] = price of node x
    private final boolean directed;

    // result of the last cheapest / most expensive path search
    private long pathCount = 0;
    private int minCost = -1, maxCost = -1;   // -1 = nothing found yet
    private List<Integer> cheapest = new ArrayList<>(), priciest = new ArrayList<>();

    // graph coloring
    private int[] color;                 // color[x] = color of node x right now (0 = none)
    private int[] minColor, maxColor;    // best colorings found so far
    private int minColorCost = -1, maxColorCost = -1;

    public Graf(int n, boolean directed) {
        this.n = n;
        this.directed = directed;
        a = new int[n + 1][n + 1];
        price = new int[n + 1];
        color = new int[n + 1];
        minColor = new int[n + 1];
        maxColor = new int[n + 1];
    }

    public int size() { return n; }

    public void addEdge(int x, int y) {
        a[x][y] = 1;
        if (!directed) a[y][x] = 1;   // undirected = both ways
    }

    public void setPrice(int node, int p) {
        price[node] = p;
    }

    // cost of a path = sum of the prices of its nodes
    public int pathCost(List<Integer> path) {
        int sum = 0;
        for (int x : path) sum += price[x];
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

    // ---------------- a) + b) traversal ----------------

    // the teacher's BFS (iterative, with a queue array)
    public List<Integer> bfsOrder(int start) {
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

    // recursive DFS: visit v, then go deep into every unvisited neighbour
    private void dfsRec(int v, int[] viz, List<Integer> order) {
        viz[v] = 1;
        order.add(v);
        for (int i = 1; i <= n; i++)
            if (a[v][i] != 0 && viz[i] == 0)
                dfsRec(i, viz, order);
    }

    public List<Integer> dfsOrder(int start) {
        List<Integer> order = new ArrayList<>();
        dfsRec(start, new int[n + 1], order);
        return order;
    }

    public void bfs(int start) {
        StringBuilder sb = new StringBuilder();
        for (int v : bfsOrder(start)) sb.append(v).append(' ');
        System.out.println(sb);
    }

    public void dfs(int start) {
        StringBuilder sb = new StringBuilder();
        for (int v : dfsOrder(start)) sb.append(v).append(' ');
        System.out.println(sb);
    }

    // ---------------- c) all paths ----------------

    private void printPathWithCost(List<Integer> path) {
        System.out.println(pathText(path) + "  (cost " + pathCost(path) + ")");
    }

    // iterative: a queue of unfinished paths, returns how many paths there are
    public long allPathsIter(int from, int to, boolean print) {
        long count = 0;
        ArrayDeque<List<Integer>> q = new ArrayDeque<>();
        q.add(new ArrayList<>(List.of(from)));
        while (!q.isEmpty()) {
            List<Integer> path = q.poll();
            int last = path.get(path.size() - 1);

            if (last == to) {
                count++;
                if (print) printPathWithCost(path);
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
        return count;
    }

    // recursive backtracking: extend the path by one node, go deeper, then undo
    private long allPathsStep(int to, List<Integer> path, boolean[] onPath, boolean print) {
        int last = path.get(path.size() - 1);
        if (last == to) {
            if (print) printPathWithCost(path);
            return 1;
        }
        long count = 0;
        for (int i = 1; i <= n; i++) {
            if (a[last][i] != 0 && !onPath[i]) {
                path.add(i); onPath[i] = true;
                count += allPathsStep(to, path, onPath, print);
                path.remove(path.size() - 1); onPath[i] = false;
            }
        }
        return count;
    }

    public long allPathsRec(int from, int to, boolean print) {
        boolean[] onPath = new boolean[n + 1];
        onPath[from] = true;
        return allPathsStep(to, new ArrayList<>(List.of(from)), onPath, print);
    }

    public void allPaths(int from, int to) {
        allPathsIter(from, to, true);
    }

    // ---------------- d) + e) cheapest and most expensive path ----------------

    private void checkPath(List<Integer> path) {
        pathCount++;
        int c = pathCost(path);
        if (minCost == -1 || c < minCost) { minCost = c; cheapest = new ArrayList<>(path); }
        if (maxCost == -1 || c > maxCost) { maxCost = c; priciest = new ArrayList<>(path); }
    }

    private void resetExtremes() {
        pathCount = 0;
        minCost = maxCost = -1;
        cheapest = new ArrayList<>();
        priciest = new ArrayList<>();
    }

    public void findExtremesIter(int from, int to) {
        resetExtremes();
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

    private void extremesStep(int to, List<Integer> path, boolean[] onPath) {
        int last = path.get(path.size() - 1);
        if (last == to) {
            checkPath(path);
            return;
        }
        for (int i = 1; i <= n; i++) {
            if (a[last][i] != 0 && !onPath[i]) {
                path.add(i); onPath[i] = true;
                extremesStep(to, path, onPath);
                path.remove(path.size() - 1); onPath[i] = false;
            }
        }
    }

    public void findExtremesRec(int from, int to) {
        resetExtremes();
        boolean[] onPath = new boolean[n + 1];
        onPath[from] = true;
        extremesStep(to, new ArrayList<>(List.of(from)), onPath);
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

    // ---------------- f) Graphviz ----------------

    // prints a number like C++ cout does (6 significant digits, no trailing zeros)
    private static String num(double x) {
        if (x == 0) return "0";
        return new BigDecimal(x).round(new MathContext(6)).stripTrailingZeros().toPlainString();
    }

    // Graphviz text, every node colored by its price: cheapest = green, priciest = red
    public void printDot() {
        int lo = price[1], hi = price[1];
        for (int i = 2; i <= n; i++) {
            lo = Math.min(lo, price[i]);
            hi = Math.max(hi, price[i]);
        }

        StringBuilder sb = new StringBuilder();
        sb.append(directed ? "digraph G {\n" : "graph G {\n");
        sb.append("  node [style=filled, fontcolor=black];\n");
        for (int i = 1; i <= n; i++) {
            double t = (hi == lo) ? 0.0 : (double) (price[i] - lo) / (hi - lo);  // 0 = cheapest, 1 = priciest
            double hue = 0.33 * (1.0 - t);                                       // 0.33 = green ... 0 = red
            sb.append("  ").append(i).append(" [label=\"").append(i).append("\\n$").append(price[i])
              .append("\", fillcolor=\"").append(num(hue)).append(" 0.6 0.95\"];\n");
        }
        for (int i = 1; i <= n; i++)
            for (int j = 1; j <= n; j++) {
                if (a[i][j] == 0) continue;
                if (!directed && j < i) continue;   // don't print undirected edges twice
                sb.append("  ").append(i).append(directed ? " -> " : " -- ").append(j).append(";\n");
            }
        sb.append("}");
        System.out.println(sb);
    }

    // ---------------- g) graph coloring ----------------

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
}
