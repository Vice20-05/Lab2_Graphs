"""Random graph generator. Same formula as the C++ and Java versions, so the
same seed gives the exact same graph in all 3 languages."""
from graf import Graf

MASK64 = (1 << 64) - 1


class Rng:
    """Small random number generator (64-bit LCG)."""

    def __init__(self, seed):
        self.state = seed & MASK64

    def next(self):
        self.state = (self.state * 6364136223846793005 + 1442695040888963407) & MASK64
        return self.state >> 33


def random_graph(n, density, seed, directed):
    """n nodes with prices 1..100, a chain 1-2-...-n (so 1 can always reach n),
    plus every other edge with a chance of density% (0..100)."""
    rng = Rng(seed)
    g = Graf(n, directed)

    for i in range(1, n + 1):
        g.set_price(i, 1 + rng.next() % 100)

    for i in range(1, n):
        g.add_edge(i, i + 1)

    for i in range(1, n + 1):
        for j in range(1 if directed else i + 1, n + 1):
            if i == j:
                continue
            if rng.next() % 100 < density:
                g.add_edge(i, j)
    return g
