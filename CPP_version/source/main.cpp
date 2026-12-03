#include <iostream>
#include <cstdlib>

#include "graf.h"
#include "bench.h"

using namespace std;

// the lab demo (runs when the program gets no arguments)
void demo() {
    // a) same graph as the teacher's example
    Graf g(7, false);
    g.addEdge(1, 2); g.addEdge(1, 5); g.addEdge(2, 3); g.addEdge(3, 7);
    g.addEdge(4, 7); g.addEdge(5, 6); g.addEdge(6, 7);
    cout << "BFS from 1: ";
    g.bfs(1);
    cout << "DFS from 1: ";
    g.dfs(1);

    // d) undirected graph with prices on the nodes (made up for testing)
    Graf w(4, false);
    w.setPrice(1, 5); w.setPrice(2, 10); w.setPrice(3, 3); w.setPrice(4, 20);
    w.addEdge(1, 2); w.addEdge(2, 3); w.addEdge(1, 3); w.addEdge(3, 4);
    w.addEdge(2, 4);
    w.allPaths(1, 3);
    w.cheapestAndMostExpensive(1, 3);
    w.printDot();

    cout << flush;
    system("printf '\\n\\n' && echo 0 || echo 1");

    // g) graph coloring with color prices
    Graf c(4, false);
    c.addEdge(1, 2); c.addEdge(1, 3); c.addEdge(1, 4); c.addEdge(3, 4);
    c.findColorings();
    c.printColorings();
    c.printColoringDot();   // printed LAST so sed can cut it out
}

int main(int argc, char* argv[]) {
    if (argc > 1)
        return runBenchmark(argc, argv);   // used by Lab2/bench.py
    demo();
    return 0;
}
