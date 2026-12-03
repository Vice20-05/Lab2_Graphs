"""What to run: one Case = one algorithm, mode and graph."""
from dataclasses import dataclass

from config import ALGORITHMS


@dataclass(frozen=True)
class Case:
    algo: str        # traverse | paths | extremes | coloring
    mode: str        # iter | rec
    n: int           # number of nodes
    density: int     # % chance of each extra edge
    seed: int
    directed: bool

    def args(self) -> list[str]:
        """Command line arguments for the language programs (benchmark mode)."""
        return [self.algo, self.mode, str(self.n), str(self.density), str(self.seed),
                "1" if self.directed else "0"]

    @property
    def graph_key(self) -> tuple:
        """Cases with the same graph_key must give the same answer in every language and mode."""
        return (self.algo, self.n, self.density, self.seed, self.directed)


def make_cases(algos, modes, seed, types, sizes=None, density=None) -> list[Case]:
    """Every combination of graph type x algorithm x size x mode.
    types = ["undirected", "directed"] (or one of them); sizes / density override config.py."""
    cases = []
    for kind in types:
        for algo in algos:
            settings = ALGORITHMS[algo]
            for n in (sizes or settings["sizes"]):
                for mode in modes:
                    d = settings["density"] if density is None else density
                    cases.append(Case(algo, mode, n, d, seed, kind == "directed"))
    return cases
