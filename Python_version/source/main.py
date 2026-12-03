import os
import sys

from graf import Graf
from bench import run_benchmark

# recursive BFS / DFS / backtracking can go as deep as the number of nodes
sys.setrecursionlimit(100_000)


def demo():
    """The lab demo (runs when the program gets no arguments)."""
    # a) BFS on an undirected graph (the teacher's example)
    print("a) BFS, undirected graph: 1-2 1-5 2-3 3-7 4-7 5-6 6-7")
    g = Graf(7, False)
    for x, y in [(1, 2), (1, 5), (2, 3), (3, 7), (4, 7), (5, 6), (6, 7)]:
        g.add_edge(x, y)
    print("BFS from 1 (iterative): ", end=""); g.bfs(1)
    print("BFS from 1 (recursive): ", end=""); g.bfs_rec(1)
    print("DFS from 1 (extra):     ", end=""); g.dfs(1)

    # b) BFS on a directed graph (edges only one way)
    print("\nb) BFS, directed graph: 1->2 1->3 3->4 4->2")
    d = Graf(4, True)
    for x, y in [(1, 2), (1, 3), (3, 4), (4, 2)]:
        d.add_edge(x, y)
    print("BFS from 1: ", end=""); d.bfs(1)
    print("BFS from 4: ", end=""); d.bfs(4)
    print("BFS from 2: ", end=""); d.bfs(2)  # 2 has no outgoing edges

    # c) all paths with BFS on a directed graph
    print("\nc) All paths with BFS, directed graph: 1->2 1->3 2->3 2->4 3->4 4->1")
    p = Graf(4, True)
    for x, y in [(1, 2), (1, 3), (2, 3), (2, 4), (3, 4), (4, 1)]:
        p.add_edge(x, y)
    print("all paths 1 -> 4:")
    p.all_paths(1, 4)
    print("all paths 4 -> 2:")
    p.all_paths(4, 2)

    # d) cheapest and most expensive path, undirected graph with edge costs
    print("\nd) Cheapest / most expensive path, undirected: A=1 B=2 C=3 D=4, A-B=10 B-C=15 A-C=20 C-D=20")
    w = Graf(4, False)
    for x, y, cost in [(1, 2, 10), (2, 3, 15), (1, 3, 20), (3, 4, 20)]:
        w.add_edge(x, y, cost)
    print("all paths 1 -> 3:")
    w.all_paths(1, 3)
    w.cheapest_and_most_expensive(1, 3)

    # e) the same on a directed graph
    print("\ne) Cheapest / most expensive path, directed: 1->2=10 2->3=15 1->3=20 3->4=20 4->2=5")
    wd = Graf(4, True)
    for x, y, cost in [(1, 2, 10), (2, 3, 15), (1, 3, 20), (3, 4, 20), (4, 2, 5)]:
        wd.add_edge(x, y, cost)
    print("all paths 1 -> 4:")
    wd.all_paths(1, 4)
    wd.cheapest_and_most_expensive(1, 4)
    print("back from 4 to 1 (edges are one way): ", end="")
    wd.cheapest_and_most_expensive(4, 1)

    # f) the graphs of d) and e) as Graphviz text
    print("\nf) Graphviz text (render with dot, see how_to_run.txt)")
    w.print_dot("G")
    wd.print_dot("Directed")

    sys.stdout.flush()
    os.system("printf '\\n\\n' && echo 0 || echo 1")

    # extra: graph coloring with color prices
    print("Extra: graph coloring, 1-2 1-3 1-4 3-4")
    c = Graf(4, False)
    for x, y in [(1, 2), (1, 3), (1, 4), (3, 4)]:
        c.add_edge(x, y)
    c.find_colorings()
    c.print_colorings()
    c.print_coloring_dot()  # printed LAST so sed can cut it out


if __name__ == "__main__":
    try:
        if len(sys.argv) > 1:
            sys.exit(run_benchmark(sys.argv[1:]))  # used by Lab2/bench.py
        demo()
    except ValueError as e:  # a wrong node number etc.
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
