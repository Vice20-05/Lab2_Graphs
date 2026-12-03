"""PNG charts: one image per algorithm, three panels (algorithm time, process time, memory).

Color = language, line style = iterative (solid, circles) / recursive (dashed, squares).
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to files, no window
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from languages import Language
from report import KINDS, Summary, kind_name

MODE_STYLE = {
    "iter": {"linestyle": "-", "marker": "o", "label": "iterative"},
    "rec": {"linestyle": "--", "marker": "s", "label": "recursive"},
}

PANELS = [
    # (field, title, y label, log scale)
    ("algo_ms", "Algorithm time (inside the program)", "ms (log scale)", True),
    ("wall_ms", "Whole process time (incl. start-up)", "ms (log scale)", True),
    ("max_rss_kb", "Peak memory", "MB", False),
]

TEXT = "#191919"
MUTED = "#666666"
GRID = "#e6e6e6"


def _style_axes(ax):
    ax.grid(True, which="major", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=9)


def plot_algo(rows: list[Summary], algo: str, langs: list[Language], out: Path) -> bool:
    rows = [r for r in rows if r.algo == algo]
    if not rows:
        return False

    fig, axes = plt.subplots(1, len(PANELS), figsize=(16, 5), constrained_layout=True)
    density = rows[0].density
    kind = "directed" if rows[0].directed else "undirected"
    fig.suptitle(f"{algo}: C++ vs Java vs Python, iterative vs recursive  ({kind}, density {density}%, seed {rows[0].seed})",
                 color=TEXT, fontsize=14, fontweight="bold")

    for ax, (field, title, ylabel, log) in zip(axes, PANELS):
        _style_axes(ax)
        for lang in langs:
            for mode, style in MODE_STYLE.items():
                pts = sorted((r.n, getattr(r, field)) for r in rows if r.lang == lang.name and r.mode == mode)
                if not pts:
                    continue
                xs = [p[0] for p in pts]
                ys = [p[1] / 1024 if field == "max_rss_kb" else p[1] for p in pts]
                ax.plot(xs, ys, color=lang.color, linestyle=style["linestyle"], marker=style["marker"],
                        markersize=6, linewidth=2, markeredgecolor="white", markeredgewidth=1)
        ax.set_title(title, color=TEXT, fontsize=11, loc="left")
        ax.set_xlabel("number of nodes (n)", color=MUTED)
        ax.set_ylabel(ylabel, color=MUTED)
        if log:
            ax.set_yscale("log")

    # one legend for the whole figure: colors = languages, line styles = modes
    handles = [Line2D([], [], color=l.color, linewidth=3, label=l.label) for l in langs]
    handles += [Line2D([], [], color=MUTED, linestyle=s["linestyle"], marker=s["marker"], linewidth=2,
                       label=s["label"]) for s in MODE_STYLE.values()]
    fig.legend(handles=handles, loc="outside lower center", ncol=len(handles), frameon=False,
               labelcolor=TEXT)

    fig.savefig(out, dpi=130, facecolor="white")
    plt.close(fig)
    return True


def plot_all(rows: list[Summary], algos: list[str], langs: list[Language], out_dir: Path) -> list[Path]:
    """charts/undirected/<algo>.png and charts/directed/<algo>.png"""
    written = []
    for kind in KINDS:
        mine = [r for r in rows if kind_name(r.directed) == kind]
        if not mine:
            continue
        folder = out_dir / "charts" / kind
        folder.mkdir(parents=True, exist_ok=True)
        for algo in algos:
            out = folder / f"{algo}.png"
            if plot_algo(mine, algo, langs, out):
                written.append(out)
    return written
