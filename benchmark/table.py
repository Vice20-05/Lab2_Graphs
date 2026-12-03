"""The simplified results table: results.md in every run folder.

One table per kind of graph (undirected, directed). Each table has one row per
algorithm + graph size, one column per language showing the algorithm time as
"iterative / recursive", and which one was the fastest. After the tables come
the pictures of the graphs (graphs/undirected/ and graphs/directed/).
"""
import csv
from pathlib import Path

from config import ALGORITHMS
from languages import LANGUAGES
from report import KINDS, Summary, kind_name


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


def seed_text(rows: list[Summary]) -> str:
    seeds = sorted({r.seed for r in rows})
    return "unknown" if seeds == [-1] else ", ".join(str(s) for s in seeds)


def sorted_algos(rows: list[Summary]) -> list[str]:
    order = list(ALGORITHMS)   # same order as config.py
    return sorted({r.algo for r in rows}, key=lambda a: order.index(a) if a in order else len(order))


def time_table(rows: list[Summary]) -> list[str]:
    """The markdown table for the rows of ONE kind of graph."""
    langs = [l for l in LANGUAGES.values() if any(r.lang == l.name for r in rows)]
    time = {(r.lang, r.algo, r.n, r.mode): r.algo_ms for r in rows}
    density = {r.algo: r.density for r in rows}

    lines = [
        "| Algorithm | n | " + " | ".join(f"{l.label} (iter / rec)" for l in langs) + " | Fastest |",
        "|---|--:|" + "|".join("--:" for _ in langs) + "|---|",
    ]
    for algo in sorted_algos(rows):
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
    return lines


def make_markdown(rows: list[Summary], title: str) -> str:
    kinds = [k for k in KINDS if any(kind_name(r.directed) == k for r in rows)]
    lines = [
        f"# Benchmark results - {title}",
        "",
        f"Random graphs, seed **{seed_text(rows)}**: " + " and ".join(f"**{k}**" for k in kinds) + ".",
        "",
        "Algorithm time in **ms** (median, measured inside each program, start-up not counted).",
        "Each cell is **iterative / recursive**; `-` = not run (timed out).",
    ]
    for kind in kinds:
        lines += ["", f"## {kind.capitalize()} graphs", ""]
        lines += time_table([r for r in rows if kind_name(r.directed) == kind])
    lines += [
        "",
        "n = number of nodes, (x%) = edge density of the random graphs.",
        "Full numbers (process time, memory) are in `summary.csv`, every single run in `raw.csv`,",
        "charts in `charts/undirected/` and `charts/directed/`.",
        "",
    ]
    return "\n".join(lines)


def graphs_section(out_dir: Path, rows: list[Summary]) -> list[str]:
    """Markdown that shows the pictures in out_dir/graphs/<kind>/ (made by graphs.py)."""
    lines = [
        "",
        "## Graphs",
        "",
        "The random graphs used above (only the small ones are drawn). Edge labels = costs,",
        "yellow = start / end node, green = cheapest path, red = most expensive path,",
        "L = BFS level. Undirected ones are in `graphs/undirected/`, directed ones in `graphs/directed/`.",
        "",
    ]
    any_picture = False
    for kind in KINDS:
        mine = [r for r in rows if kind_name(r.directed) == kind]
        if not mine:
            continue
        lines += [f"### {kind.capitalize()} graphs", ""]
        folder = out_dir / "graphs" / kind
        for algo in sorted_algos(mine):
            pngs = sorted(folder.glob(f"{algo}_n*.png"), key=lambda p: int(p.stem.split("_n")[1])) \
                if folder.exists() else []
            if not pngs:
                lines += [f"**{algo}**: not drawn, its graphs have more than `DRAW_MAX_N` nodes.", ""]
                continue
            any_picture = True
            lines += [f"#### {algo}", ""]
            for p in pngs:
                lines += [f"**n = {p.stem.split('_n')[1]}**", "", f"![{kind} {p.stem}](graphs/{kind}/{p.name})", ""]
    if not any_picture:
        lines += ["No pictures (only graphs with few nodes are drawn, see `DRAW_MAX_N` in config.py).", ""]
    return lines


def write_table(rows: list[Summary], out_dir: Path) -> Path:
    out = out_dir / "results.md"
    out.write_text(make_markdown(rows, out_dir.name) + "\n".join(graphs_section(out_dir, rows)))
    return out
