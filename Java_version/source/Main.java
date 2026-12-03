import java.io.IOException;

public class Main {
    // the lab demo (runs when the program gets no arguments)
    static void demo() throws IOException, InterruptedException {
        // a) BFS on an undirected graph (the teacher's example)
        System.out.println("a) BFS, undirected graph: 1-2 1-5 2-3 3-7 4-7 5-6 6-7");
        Graf g = new Graf(7, false);
        g.addEdge(1, 2); g.addEdge(1, 5); g.addEdge(2, 3); g.addEdge(3, 7);
        g.addEdge(4, 7); g.addEdge(5, 6); g.addEdge(6, 7);
        System.out.print("BFS from 1 (iterative): "); g.bfs(1);
        System.out.print("BFS from 1 (recursive): "); g.bfsRec(1);
        System.out.print("DFS from 1 (extra):     "); g.dfs(1);

        // b) BFS on a directed graph (edges only one way)
        System.out.println("\nb) BFS, directed graph: 1->2 1->3 3->4 4->2");
        Graf d = new Graf(4, true);
        d.addEdge(1, 2); d.addEdge(1, 3); d.addEdge(3, 4); d.addEdge(4, 2);
        System.out.print("BFS from 1: "); d.bfs(1);
        System.out.print("BFS from 4: "); d.bfs(4);
        System.out.print("BFS from 2: "); d.bfs(2);   // 2 has no outgoing edges

        // c) all paths with BFS on a directed graph
        System.out.println("\nc) All paths with BFS, directed graph: 1->2 1->3 2->3 2->4 3->4 4->1");
        Graf p = new Graf(4, true);
        p.addEdge(1, 2); p.addEdge(1, 3); p.addEdge(2, 3); p.addEdge(2, 4);
        p.addEdge(3, 4); p.addEdge(4, 1);
        System.out.println("all paths 1 -> 4:");
        p.allPaths(1, 4);
        System.out.println("all paths 4 -> 2:");
        p.allPaths(4, 2);

        // d) cheapest and most expensive path, undirected graph with edge costs
        System.out.println("\nd) Cheapest / most expensive path, undirected: A=1 B=2 C=3 D=4, A-B=10 B-C=15 A-C=20 C-D=20");
        Graf w = new Graf(4, false);
        w.addEdge(1, 2, 10); w.addEdge(2, 3, 15); w.addEdge(1, 3, 20); w.addEdge(3, 4, 20);
        System.out.println("all paths 1 -> 3:");
        w.allPaths(1, 3);
        w.cheapestAndMostExpensive(1, 3);

        // e) the same on a directed graph
        System.out.println("\ne) Cheapest / most expensive path, directed: 1->2=10 2->3=15 1->3=20 3->4=20 4->2=5");
        Graf wd = new Graf(4, true);
        wd.addEdge(1, 2, 10); wd.addEdge(2, 3, 15); wd.addEdge(1, 3, 20);
        wd.addEdge(3, 4, 20); wd.addEdge(4, 2, 5);
        System.out.println("all paths 1 -> 4:");
        wd.allPaths(1, 4);
        wd.cheapestAndMostExpensive(1, 4);
        System.out.print("back from 4 to 1 (edges are one way): ");
        wd.cheapestAndMostExpensive(4, 1);

        // f) the graphs of d) and e) as Graphviz text
        System.out.println("\nf) Graphviz text (render with dot, see how_to_run.txt)");
        w.printDot("G");
        wd.printDot("Directed");

        System.out.flush();
        new ProcessBuilder("sh", "-c", "printf '\\n\\n' && echo 0 || echo 1")
                .inheritIO().start().waitFor();

        // extra: graph coloring with color prices
        System.out.println("Extra: graph coloring, 1-2 1-3 1-4 3-4");
        Graf c = new Graf(4, false);
        c.addEdge(1, 2); c.addEdge(1, 3); c.addEdge(1, 4); c.addEdge(3, 4);
        c.findColorings();
        c.printColorings();
        c.printColoringDot();   // printed LAST so sed can cut it out
    }

    public static void main(String[] args) throws InterruptedException {
        int[] exitCode = { 0 };
        // recursion can go as deep as the number of nodes -> run on a thread with a big stack (512 MB)
        Thread worker = new Thread(null, () -> {
            try {
                if (args.length > 0) exitCode[0] = Bench.run(args);   // used by Lab2/bench.py
                else demo();
            } catch (IllegalArgumentException e) {   // a wrong node number etc.
                System.err.println("error: " + e.getMessage());
                exitCode[0] = 1;
            } catch (Exception e) {
                e.printStackTrace();
                exitCode[0] = 1;
            }
        }, "main-big-stack", 512L * 1024 * 1024);
        worker.start();
        worker.join();
        System.exit(exitCode[0]);
    }
}
