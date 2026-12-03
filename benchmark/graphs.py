"""Pictures of the graphs the benchmark used: results/<run>/graphs/<undirected|directed>/<algo>_n<n>.png

Only graphs with at most DRAW_MAX_N nodes are drawn (bigger ones are unreadable).
  traverse : the graph, BFS start node marked, every node labeled with its BFS level
  paths    : the graph, start (1) and end (n) marked, number of paths in the title
  extremes : the cheapest path in green, the most expensive path in red
  coloring : the cheapest and the most expensive coloring side by side

The graph is rebuilt with the Python version's generator: the same seed gives the
exact same graph in all 3 languages. The paths / colorings come from the run's answers.
"""
import shutil
import subprocess
import sys
from pathlib import Path

from config import ALGORITHMS, LAB_DIR
from report import Summary, kind_name

sys.path.append(str(LAB_DIR / "Python_version" / "source"))
from generator import random_graph                      # noqa: E402  (same graph as every language)
from graf import COLOR_FILL, COLOR_NAME                  # noqa: E402

GREEN = "#2a9d4b"      # cheapest path
RED = "#d62828"        # most expensive path
NODE = "#dce9f9"
END = "#f2c14e"        # start / end node
GRAY = "gray55"


def _graph_header(g, title: str) -> list[str]:
    kind = "digraph" if g.directed else "graph"
    return [
        f"{kind} G {{",
        f'  label="{title}"; labelloc=t; fontsize=16; fontname="Helvetica";',
        "  layout=neato; overlap=false; splines=true; sep=\"+12\"; start=1;",
        f'  node [shape=circle, style=filled, fillcolor="{NODE}", color=gray40, fontname="Helvetica"];',
        f'  edge [color="{GRAY}", fontsize=10, fontcolor="#555555", fontname="Helvetica"];',
    ]


def _edges(g):
    """Every edge once: (x, y, cost)."""
    for i in range(1, g.n + 1):
        for j in range(1, g.n + 1):
            if g.a[i][j] and (g.directed or i < j):
                yield i, j, g.a[i][j]


def _path_edges(path: list[int], directed: bool) -> set:
    pairs = set(zip(path, path[1:]))
    if not directed:
        pairs |= {(y, x) for x, y in pairs}
    return pairs


def graph_dot(g, title: str, cheap=(), pricey=(), levels=None, marked=()) -> str:
    """One graph: costs on the edges, optional highlighted paths / BFS levels / marked nodes."""
    arrow = "->" if g.directed else "--"
    cheap_e, pricey_e = _path_edges(list(cheap), g.directed), _path_edges(list(pricey), g.directed)
    lines = _graph_header(g, title)
    for v in range(1, g.n + 1):
        label = f"{v}" if levels is None else f"{v}\\nL{levels.get(v, '-')}"
        fill = END if v in marked else NODE
        lines.append(f'  {v} [label="{label}", fillcolor="{fill}"];')
    for x, y, cost in _edges(g):
        attrs = [f'label="{cost}"']
        in_cheap, in_pricey = (x, y) in cheap_e, (x, y) in pricey_e
        if in_cheap and in_pricey:
            attrs += [f'color="{GREEN}:{RED}"', "penwidth=3"]
        elif in_cheap:
            attrs += [f'color="{GREEN}"', "penwidth=3", f'fontcolor="{GREEN}"']
        elif in_pricey:
            attrs += [f'color="{RED}"', "penwidth=3", f'fontcolor="{RED}"']
        lines.append(f"  {x} {arrow} {y} [{', '.join(attrs)}];")
    lines.append("}")
    return "\n".join(lines)


def coloring_dot(g, title: str, low: list[int], high: list[int], low_cost: str, high_cost: str) -> str:
    """Cheapest and most expensive coloring side by side (colors = node colors)."""
    lines = [
        "graph C {",
        f'  label="{title}"; labelloc=t; fontsize=16; fontname="Helvetica";',
        f'  node [shape=circle, style=filled, color=gray40, fontname="Helvetica"];',
        f'  edge [color="{GRAY}"];',
    ]
    for prefix, name, col, cost in (("a", "Cheapest", low, low_cost), ("b", "Most expensive", high, high_cost)):
        lines += [f"  subgraph cluster_{prefix} {{", f'    label="{name} coloring - cost: {cost}";']
        for v in range(1, g.n + 1):
            c = col[v - 1]
            text = "black" if c == 1 else "white"   # black text only on White
            lines.append(f'    {prefix}{v} [label="{v}\\n{COLOR_NAME[c]}", fillcolor="{COLOR_FILL[c]}", fontcolor={text}];')
        pairs = {(min(x, y), max(x, y)) for x, y, _ in _edges(g)}   # coloring ignores direction
        for x, y in sorted(pairs):
            lines.append(f"    {prefix}{x} -- {prefix}{y};")
        lines.append("  }")
    lines.append("}")
    return "\n".join(lines)


def _bfs_levels(g) -> dict:
    order = g.bfs_order(1)
    level = {1: 0}
    for v in order:
        for i in range(1, g.n + 1):
            if g.a[v][i] and i not in level:
                level[i] = level[v] + 1
    return level


def make_dot(row: Summary) -> str | None:
    """The DOT text for one benchmark case (None if its answer can't be used)."""
    g = random_graph(row.n, row.density, row.seed, row.directed)
    kind = "directed" if row.directed else "undirected"
    base = f"{row.algo} - n={row.n}, density {row.density}%, seed {row.seed}, {kind}"
    parts = row.answer.split("/")

    if row.algo == "traverse":
        return graph_dot(g, f"{base}\\nBFS from 1, L = level (distance from 1)",
                         levels=_bfs_levels(g), marked={1})
    if row.algo == "paths":
        return graph_dot(g, f"{base}\\n{parts[0]} paths from 1 to {row.n}", marked={1, row.n})
    if row.algo == "extremes" and len(parts) == 5:
        count, lo, hi, cheap, pricey = parts
        if cheap == "-":
            return graph_dot(g, f"{base}\\nno path from 1 to {row.n}", marked={1, row.n})
        cheap_p = [int(x) for x in cheap.split("-")]
        pricey_p = [int(x) for x in pricey.split("-")]
        title = (f"{base}\\n{count} paths from 1 to {row.n}:  "
                 f"cheapest (green) {cheap.replace('-', ' > ')} = {lo},  "
                 f"most expensive (red) {pricey.replace('-', ' > ')} = {hi}")
        return graph_dot(g, title, cheap=cheap_p, pricey=pricey_p, marked={1, row.n})
    if row.algo == "coloring" and len(parts) == 4:
        lo, hi, low, high = parts
        return coloring_dot(g, base, [int(c) for c in low], [int(c) for c in high], lo, hi)
    return None


def draw_graphs(rows: list[Summary], out_dir: Path, max_n: int) -> list[Path]:
    """Draw every benchmark graph with n <= max_n into out_dir/graphs/<kind>/. Returns the PNG files."""
    if not shutil.which("dot"):
        print("Graphviz (dot) not found -> no graph pictures")
        return []
    cases = {}
    for r in rows:   # one picture per (kind, algo, n); every language had the same answer
        if r.n <= max_n and r.seed >= 0:
            key = (r.directed, r.algo, r.n)
            if key not in cases or r.lang == "cpp":
                cases[key] = r
    if not cases:
        return []

    order = list(ALGORITHMS)
    written = []
    for (directed, algo, n), row in sorted(cases.items(), key=lambda kv: (
            kv[0][0], order.index(kv[0][1]) if kv[0][1] in order else 99, kv[0][2])):
        dot = make_dot(row)
        if dot is None:
            continue
        folder = out_dir / "graphs" / kind_name(directed)
        folder.mkdir(parents=True, exist_ok=True)
        png = folder / f"{algo}_n{n}.png"
        engine = "dot" if algo == "coloring" else "neato"
        subprocess.run([engine, "-Tpng", "-Gdpi=110", "-o", str(png)], input=dot, text=True, check=True)
        written.append(png)
    return written
