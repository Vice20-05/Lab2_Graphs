import java.io.IOException;

public class Main {
    // the lab demo (runs when the program gets no arguments)
    static void demo() throws IOException, InterruptedException {
        // a) same graph as the teacher's example
        Graf g = new Graf(7, false);
        g.addEdge(1, 2); g.addEdge(1, 5); g.addEdge(2, 3); g.addEdge(3, 7);
        g.addEdge(4, 7); g.addEdge(5, 6); g.addEdge(6, 7);
        System.out.print("BFS from 1: ");
        g.bfs(1);
        System.out.print("DFS from 1: ");
        g.dfs(1);

        // d) undirected graph with prices on the nodes (made up for testing)
        Graf w = new Graf(4, false);
        w.setPrice(1, 5); w.setPrice(2, 10); w.setPrice(3, 3); w.setPrice(4, 20);
        w.addEdge(1, 2); w.addEdge(2, 3); w.addEdge(1, 3); w.addEdge(3, 4);
        w.addEdge(2, 4);
        w.allPaths(1, 3);
        w.cheapestAndMostExpensive(1, 3);
        w.printDot();

        System.out.flush();
        new ProcessBuilder("sh", "-c", "printf '\\n\\n' && echo 0 || echo 1")
                .inheritIO().start().waitFor();

        // g) graph coloring with color prices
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
