import java.util.List;

/**
 * Benchmark mode, used by the benchmark script (Lab2/bench.py):
 *   java -cp build Main <algo> <mode> <n> <density> <seed> [directed]
 *     algo     = traverse | paths | extremes | coloring
 *     mode     = iter | rec
 *     n        = number of nodes, 1..20000 (the matrix needs n*n memory)
 *     density  = 0..100 (% chance of each extra edge)
 *     seed     = 0 or more
 *     directed = 0 | 1 (default 0)
 * Prints one line:  RESULT time_ns=<algorithm time> answer=<result>
 * The answer is the same in every language and mode if the results are the same:
 *   traverse : <visited>/<checksum of the BFS order>
 *   paths    : <count>/<checksum of all paths, in BFS order>
 *   extremes : <count>/<min>/<max>/<cheapest path>/<most expensive path>
 *   coloring : <min>/<max>/<cheapest coloring>/<most expensive coloring>
 */
public class Bench {
    static final long MOD = 1_000_000_007L;

    static int usage(String why) {
        System.err.println("error: " + why);
        System.err.println("usage: Main <traverse|paths|extremes|coloring> <iter|rec> <n> <density 0-100> <seed> [directed 0|1]");
        return 1;
    }

    // the whole number in text, or null if it is not one
    static Long readNumber(String text) {
        try {
            return Long.parseLong(text);
        } catch (NumberFormatException e) {
            return null;
        }
    }

    static String join(List<Integer> values, String sep) {
        if (values.isEmpty()) return "-";
        StringBuilder sb = new StringBuilder();
        for (int k = 0; k < values.size(); k++) {
            if (k > 0) sb.append(sep);
            sb.append(values.get(k));
        }
        return sb.toString();
    }

    static String digits(int[] col) {   // coloring of nodes 1..n as one string
        StringBuilder sb = new StringBuilder();
        for (int i = 1; i < col.length; i++) sb.append(col[i]);
        return sb.toString();
    }

    public static int run(String[] args) {
        if (args.length < 5) return usage("not enough arguments");
        String algo = args[0], mode = args[1];
        Long n = readNumber(args[2]), density = readNumber(args[3]), seed = readNumber(args[4]);
        Long directed = args.length > 5 ? readNumber(args[5]) : Long.valueOf(0);
        if (!List.of("traverse", "paths", "extremes", "coloring").contains(algo)) return usage("unknown algo: " + algo);
        if (!mode.equals("iter") && !mode.equals("rec")) return usage("mode must be iter or rec");
        if (n == null || n < 1 || n > 20000) return usage("n must be a number between 1 and 20000 (the matrix needs n*n memory)");
        if (density == null || density < 0 || density > 100) return usage("density must be 0..100");
        if (seed == null || seed < 0) return usage("seed must be a number >= 0");
        if (directed == null || (directed != 0 && directed != 1)) return usage("directed must be 0 or 1");
        boolean iter = mode.equals("iter");
        int size = n.intValue();

        Graf g = Generator.randomGraph(size, density.intValue(), seed, directed == 1);
        String answer;

        // only the algorithm itself is timed (not building the graph or the answer)
        long start = System.nanoTime(), end;
        switch (algo) {
            case "traverse" -> {
                List<Integer> order = iter ? g.bfsOrder(1) : g.bfsOrderRec(1);
                end = System.nanoTime();
                long h = 0;
                for (int k = 0; k < order.size(); k++)
                    h = (h + (long) (k + 1) * order.get(k)) % MOD;
                answer = order.size() + "/" + h;
            }
            case "paths" -> {
                long count = iter ? g.allPathsIter(1, size, false) : g.allPathsRec(1, size, false);
                end = System.nanoTime();
                answer = count + "/" + g.getPathChecksum();
            }
            case "extremes" -> {
                if (iter) g.findExtremesIter(1, size); else g.findExtremesRec(1, size);
                end = System.nanoTime();
                answer = g.getPathCount() + "/" + g.getMinCost() + "/" + g.getMaxCost()
                       + "/" + join(g.getCheapest(), "-") + "/" + join(g.getPriciest(), "-");
            }
            default -> {   // coloring
                if (iter) g.findColoringsIter(); else g.findColorings();
                end = System.nanoTime();
                answer = g.getMinColorCost() + "/" + g.getMaxColorCost()
                       + "/" + digits(g.getMinColoring()) + "/" + digits(g.getMaxColoring());
            }
        }

        System.out.println("RESULT time_ns=" + (end - start) + " answer=" + answer);
        return 0;
    }
}
