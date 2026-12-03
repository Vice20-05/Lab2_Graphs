"""The simplified results table: results.md in every run folder.

One row per algorithm + graph size, one column per language showing the
algorithm time as "iterative / recursive", and which one was the fastest.
"""
import csv
from pathlib import Path

from config import ALGORITHMS
from languages import LANGUAGES
from report import Summary


def load_summary(path: Path) -> list[Summary]:
    """Read a summary.csv written by an earlier run."""
    rows = []
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            rows.append(Summary(
                lang=r["lang"], algo=r["algo"], mode=r["mode"], n=int(r["n"]),
                density=int(r["density"]),
                seed=int(r.get("seed", -1)), directed=r.get("directed", "0") == "1",   # older runs: unknown
                runs=int(r["runs"]),
                algo_ms=float(r["median_algo_ms"]), wall_ms=float(r["median_wall_ms"]),
                max_rss_kb=int(r["max_rss_kb"]), answer=r["answer"],
            ))
    return rows


def fmt_ms(ms: float) -> str:
    """Short, readable number: 0.024, 3.45, 48.1, 1303."""
    if ms >= 100:
        return f"{ms:.0f}"
    if ms >= 10:
        return f"{ms:.1f}"
    if ms >= 1:
        return f"{ms:.2f}"
    return f"{ms:.3f}"


def graph_kind(rows: list[Summary]) -> str:
    kinds = {r.directed for r in rows}
    if len(kinds) > 1:
        return "directed and undirected"
    return "directed" if kinds.pop() else "undirected"


def seed_text(rows: list[Summary]) -> str:
    seeds = sorted({r.seed for r in rows})
    return "unknown" if seeds == [-1] else ", ".join(str(s) for s in seeds)


def make_markdown(rows: list[Summary], title: str) -> str:
    langs = [l for l in LANGUAGES.values() if any(r.lang == l.name for r in rows)]
    order = list(ALGORITHMS)   # same order as config.py
    algos = sorted({r.algo for r in rows}, key=lambda a: order.index(a) if a in order else len(order))
    time = {(r.lang, r.algo, r.n, r.mode): r.algo_ms for r in rows}
    density = {r.algo: r.density for r in rows}

    lines = [
        f"# Benchmark results - {title}",
        "",
        f"Graphs: **{graph_kind(rows)}**, random, seed **{seed_text(rows)}**.",
        "",
        "Algorithm time in **ms** (median, measured inside each program, start-up not counted).",
        "Each cell is **iterative / recursive**; `-` = not run (timed out).",
        "",
        "| Algorithm | n | " + " | ".join(f"{l.label} (iter / rec)" for l in langs) + " | Fastest |",
        "|---|--:|" + "|".join("--:" for _ in langs) + "|---|",
    ]
    for algo in algos:
        for n in sorted({r.n for r in rows if r.algo == algo}):
            cells = []
            best = None   # (ms, "C++ rec")
            for l in langs:
                parts = []
                for mode in ("iter", "rec"):
                    ms = time.get((l.name, algo, n, mode))
                    parts.append("-" if ms is None else fmt_ms(ms))
                    if ms is not None and (best is None or ms < best[0]):
                        best = (ms, f"{l.label} {mode}")
                cells.append(" / ".join(parts))
            fastest = f"**{best[1]}**" if best else "-"
            lines.append(f"| {algo} ({density[algo]}%) | {n} | " + " | ".join(cells) + f" | {fastest} |")

    lines += [
        "",
        "n = number of nodes, (x%) = edge density of the random graphs.",
        "Full numbers (process time, memory) are in `summary.csv`, every single run in `raw.csv`.",
        "",
    ]
    return "\n".join(lines)


def graphs_section(out_dir: Path, algos: list[str]) -> list[str]:
    """Markdown that shows the pictures in out_dir/graphs/ (made by graphs.py)."""
    folder = out_dir / "graphs"
    pngs = sorted(folder.glob("*.png")) if folder.exists() else []
    lines = ["", "## Graphs", ""]
    if not pngs:
        return lines + ["No pictures (only graphs with few nodes are drawn, see `DRAW_MAX_N` in config.py).", ""]
    lines += [
        "The random graphs used above (only the small ones are drawn). Edge labels = costs,",
        "yellow = start / end node, green = cheapest path, red = most expensive path.",
        "",
    ]
    for algo in algos:
        mine = sorted((p for p in pngs if p.stem.startswith(algo + "_n")), key=lambda p: int(p.stem.split("_n")[1]))
        if not mine:
            lines += [f"### {algo}", "", f"Not drawn: its graphs are bigger than `DRAW_MAX_N` nodes.", ""]
            continue
        lines += [f"### {algo}", ""]
        for p in mine:
            lines += [f"**n = {p.stem.split('_n')[1]}**", "", f"![{p.stem}](graphs/{p.name})", ""]
    return lines


def write_table(rows: list[Summary], out_dir: Path) -> Path:
    order = list(ALGORITHMS)
    algos = sorted({r.algo for r in rows}, key=lambda a: order.index(a) if a in order else len(order))
    out = out_dir / "results.md"
    out.write_text(make_markdown(rows, out_dir.name) + "\n".join(graphs_section(out_dir, algos)))
    return out
