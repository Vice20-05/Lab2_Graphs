"""Turning measurements into CSV files, a terminal table and a correctness check."""
import csv
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import median

from runner import Measurement

KINDS = ["undirected", "directed"]


def kind_name(directed: bool) -> str:
    return "directed" if directed else "undirected"


RAW_FIELDS = ["lang", "algo", "mode", "n", "density", "seed", "directed", "repeat",
              "status", "wall_ms", "algo_ms", "max_rss_kb", "answer", "error"]


@dataclass
class Summary:
    """All repeats of one (lang, algo, mode, n) combined."""
    lang: str
    algo: str
    mode: str
    n: int
    density: int
    seed: int
    directed: bool
    runs: int
    algo_ms: float      # median
    wall_ms: float      # median
    max_rss_kb: int     # highest
    answer: str


def write_raw_csv(measurements: list[Measurement], path: Path) -> None:
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(RAW_FIELDS)
        for m in measurements:
            c = m.case
            w.writerow([m.lang, c.algo, c.mode, c.n, c.density, c.seed, int(c.directed), m.repeat,
                        m.status, f"{m.wall_ms:.3f}", f"{m.algo_ms:.3f}", m.max_rss_kb, m.answer, m.error])


def summarize(measurements: list[Measurement]) -> list[Summary]:
    groups = defaultdict(list)
    for m in measurements:
        if m.status == "ok":
            c = m.case
            groups[(m.lang, c.algo, c.mode, c.n, c.density, c.seed, c.directed)].append(m)
    rows = []
    for (lang, algo, mode, n, density, seed, directed), ms in groups.items():
        rows.append(Summary(
            lang, algo, mode, n, density, seed, directed, len(ms),
            algo_ms=median(m.algo_ms for m in ms),
            wall_ms=median(m.wall_ms for m in ms),
            max_rss_kb=max(m.max_rss_kb for m in ms),
            answer=ms[0].answer,
        ))
    rows.sort(key=lambda r: (r.directed, r.algo, r.n, r.lang, r.mode))
    return rows


def write_summary_csv(rows: list[Summary], path: Path) -> None:
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["lang", "algo", "mode", "n", "density", "seed", "directed", "runs",
                    "median_algo_ms", "median_wall_ms", "max_rss_kb", "answer"])
        for r in rows:
            w.writerow([r.lang, r.algo, r.mode, r.n, r.density, r.seed, int(r.directed), r.runs,
                        f"{r.algo_ms:.3f}", f"{r.wall_ms:.3f}", r.max_rss_kb, r.answer])


def print_summary(rows: list[Summary], labels: dict[str, str]) -> None:
    header = f"{'algo':<9} {'n':>5} {'lang':<7} {'mode':<4} {'algo ms':>11} {'wall ms':>10} {'peak MB':>8}  answer"
    current = None
    for r in rows:
        if (r.directed, r.algo) != current:
            current = (r.directed, r.algo)
            print(f"\n{kind_name(r.directed).upper()} graphs - {r.algo}\n{header}\n{'-' * len(header)}")
        print(f"{r.algo:<9} {r.n:>5} {labels[r.lang]:<7} {r.mode:<4} {r.algo_ms:>11.3f} "
              f"{r.wall_ms:>10.1f} {r.max_rss_kb / 1024:>8.1f}  {r.answer}")


def check_answers(measurements: list[Measurement]) -> list[str]:
    """Same graph must give the same answer in every language and in both modes."""
    answers = defaultdict(lambda: defaultdict(set))
    for m in measurements:
        if m.status == "ok":
            answers[m.case.graph_key][m.answer].add(f"{m.lang}/{m.case.mode}")
    problems = []
    for key, by_answer in answers.items():
        if len(by_answer) > 1:
            algo, n, density, seed, directed = key
            detail = "; ".join(f"{ans} <- {', '.join(sorted(who))}" for ans, who in by_answer.items())
            kind = "directed" if directed else "undirected"
            problems.append(f"{algo} n={n} density={density} seed={seed} {kind}: {detail}")
    return problems
