import java.util.List;

/**
 * Benchmark mode, used by the benchmark script (Lab2/bench.py):
 *   java -cp build Main <algo> <mode> <n> <density> <seed> [directed]
 *     algo     = traverse | paths | extremes | coloring
 *     mode     = iter | rec
 *     density  = 0..100 (% chance of each extra edge)
 *     directed = 0 | 1 (default 0)
 * Prints one line:  RESULT time_ns=<algorithm time> answer=<result>
 */
public class Bench {
    public static int run(String[] args) {
        if (args.length < 5) {
            System.err.println("usage: Main <traverse|paths|extremes|coloring> <iter|rec> <n> <density> <seed> [directed]");
            return 1;
        }
        String algo = args[0], mode = args[1];
        int n = Integer.parseInt(args[2]);
        int density = Integer.parseInt(args[3]);
        long seed = Long.parseUnsignedLong(args[4]);
        boolean directed = args.length > 5 && args[5].equals("1");
        if (!mode.equals("iter") && !mode.equals("rec")) {
            System.err.println("mode must be iter or rec");
            return 1;
        }
        boolean iter = mode.equals("iter");

        Graf g = Generator.randomGraph(n, density, seed, directed);
        String answer;

        // only the algorithm itself is timed (not the graph building)
        long start = System.nanoTime(), end;
        switch (algo) {
            case "traverse" -> {
                List<Integer> order = iter ? g.bfsOrder(1) : g.dfsOrder(1);
                end = System.nanoTime();
                answer = String.valueOf(order.size());
            }
            case "paths" -> {
                long count = iter ? g.allPathsIter(1, n, false) : g.allPathsRec(1, n, false);
                end = System.nanoTime();
                answer = String.valueOf(count);
            }
            case "extremes" -> {
                if (iter) g.findExtremesIter(1, n); else g.findExtremesRec(1, n);
                end = System.nanoTime();
                answer = g.getPathCount() + "/" + g.getMinCost() + "/" + g.getMaxCost();
            }
            case "coloring" -> {
                if (iter) g.findColoringsIter(); else g.findColorings();
                end = System.nanoTime();
                answer = g.getMinColorCost() + "/" + g.getMaxColorCost();
            }
            default -> {
                System.err.println("unknown algo: " + algo);
                return 1;
            }
        }

        System.out.println("RESULT time_ns=" + (end - start) + " answer=" + answer);
        return 0;
    }
}
