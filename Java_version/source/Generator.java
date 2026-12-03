/**
 * Random graph generator. Same formula as the C++ and Python versions, so the
 * same seed gives the exact same graph in all 3 languages.
 */
public class Generator {
    // small random number generator (64-bit LCG); Java's long wraps around like uint64_t
    private long state;

    public Generator(long seed) {
        state = seed;
    }

    public long next() {
        state = state * 6364136223846793005L + 1442695040888963407L;
        return state >>> 33;   // >>> = unsigned shift, same as C++ on uint64_t
    }

    // n nodes with prices 1..100, a chain 1-2-...-n (so 1 can always reach n),
    // plus every other edge with a chance of density% (0..100)
    public static Graf randomGraph(int n, int density, long seed, boolean directed) {
        Generator rng = new Generator(seed);
        Graf g = new Graf(n, directed);

        for (int i = 1; i <= n; i++)
            g.setPrice(i, 1 + (int) (rng.next() % 100));

        for (int i = 1; i < n; i++)
            g.addEdge(i, i + 1);

        for (int i = 1; i <= n; i++)
            for (int j = (directed ? 1 : i + 1); j <= n; j++) {
                if (i == j) continue;
                if (rng.next() % 100 < density)
                    g.addEdge(i, j);
            }
        return g;
    }
}
