#include <iostream>
#include <cstdlib>
#include <stdexcept>

#include "graf.h"
#include "bench.h"

using namespace std;

// the lab demo (runs when the program gets no arguments)
void demo() {
    // a) BFS on an undirected graph (the teacher's example)
    cout << "a) BFS, undirected graph: 1-2 1-5 2-3 3-7 4-7 5-6 6-7" << endl;
    Graf g(7, false);
    g.addEdge(1, 2); g.addEdge(1, 5); g.addEdge(2, 3); g.addEdge(3, 7);
    g.addEdge(4, 7); g.addEdge(5, 6); g.addEdge(6, 7);
    cout << "BFS from 1 (iterative): "; g.bfs(1);
    cout << "BFS from 1 (recursive): "; g.bfsRec(1);
    cout << "DFS from 1 (extra):     "; g.dfs(1);

    // b) BFS on a directed graph (edges only one way)
    cout << endl << "b) BFS, directed graph: 1->2 1->3 3->4 4->2" << endl;
    Graf d(4, true);
    d.addEdge(1, 2); d.addEdge(1, 3); d.addEdge(3, 4); d.addEdge(4, 2);
    cout << "BFS from 1: "; d.bfs(1);
    cout << "BFS from 4: "; d.bfs(4);
    cout << "BFS from 2: "; d.bfs(2);   // 2 has no outgoing edges

    // c) all paths with BFS on a directed graph
    cout << endl << "c) All paths with BFS, directed graph: 1->2 1->3 2->3 2->4 3->4 4->1" << endl;
    Graf p(4, true);
    p.addEdge(1, 2); p.addEdge(1, 3); p.addEdge(2, 3); p.addEdge(2, 4);
    p.addEdge(3, 4); p.addEdge(4, 1);
    cout << "all paths 1 -> 4:" << endl;
    p.allPaths(1, 4);
    cout << "all paths 4 -> 2:" << endl;
    p.allPaths(4, 2);

    // d) cheapest and most expensive path, undirected graph with edge costs
    cout << endl << "d) Cheapest / most expensive path, undirected: A=1 B=2 C=3 D=4,"
         << " A-B=10 B-C=15 A-C=20 C-D=20" << endl;
    Graf w(4, false);
    w.addEdge(1, 2, 10); w.addEdge(2, 3, 15); w.addEdge(1, 3, 20); w.addEdge(3, 4, 20);
    cout << "all paths 1 -> 3:" << endl;
    w.allPaths(1, 3);
    w.cheapestAndMostExpensive(1, 3);

    // e) the same on a directed graph
    cout << endl << "e) Cheapest / most expensive path, directed:"
         << " 1->2=10 2->3=15 1->3=20 3->4=20 4->2=5" << endl;
    Graf wd(4, true);
    wd.addEdge(1, 2, 10); wd.addEdge(2, 3, 15); wd.addEdge(1, 3, 20);
    wd.addEdge(3, 4, 20); wd.addEdge(4, 2, 5);
    cout << "all paths 1 -> 4:" << endl;
    wd.allPaths(1, 4);
    wd.cheapestAndMostExpensive(1, 4);
    cout << "back from 4 to 1 (edges are one way): ";
    wd.cheapestAndMostExpensive(4, 1);

    // f) the graphs of d) and e) as Graphviz text
    cout << endl << "f) Graphviz text (render with dot, see how_to_run.txt)" << endl;
    w.printDot("G");
    wd.printDot("Directed");

    cout << flush;
    system("printf '\\n\\n' && echo 0 || echo 1");

    // extra: graph coloring with color prices
    cout << "Extra: graph coloring, 1-2 1-3 1-4 3-4" << endl;
    Graf c(4, false);
    c.addEdge(1, 2); c.addEdge(1, 3); c.addEdge(1, 4); c.addEdge(3, 4);
    c.findColorings();
    c.printColorings();
    c.printColoringDot();   // printed LAST so sed can cut it out
}

int main(int argc, char* argv[]) {
    try {
        if (argc > 1)
            return runBenchmark(argc, argv);   // used by Lab2/bench.py
        demo();
    } catch (const invalid_argument& e) {      // a wrong node number etc.
        cerr << "error: " << e.what() << endl;
        return 1;
    }
    return 0;
}
