"""Graph with a cost on every edge (adjacency matrix). Nodes are numbered 1..n.

  a) b) BFS            : bfs_order (iterative, queue)  / bfs_order_rec (recursive, one level per call)
  c)    all paths      : all_paths_iter                / all_paths_rec        (both are BFS)
  d) e) cheapest / most expensive path:
                         find_extremes_iter            / find_extremes_rec    (both are BFS)
  f)    Graphviz text  : print_dot
  extra: dfs_order (recursive DFS), graph coloring (find_colorings / find_colorings_iter)

Every function checks its node numbers and raises ValueError
if a node is not between 1 and n.
"""
from collections import deque

# colors for the graph coloring (index 0 = "no color yet")
NCOLORS = 5
COLOR_NAME = ["", "White", "Black", "Red", "Green", "Blue"]
COLOR_PRICE = [0, 10, 20, 30, 40, 50]
COLOR_FILL = ["", "white", "black", "#d62828", "#2a9d4b", "#1f5fbf"]

MOD = 1_000_000_007  # keeps the path checksum small


class Graf:
    def __init__(self, n, directed):
        if not isinstance(n, int) or n < 1:
            raise ValueError(f"a graph needs at least 1 node (got {n})")
        self.n = n
        self.directed = directed
        self.a = [[0] * (n + 1) for _ in range(n + 1)]  # a[x][y] = cost of edge x -> y, 0 = no edge

        # result of the last path search
        self.path_count = 0
        self.path_checksum = 0                           # fingerprint of the paths (for the benchmark)
        self.min_cost = self.max_cost = -1               # -1 = nothing found yet
        self.cheapest, self.priciest = [], []

        # graph coloring (extra)
        self.color = [0] * (n + 1)          # color[x] = color of node x right now (0 = none)
        self.min_color = [0] * (n + 1)      # best colorings found so far
        self.max_color = [0] * (n + 1)
        self.min_color_cost = self.max_color_cost = -1

    def _check_node(self, x):
        # isinstance check: in Python a[-1] would silently mean "the last node"
        if not isinstance(x, int) or not 1 <= x <= self.n:
            raise ValueError(f"node {x} is not between 1 and {self.n}")

    def add_edge(self, x, y, cost=1):
        self._check_node(x)
        self._check_node(y)
        if cost < 1:
            raise ValueError('edge cost must be at least 1 (0 means "no edge")')
        self.a[x][y] = cost
        if not self.directed:
            self.a[y][x] = cost  # undirected = both ways

    def path_cost(self, path):
        """Cost of a path = sum of the costs of its edges."""
        return sum(self.a[path[k]][path[k + 1]] for k in range(len(path) - 1))

    @staticmethod
    def path_text(path):
        return " -> ".join(str(x) for x in path)

    # ---------------- a) + b) BFS ----------------

    def bfs_order(self, start):
        """The teacher's BFS (iterative, with a queue array)."""
        self._check_node(start)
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

    def _bfs_level(self, level, viz, order):
        """Recursive BFS: every call handles one whole level, then calls itself with the next level."""
        if not level:  # no more nodes -> done
            return
        nxt = []
        for v in level:
            order.append(v)
            for i in range(1, self.n + 1):
                if self.a[v][i] and not viz[i]:
                    viz[i] = 1
                    nxt.append(i)
        self._bfs_level(nxt, viz, order)

    def bfs_order_rec(self, start):
        self._check_node(start)
        viz = [0] * (self.n + 1)
        viz[start] = 1
        order = []
        self._bfs_level([start], viz, order)
        return order

    def _dfs_rec(self, v, viz, order):
        """Extra: recursive DFS (go deep into the first unvisited neighbour)."""
        viz[v] = 1
        order.append(v)
        for i in range(1, self.n + 1):
            if self.a[v][i] and not viz[i]:
                self._dfs_rec(i, viz, order)

    def dfs_order(self, start):
        self._check_node(start)
        viz = [0] * (self.n + 1)
        order = []
        self._dfs_rec(start, viz, order)
        return order

    @staticmethod
    def _print_order(order):
        print("".join(f"{v} " for v in order))

    def bfs(self, start):
        self._print_order(self.bfs_order(start))

    def bfs_rec(self, start):
        self._print_order(self.bfs_order_rec(start))

    def dfs(self, start):
        self._print_order(self.dfs_order(start))

    # ---------------- c) all paths (BFS) ----------------

    def _reset_paths(self):
        self.path_count = 0
        self.path_checksum = 0
        self.min_cost = self.max_cost = -1
        self.cheapest, self.priciest = [], []

    def _found_path(self, path, show):
        """One finished path: count it, add it to the checksum, print it if asked."""
        self.path_count += 1
        h = 0
        for k, v in enumerate(path):
            h = (h + (k + 1) * v) % MOD
        self.path_checksum = (self.path_checksum + (self.path_count % MOD) * h) % MOD
        if show:
            print(f"{self.path_text(path)}  (cost {self.path_cost(path)})")

    def all_paths_iter(self, frm, to, show):
        """Iterative BFS: a queue of unfinished paths. Returns how many paths there are."""
        self._check_node(frm)
        self._check_node(to)
        self._reset_paths()
        q = deque([[frm]])
        while q:
            path = q.popleft()
            last = path[-1]
            if last == to:
                self._found_path(path, show)
                continue
            for i in range(1, self.n + 1):
                if self.a[last][i] and i not in path:
                    q.append(path + [i])
        return self.path_count

    def _paths_level(self, level, to, show):
        """Recursive BFS: every call handles all paths of one length, then calls itself
        with the paths that are one edge longer (same order as the queue version)."""
        if not level:
            return
        nxt = []
        for path in level:
            last = path[-1]
            if last == to:
                self._found_path(path, show)
                continue
            for i in range(1, self.n + 1):
                if self.a[last][i] and i not in path:
                    nxt.append(path + [i])
        self._paths_level(nxt, to, show)

    def all_paths_rec(self, frm, to, show):
        self._check_node(frm)
        self._check_node(to)
        self._reset_paths()
        self._paths_level([[frm]], to, show)
        return self.path_count

    def all_paths(self, frm, to):
        self.all_paths_iter(frm, to, True)

    # ---------------- d) + e) cheapest and most expensive path (BFS) ----------------

    def _check_path(self, path):
        """Strict < and > keep the path found FIRST when costs are equal; BFS finds
        shorter paths first, so ties go to fewer edges, then smaller node numbers."""
        self.path_count += 1
        c = self.path_cost(path)
        if self.min_cost == -1 or c < self.min_cost:
            self.min_cost, self.cheapest = c, list(path)
        if self.max_cost == -1 or c > self.max_cost:
            self.max_cost, self.priciest = c, list(path)

    def find_extremes_iter(self, frm, to):
        self._check_node(frm)
        self._check_node(to)
        self._reset_paths()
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

    def _extremes_level(self, level, to):
        if not level:
            return
        nxt = []
        for path in level:
            last = path[-1]
            if last == to:
                self._check_path(path)
                continue
            for i in range(1, self.n + 1):
                if self.a[last][i] and i not in path:
                    nxt.append(path + [i])
        self._extremes_level(nxt, to)

    def find_extremes_rec(self, frm, to):
        self._check_node(frm)
        self._check_node(to)
        self._reset_paths()
        self._extremes_level([[frm]], to)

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

    def print_dot(self, name="G"):
        """Graphviz text, every edge labeled with its cost."""
        n = self.n
        print(f"{'digraph' if self.directed else 'graph'} {name} {{")
        print('  node [shape=circle, style=filled, fillcolor="#dce9f9", color=gray40];')
        print('  edge [color=gray40, fontcolor="#b03030"];')
        for i in range(1, n + 1):  # every node, also the ones without edges
            print(f"  {i};")
        for i in range(1, n + 1):
            for j in range(1, n + 1):
                if not self.a[i][j]:
                    continue
                if not self.directed and j < i:
                    continue  # don't print undirected edges twice
                print(f'  {i} {"->" if self.directed else "--"} {j} [label="{self.a[i][j]}"];')
        print("}")

    # ---------------- extra: graph coloring ----------------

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
