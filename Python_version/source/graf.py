"""Graph with prices on the nodes. Nodes are numbered 1..n.

Every algorithm has an iterative and a recursive version:
  traversal              : bfs_order (iterative)    / dfs_order (recursive)
  all paths              : all_paths_iter           / all_paths_rec
  cheapest/priciest path : find_extremes_iter       / find_extremes_rec
  graph coloring         : find_colorings_iter      / find_colorings (recursive)
"""
from collections import deque

# colors for the graph coloring (index 0 = "no color yet")
NCOLORS = 5
COLOR_NAME = ["", "White", "Black", "Red", "Green", "Blue"]
COLOR_PRICE = [0, 10, 20, 30, 40, 50]
COLOR_FILL = ["", "white", "black", "#d62828", "#2a9d4b", "#1f5fbf"]


class Graf:
    def __init__(self, n, directed):
        self.n = n
        self.directed = directed
        self.a = [[0] * (n + 1) for _ in range(n + 1)]  # a[x][y] = 1 if edge x -> y
        self.price = [0] * (n + 1)                       # price[x] = price of node x

        # result of the last cheapest / most expensive path search
        self.path_count = 0
        self.min_cost = self.max_cost = -1               # -1 = nothing found yet
        self.cheapest, self.priciest = [], []

        # graph coloring
        self.color = [0] * (n + 1)          # color[x] = color of node x right now (0 = none)
        self.min_color = [0] * (n + 1)      # best colorings found so far
        self.max_color = [0] * (n + 1)
        self.min_color_cost = self.max_color_cost = -1

    def add_edge(self, x, y):
        self.a[x][y] = 1
        if not self.directed:
            self.a[y][x] = 1  # undirected = both ways

    def set_price(self, node, p):
        self.price[node] = p

    # cost of a path = sum of the prices of its nodes
    def path_cost(self, path):
        return sum(self.price[x] for x in path)

    @staticmethod
    def path_text(path):
        return " -> ".join(str(x) for x in path)

    # ---------------- a) + b) traversal ----------------

    def bfs_order(self, start):
        """The teacher's BFS (iterative, with a queue array)."""
        n, a = self.n, self.a
        viz = [0] * (n + 1)
        coada = [0] * (n + 2)
        order = []
        p = u = 1
        coada[1] = start
        viz[start] = 1
        while p <= u:
            v = coada[p]
            p += 1
            order.append(v)
            for i in range(1, n + 1):
                if a[v][i] and not viz[i]:
                    u += 1
                    coada[u] = i
                    viz[i] = 1
        return order

    def _dfs_rec(self, v, viz, order):
        """Recursive DFS: visit v, then go deep into every unvisited neighbour."""
        viz[v] = 1
        order.append(v)
        for i in range(1, self.n + 1):
            if self.a[v][i] and not viz[i]:
                self._dfs_rec(i, viz, order)

    def dfs_order(self, start):
        viz = [0] * (self.n + 1)
        order = []
        self._dfs_rec(start, viz, order)
        return order

    def bfs(self, start):
        print("".join(f"{v} " for v in self.bfs_order(start)))

    def dfs(self, start):
        print("".join(f"{v} " for v in self.dfs_order(start)))

    # ---------------- c) all paths ----------------

    def _print_path_with_cost(self, path):
        print(f"{self.path_text(path)}  (cost {self.path_cost(path)})")

    def all_paths_iter(self, frm, to, show):
        """Iterative: a queue of unfinished paths. Returns how many paths there are."""
        count = 0
        q = deque([[frm]])
        while q:
            path = q.popleft()
            last = path[-1]
            if last == to:
                count += 1
                if show:
                    self._print_path_with_cost(path)
                continue
            for i in range(1, self.n + 1):
                if self.a[last][i] and i not in path:
                    q.append(path + [i])
        return count

    def _all_paths_step(self, to, path, on_path, show):
        """Recursive backtracking: extend the path by one node, go deeper, then undo."""
        last = path[-1]
        if last == to:
            if show:
                self._print_path_with_cost(path)
            return 1
        count = 0
        for i in range(1, self.n + 1):
            if self.a[last][i] and not on_path[i]:
                path.append(i)
                on_path[i] = 1
                count += self._all_paths_step(to, path, on_path, show)
                path.pop()
                on_path[i] = 0
        return count

    def all_paths_rec(self, frm, to, show):
        on_path = [0] * (self.n + 1)
        on_path[frm] = 1
        return self._all_paths_step(to, [frm], on_path, show)

    def all_paths(self, frm, to):
        self.all_paths_iter(frm, to, True)

    # ---------------- d) + e) cheapest and most expensive path ----------------

    def _check_path(self, path):
        self.path_count += 1
        c = self.path_cost(path)
        if self.min_cost == -1 or c < self.min_cost:
            self.min_cost, self.cheapest = c, list(path)
        if self.max_cost == -1 or c > self.max_cost:
            self.max_cost, self.priciest = c, list(path)

    def _reset_extremes(self):
        self.path_count = 0
        self.min_cost = self.max_cost = -1
        self.cheapest, self.priciest = [], []

    def find_extremes_iter(self, frm, to):
        self._reset_extremes()
        q = deque([[frm]])
        while q:
            path = q.popleft()
            last = path[-1]
            if last == to:
                self._check_path(path)
                continue
            for i in range(1, self.n + 1):
                if self.a[last][i] and i not in path:
                    q.append(path + [i])

    def _extremes_step(self, to, path, on_path):
        last = path[-1]
        if last == to:
            self._check_path(path)
            return
        for i in range(1, self.n + 1):
            if self.a[last][i] and not on_path[i]:
                path.append(i)
                on_path[i] = 1
                self._extremes_step(to, path, on_path)
                path.pop()
                on_path[i] = 0

    def find_extremes_rec(self, frm, to):
        self._reset_extremes()
        on_path = [0] * (self.n + 1)
        on_path[frm] = 1
        self._extremes_step(to, [frm], on_path)

    def print_extremes(self, frm, to):
        if self.min_cost == -1:
            print(f"No path from {frm} to {to}")
            return
        print(f"Cheapest:       {self.path_text(self.cheapest)} = {self.min_cost}")
        print(f"Most expensive: {self.path_text(self.priciest)} = {self.max_cost}")

    def cheapest_and_most_expensive(self, frm, to):
        self.find_extremes_iter(frm, to)
        self.print_extremes(frm, to)

    # ---------------- f) Graphviz ----------------

    def print_dot(self):
        """Graphviz text, every node colored by its price: cheapest = green, priciest = red."""
        n = self.n
        lo = min(self.price[1:n + 1])
        hi = max(self.price[1:n + 1])
        print("digraph G {" if self.directed else "graph G {")
        print("  node [style=filled, fontcolor=black];")
        for i in range(1, n + 1):
            t = 0.0 if hi == lo else (self.price[i] - lo) / (hi - lo)  # 0 = cheapest, 1 = priciest
            hue = 0.33 * (1.0 - t)                                     # 0.33 = green ... 0 = red
            print(f'  {i} [label="{i}\\n${self.price[i]}", fillcolor="{hue:g} 0.6 0.95"];')
        for i in range(1, n + 1):
            for j in range(1, n + 1):
                if not self.a[i][j]:
                    continue
                if not self.directed and j < i:
                    continue  # don't print undirected edges twice
                print(f"  {i} {'->' if self.directed else '--'} {j};")
        print("}")

    # ---------------- g) graph coloring ----------------

    def _can_use(self, node, c):
        """Can node get color c? (no neighbour may already have it)"""
        a, color = self.a, self.color
        for i in range(1, self.n + 1):
            if (a[node][i] or a[i][node]) and color[i] == c:
                return False
        return True

    def _check_coloring(self, cost):
        if self.min_color_cost == -1 or cost < self.min_color_cost:
            self.min_color_cost, self.min_color = cost, list(self.color)
        if self.max_color_cost == -1 or cost > self.max_color_cost:
            self.max_color_cost, self.max_color = cost, list(self.color)

    def _try_color(self, node, cost):
        """Backtracking: color node, node+1, ... n; cost = price of the colors so far."""
        if node > self.n:  # every node has a color -> one complete valid coloring
            self._check_coloring(cost)
            return
        for c in range(1, NCOLORS + 1):
            if not self._can_use(node, c):
                continue                     # a neighbour has it -> skip
            self.color[node] = c             # try it
            self._try_color(node + 1, cost + COLOR_PRICE[c])
            self.color[node] = 0             # undo, try the next color

    def find_colorings(self):
        """Tries every valid coloring (recursive), keeps the cheapest and the most expensive."""
        self.color = [0] * (self.n + 1)
        self.min_color_cost = self.max_color_cost = -1
        self._try_color(1, 0)

    def find_colorings_iter(self):
        """Same search with a loop: color[node] remembers where we are, node -= 1 = return."""
        n, color = self.n, [0] * (self.n + 1)
        self.color = color
        self.min_color_cost = self.max_color_cost = -1
        node, cost = 1, 0
        while node >= 1:
            # take back the old color of this node, look for the next usable one
            c = color[node]
            if c:
                cost -= COLOR_PRICE[c]
            color[node] = 0
            c += 1
            while c <= NCOLORS and not self._can_use(node, c):
                c += 1
            if c > NCOLORS:  # no colors left -> go back to the previous node
                node -= 1
                continue
            color[node] = c
            cost += COLOR_PRICE[c]
            if node == n:
                self._check_coloring(cost)  # complete coloring, stay and try the next color
            else:
                node += 1                   # go to the next node

    def _coloring_text(self, col):
        return ", ".join(f"{i}: {COLOR_NAME[col[i]]}" for i in range(1, self.n + 1))

    def print_colorings(self):
        if self.min_color_cost == -1:
            print("No valid coloring")
            return
        print(f"Cheapest coloring - cost: {self.min_color_cost}")
        print(self._coloring_text(self.min_color))
        print(f"Most expensive coloring - cost: {self.max_color_cost}")
        print(self._coloring_text(self.max_color))

    def _print_coloring_cluster(self, prefix, title, col):
        """One cluster of the coloring dot; prefix makes node names unique (a1, b1, ...)."""
        print(f"  subgraph cluster_{prefix} {{")
        print(f'    label="{title}";')
        for i in range(1, self.n + 1):
            text = "black" if col[i] == 1 else "white"  # black text only on White
            print(f'    {prefix}{i} [label="{i}\\n{COLOR_NAME[col[i]]}", '
                  f'fillcolor="{COLOR_FILL[col[i]]}", fontcolor={text}];')
        for i in range(1, self.n + 1):
            for j in range(i + 1, self.n + 1):  # each edge once
                if self.a[i][j] or self.a[j][i]:
                    print(f"    {prefix}{i} -- {prefix}{j};")
        print("  }")

    def print_coloring_dot(self):
        """Graphviz text with both colorings side by side."""
        print("graph Coloring {")
        print("  node [shape=circle, style=filled, color=gray40];")
        print("  edge [color=gray60, penwidth=1];")
        self._print_coloring_cluster("a", f"Cheapest coloring - cost: {self.min_color_cost}", self.min_color)
        self._print_coloring_cluster("b", f"Most expensive coloring - cost: {self.max_color_cost}", self.max_color)
        print("}")
