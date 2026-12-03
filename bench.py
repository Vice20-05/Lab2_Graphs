#!/usr/bin/env python3
"""Benchmark: C++ vs Java vs Python, iterative vs recursive.

This is THE benchmark script. The pieces it uses live in benchmark/.

Examples (run from Lab2):
    ./bench.py                              # everything with benchmark/config.py defaults
    ./bench.py --algos coloring --repeats 5
    ./bench.py --langs cpp java --modes rec --sizes 6 8 10 --density 50
    ./bench.py --no-build --no-charts
    ./bench.py --types directed             # only directed graphs (default: both kinds)

Output goes to results/<date_time>/: results.md (simple table + pictures of the graphs),
raw.csv, summary.csv, charts/<kind>/ (one chart per algorithm) and graphs/<kind>/
(the small graphs, drawn); <kind> = undirected or directed.

    ./bench.py --table results/<date_time>    # only (re)make results.md for an earlier run
"""
import os
import sys
from pathlib import Path

BENCH_DIR = Path(__file__).resolve().parent / "benchmark"
VENV_DIR = BENCH_DIR / ".venv"

# restart with the benchmark's own Python (benchmark/.venv has matplotlib for the charts)
if (VENV_DIR / "bin" / "python").exists() and Path(sys.prefix).resolve() != VENV_DIR.resolve():
    venv_python = str(VENV_DIR / "bin" / "python")
    os.execv(venv_python, [venv_python, __file__, *sys.argv[1:]])

sys.path.insert(0, str(BENCH_DIR))  # so the imports below find benchmark/*.py

import argparse
import sys
from datetime import datetime

import config
from cases import make_cases
from languages import LANGUAGES
from report import check_answers, print_summary, summarize, write_raw_csv, write_summary_csv
from runner import build, build_measure, run_once
from table import load_summary, write_table
from graphs import draw_graphs


def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--langs", nargs="+", choices=list(LANGUAGES), default=list(LANGUAGES))
    p.add_argument("--algos", nargs="+", choices=list(config.ALGORITHMS), default=list(config.ALGORITHMS))
    p.add_argument("--modes", nargs="+", choices=config.MODES, default=config.MODES)
    p.add_argument("--sizes", nargs="+", type=int, help="graph sizes for every chosen algo (overrides config.py)")
    p.add_argument("--density", type=int, help="edge density %% 0..100 (overrides config.py)")
    p.add_argument("--seed", type=int, default=config.SEED)
    p.add_argument("--types", nargs="+", choices=["undirected", "directed"], default=config.GRAPH_TYPES,
                   help="which kinds of graphs (default: both)")
    p.add_argument("--repeats", type=int, default=config.REPEATS)
    p.add_argument("--timeout", type=float, default=config.TIMEOUT_S, help="seconds per run")
    p.add_argument("--no-build", action="store_true", help="skip compiling C++ / Java")
    p.add_argument("--no-charts", action="store_true", help="only write the CSV files")
    p.add_argument("--no-graphs", action="store_true", help="don't draw the graphs into results/<run>/graphs/")
    p.add_argument("--draw-max", type=int, default=config.DRAW_MAX_N, metavar="N",
                   help="only draw graphs with at most N nodes (default %(default)s)")
    p.add_argument("--table", metavar="RUN_DIR",
                   help="don't benchmark, only (re)make results.md for an earlier run, e.g. results/2026-12-03_13-20-53")
    return p.parse_args()


def table_only(run_dir: Path, args) -> int:
    """--table: make results.md (+ the graph pictures) from the summary.csv of an earlier run."""
    summary = run_dir / "summary.csv"
    if not summary.exists():
        print(f"no summary.csv in {run_dir}")
        return 1
    rows = load_summary(summary)
    if not args.no_graphs:
        draw_graphs(rows, run_dir, args.draw_max)
    out = write_table(rows, run_dir)
    print(out.read_text())
    print(f"written to {out}")
    return 0


def main():
    args = parse_args()
    if args.table:
        return table_only(Path(args.table), args)
    langs = [LANGUAGES[name] for name in args.langs]

    build_measure(force=not args.no_build)   # memory-measuring helper (measure.c)
    if not args.no_build:
        for lang in langs:
            build(lang)

    cases = make_cases(args.algos, args.modes, args.seed, args.types, args.sizes, args.density)
    total = len(cases) * len(langs) * args.repeats
    print(f"\n{len(cases)} cases x {len(langs)} languages x {args.repeats} repeats = {total} runs\n")

    measurements = []
    given_up = set()   # (lang, algo, mode, directed) that timed out -> bigger sizes are skipped
    done = 0
    for case in cases:              # sizes go from small to big
        for lang in langs:          # languages take turns, so they run under the same conditions
            combo = (lang.name, case.algo, case.mode, case.directed)
            if combo in given_up:
                done += args.repeats
                continue
            for r in range(1, args.repeats + 1):
                done += 1
                m = run_once(lang, case, r, args.timeout)
                measurements.append(m)
                kind = "dir" if case.directed else "und"
                tag = f"[{done:>4}/{total}] {kind} {lang.label:<6} {case.algo:<9} {case.mode:<4} n={case.n:<5} #{r}"
                if m.status == "ok":
                    print(f"{tag}  algo {m.algo_ms:>10.3f} ms  wall {m.wall_ms:>8.1f} ms  "
                          f"peak {m.max_rss_kb / 1024:>6.1f} MB  -> {m.answer}")
                else:
                    print(f"{tag}  {m.status.upper()} {m.error}")
                if m.status == "timeout":
                    print(f"         {lang.label} {case.algo} {case.mode} ({kind}): skipping bigger sizes")
                    given_up.add(combo)
                    done += args.repeats - r
                    break

    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    out_dir = config.RESULTS_DIR / stamp
    k = 2
    while out_dir.exists():   # two runs in the same second -> don't overwrite
        out_dir = config.RESULTS_DIR / f"{stamp}_{k}"
        k += 1
    out_dir.mkdir(parents=True)
    rows = summarize(measurements)
    write_raw_csv(measurements, out_dir / "raw.csv")
    write_summary_csv(rows, out_dir / "summary.csv")
    pictures = [] if args.no_graphs else draw_graphs(rows, out_dir, args.draw_max)
    table_path = write_table(rows, out_dir)

    print_summary(rows, {l.name: l.label for l in langs})

    problems = check_answers(measurements)
    print("\nCorrectness: " + ("all languages and modes agree" if not problems else "MISMATCHES!"))
    for p in problems:
        print("  " + p)

    if not args.no_charts:
        try:
            from charts import plot_all
        except ImportError:
            print("\nmatplotlib not found -> no charts (pip install -r requirements.txt)")
        else:
            for path in plot_all(rows, args.algos, langs, out_dir):
                print(f"chart: {path}")

    if pictures:
        print(f"graph pictures: {len(pictures)} in {out_dir / 'graphs'}/undirected + /directed")
    print(f"\nsimple table: {table_path}")
    print(f"results in {out_dir}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
