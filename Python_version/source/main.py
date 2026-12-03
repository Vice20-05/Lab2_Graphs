import os
import sys

from graf import Graf
from bench import run_benchmark

# recursive DFS / backtracking can go as deep as the number of nodes
sys.setrecursionlimit(100_000)


def demo():
    """The lab demo (runs when the program gets no arguments)."""
    # a) same graph as the teacher's example
    g = Graf(7, False)
    for x, y in [(1, 2), (1, 5), (2, 3), (3, 7), (4, 7), (5, 6), (6, 7)]:
        g.add_edge(x, y)
    print("BFS from 1: ", end="")
    g.bfs(1)
    print("DFS from 1: ", end="")
    g.dfs(1)

    # d) undirected graph with prices on the nodes (made up for testing)
    w = Graf(4, False)
    w.set_price(1, 5); w.set_price(2, 10); w.set_price(3, 3); w.set_price(4, 20)
    for x, y in [(1, 2), (2, 3), (1, 3), (3, 4), (2, 4)]:
        w.add_edge(x, y)
    w.all_paths(1, 3)
    w.cheapest_and_most_expensive(1, 3)
    w.print_dot()

    sys.stdout.flush()
    os.system("printf '\\n\\n' && echo 0 || echo 1")

    # g) graph coloring with color prices
    c = Graf(4, False)
    for x, y in [(1, 2), (1, 3), (1, 4), (3, 4)]:
        c.add_edge(x, y)
    c.find_colorings()
    c.print_colorings()
    c.print_coloring_dot()  # printed LAST so sed can cut it out


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit(run_benchmark(sys.argv[1:]))  # used by Lab2/bench.py
    demo()
