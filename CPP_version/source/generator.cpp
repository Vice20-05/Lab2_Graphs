#include "generator.h"

Graf randomGraph(int n, int density, uint64_t seed, bool directed) {
    Rng rng(seed);
    Graf g(n, directed);

    for (int i = 1; i <= n; i++)
        g.setPrice(i, 1 + (int)(rng.next() % 100));

    for (int i = 1; i < n; i++)
        g.addEdge(i, i + 1);

    for (int i = 1; i <= n; i++)
        for (int j = (directed ? 1 : i + 1); j <= n; j++) {
            if (i == j) continue;
            if ((int)(rng.next() % 100) < density)
                g.addEdge(i, j);
        }
    return g;
}
