# Graphs - Lab 2 (BFS)

The same graph program written in **C++**, **Java** and **Python**. Every BFS algorithm has an
**iterative** and a **recursive** version, and a benchmark compares the three languages and the
two versions on time and memory.

<p align="center">
  <img src="CPP_version/source/graf.png" height="250" alt="undirected graph with edge costs">
  &nbsp;&nbsp;&nbsp;
  <img src="CPP_version/source/graf_directed.png" height="250" alt="directed graph with edge costs">
  &nbsp;&nbsp;&nbsp;
  <img src="CPP_version/source/coloring.png" height="250" alt="cheapest and most expensive coloring">
</p>

---

## Contents

- [The tasks](#the-tasks)
- [Folder structure](#folder-structure)
- [Quick start](#quick-start)
- [The benchmark](#the-benchmark)
- [Results](#results)
- [Limits](#limits)
- [How to change things](#how-to-change-things)

---

## The tasks

The class `Graf` stores the graph as an **adjacency matrix**: `a[x][y]` = cost of the edge
`x -> y`, `0` = no edge. Nodes are numbered `1..n`. An undirected graph stores every edge both
ways; a directed graph stores it only one way.

| Task | What | Iterative | Recursive |
|---|---|---|---|
| a) | BFS on an **undirected** graph | `bfsOrder`: the teacher's queue | `bfsOrderRec`: one call per level |
| b) | BFS on a **directed** graph | same functions | same functions |
| c) | **All paths** between two nodes with BFS, directed graph | `allPathsIter`: queue of paths | `allPathsRec`: one call per path length |
| d) | **Cheapest and most expensive** path, undirected graph, costs on the edges | `findExtremesIter` | `findExtremesRec` |
| e) | Same as d) on a **directed** graph | same functions | same functions |
| f) | Picture of the graph | `printDot`, rendered with Graphviz | - |
| + | Table of the measurements | `./bench.py` writes `results/<run>/results.md` | |

**Both versions are BFS.** The recursive one does exactly what the queue does, one level at a
time: each call takes every node (or path) at the current distance, builds the next level, and
calls itself with it. That is why both versions print the same order and find the same paths.

**Ties:** when two paths have the same cost, the one found first wins. BFS finds shorter paths
first, so ties go to the path with **fewer edges**, then **smaller node numbers**. Both versions
apply the same rule.

**Checks:** every function rejects a node outside `1..n`, and a cost below 1, with a clear error.

### What the demo prints

`./run_terminal/graf` with no arguments runs one example per task. All 3 languages print
exactly the same output (the `<-` notes are added here, they are not printed).

```
a) BFS, undirected graph: 1-2 1-5 2-3 3-7 4-7 5-6 6-7
BFS from 1 (iterative): 1 2 5 3 6 7 4
BFS from 1 (recursive): 1 2 5 3 6 7 4
DFS from 1 (extra):     1 2 3 7 4 6 5

b) BFS, directed graph: 1->2 1->3 3->4 4->2
BFS from 1: 1 2 3 4
BFS from 4: 4 2
BFS from 2: 2                       <- 2 has no outgoing edges

c) All paths with BFS, directed graph: 1->2 1->3 2->3 2->4 3->4 4->1
all paths 1 -> 4:
1 -> 2 -> 4  (cost 2)
1 -> 3 -> 4  (cost 2)
1 -> 2 -> 3 -> 4  (cost 3)
all paths 4 -> 2:
4 -> 1 -> 2  (cost 2)

d) Cheapest / most expensive path, undirected: A=1 B=2 C=3 D=4, A-B=10 B-C=15 A-C=20 C-D=20
all paths 1 -> 3:
1 -> 3  (cost 20)
1 -> 2 -> 3  (cost 25)
Cheapest:       1 -> 3 = 20
Most expensive: 1 -> 2 -> 3 = 25    <- the task's example: A -> B -> C = 25

e) Cheapest / most expensive path, directed: 1->2=10 2->3=15 1->3=20 3->4=20 4->2=5
all paths 1 -> 4:
1 -> 3 -> 4  (cost 40)
1 -> 2 -> 3 -> 4  (cost 45)
Cheapest:       1 -> 3 -> 4 = 40
Most expensive: 1 -> 2 -> 3 -> 4 = 45
back from 4 to 1 (edges are one way): No path from 4 to 1
```

Then come the Graphviz text of the graphs from d) and e) (task f) and the extra.

### Extras (not part of the task)

- **DFS** (`dfsOrder`), shown next to BFS in a).
- **Cheapest / most expensive graph coloring**: neighbouring nodes can't have the same color, and
  colors have prices (White 10, Black 20, Red 30, Green 40, Blue 50). It tries every valid
  coloring by backtracking (`findColorings`), or with a loop (`findColoringsIter`).
  Test graph `1-2, 1-3, 1-4, 3-4` gives **70** and **170** (right-hand picture above).

---

## Folder structure

```
Lab2/
├── bench.py              ← THE benchmark script
├── results/              ← benchmark output, one folder per run (not committed)
├── benchmark/            ← the pieces bench.py is built from
│
├── CPP_version/
│   ├── source/           main.cpp, graf.h/.cpp, generator.h/.cpp, bench.h/.cpp
│   │                     + out.txt, graf.png, graf_directed.png, coloring.png
│   ├── build/            debug build (VS Code / gdb)
│   └── run_terminal/     graf (the program) + how_to_run.txt
│
├── Java_version/
│   ├── source/           Main.java, Graf.java, Generator.java, Bench.java + out.txt
│   ├── build/            compiled .class files
│   └── run_terminal/     graf (launcher) + how_to_run.txt
│
└── Python_version/
    ├── source/           main.py, graf.py, generator.py, bench.py + out.txt
    └── run_terminal/     graf (launcher) + how_to_run.txt
```

Each language uses the same split:

| File | Job |
|---|---|
| `main` | the lab demo, or benchmark mode when it gets arguments |
| `graf` | the `Graf` class with all the algorithms |
| `generator` | random graph from a seed (same formula everywhere, so the **same seed gives the same graph in all 3 languages**) |
| `bench` | benchmark mode: runs one algorithm and prints `RESULT time_ns=... answer=...` |

Every `run_terminal/how_to_run.txt` lists each command and explains what it does.
The pictures are only made from C++, because the other two print exactly the same graph text.

---

## Quick start

### C++

```bash
cd CPP_version
g++ -std=c++17 -O2 -Wall -Wextra source/*.cpp -o run_terminal/graf   # build
./run_terminal/graf                                                   # lab demo
```

### Java

```bash
cd Java_version
javac -d build source/*.java      # build
./run_terminal/graf               # lab demo  (= java -cp build Main)
```

### Python

```bash
cd Python_version
./run_terminal/graf               # lab demo  (= python3 source/main.py)
```

### Pictures (Graphviz, task f)

```bash
cd CPP_version
./run_terminal/graf | sed -n '/^graph G {/,/^}/p'          | dot -Tpng -o source/graf.png
./run_terminal/graf | sed -n '/^digraph Directed {/,/^}/p' | dot -Tpng -o source/graf_directed.png
./run_terminal/graf | sed -n '/graph Coloring {/,/^}/p'    | dot -Tpng -o source/coloring.png
```

### Benchmark mode (any language)

```bash
./run_terminal/graf <algo> <mode> <n> <density> <seed> [directed]
./run_terminal/graf extremes rec 9 30 42
# RESULT time_ns=... answer=157/39/481/1-3-9/1-6-5-4-3-2-8-7-9
```

| Argument | Values |
|---|---|
| `algo` | `traverse` (BFS), `paths` (c), `extremes` (d/e), `coloring` (extra) |
| `mode` | `iter`, `rec` |
| `n` | number of nodes, `1..20000` |
| `density` | `0..100`, chance (%) of each extra edge |
| `seed` | same seed = same graph |
| `directed` | `0` (default) or `1` |

The random graph always contains the chain `1-2-...-n`, so node 1 can always reach node `n`, and
every edge gets a random cost `1..100`. Wrong arguments print `error: ...` and exit with code 1.

The `answer` is built so that it only matches if the results really are the same:

| algo | answer |
|---|---|
| traverse | number of visited nodes / checksum of the BFS **order** |
| paths | number of paths / checksum of **all the paths**, in order |
| extremes | number of paths / min / max / **cheapest path** / **most expensive path** |
| coloring | min / max / **cheapest coloring** / **most expensive coloring** |

---

## The benchmark

```bash
./bench.py
```

This builds C++ and Java, then runs every algorithm on **undirected and directed** random
graphs, in both modes, in all 3 languages, 3 times each. Languages take turns on every case, so they all run under the same conditions.
It starts the Python from `benchmark/.venv` by itself (that one has matplotlib for the charts).

**What gets measured**

| Measure | Meaning |
|---|---|
| algorithm time | measured **inside** the program, around the algorithm only |
| process time | the whole run, **including** start-up (JVM, Python interpreter) |
| peak memory | the most memory the process used (from the kernel, via `benchmark/measure.c`) |

It also checks that **every language and both modes give the same answer** (see the table
above) on the same graph, and prints `Correctness: all languages and modes agree` or the
mismatches.

**Output** (in `results/<date_time>/`)

| File | |
|---|---|
| `results.md` | simple tables, one for **undirected** and one for **directed** graphs: algorithm time `iter / rec` per language, fastest; then the graph pictures |
| `graphs/undirected/`, `graphs/directed/` | the graphs that were used (only small ones, `n ≤ 20`): costs on the edges; cheapest path green and most expensive red; both colorings; BFS levels |
| `charts/undirected/`, `charts/directed/` | one chart per algorithm: algorithm time, process time and memory vs. size |
| `summary.csv` | median per language / algorithm / mode / size (+ density, seed, directed) |
| `raw.csv` | every single run |

**Useful options**

```bash
./bench.py --algos extremes                          # one algorithm
./bench.py --langs cpp java --modes rec              # some languages / modes
./bench.py --types directed                          # only directed graphs (default: both)
./bench.py --algos paths --sizes 8 10 12 --density 50
./bench.py --repeats 5 --seed 7
./bench.py --timeout 10                              # slow runs are killed, bigger sizes skipped
./bench.py --no-build --no-charts
./bench.py --draw-max 30 / --no-graphs              # bigger graph pictures / none
./bench.py --table results/2026-12-03_14-50-11       # only remake results.md (+ pictures) of an old run
./bench.py --help
```

First-time setup, if `benchmark/.venv` is missing:

```bash
python3 -m venv benchmark/.venv
benchmark/.venv/bin/pip install -r benchmark/requirements.txt
```

---

## Results

From the run `results/2026-12-03_14-50-11`: random graphs with seed 42, the largest size of each
algorithm, **algorithm time in ms** (median of 3 runs). Every language and both modes gave the
same answers on every graph, undirected and directed.

### Undirected graphs

| Algorithm | n | C++ iter / rec | Java iter / rec | Python iter / rec | Fastest |
|---|--:|--:|--:|--:|---|
| BFS traversal (10% edges) | 3000 | 14.1 / 17.5 | 30.1 / 37.2 | 215 / 264 | **C++ iter** |
| all paths (30%) | 16 | 190 / 248 | 322 / 565 | 1740 / 1710 | **C++ iter** |
| cheapest / most expensive path (30%) | 16 | 161 / 167 | 250 / 278 | 1330 / 1640 | **C++ iter** |
| coloring, extra (30%) | 13 | 26.6 / 30.0 | 50.6 / 42.2 | 1350 / 1290 | **C++ iter** |

### Directed graphs

| Algorithm | n | C++ iter / rec | Java iter / rec | Python iter / rec | Fastest |
|---|--:|--:|--:|--:|---|
| BFS traversal (10% edges) | 3000 | 13.8 / 17.8 | 27.3 / 32.9 | 205 / 240 | **C++ iter** |
| all paths (30%) | 16 | 131 / 132 | 192 / 230 | 892 / 1081 | **C++ iter** |
| cheapest / most expensive path (30%) | 16 | 123 / 126 | 182 / 232 | 1180 / 1142 | **C++ iter** |
| coloring, extra (30%) | 13 | 1.28 / 1.33 | 7.69 / 5.42 | 54.3 / 51.8 | **C++ iter** |

Peak memory for all paths at `n = 16`:

| | C++ | Java | Python |
|---|--:|--:|--:|
| undirected (269 541 paths), iterative BFS (queue) | 23 MB | 193 MB | 51 MB |
| undirected, recursive BFS (levels) | 124 MB | 224 MB | 173 MB |
| directed (184 094 paths), iterative BFS (queue) | 19 MB | 138 MB | 42 MB |
| directed, recursive BFS (levels) | 95 MB | 171 MB | 135 MB |

The run folder also has pictures of every small graph it used (`graphs/undirected/`,
`graphs/directed/`) and one chart per algorithm (`charts/undirected/`, `charts/directed/`).

**What this shows**

- **C++ is the fastest everywhere**, Java comes second (about 1.5-2x slower), and Python is
  about 7-50x slower than C++.
- **For BFS, the iterative version usually wins.** Both do the same work in the same order,
  but the recursive one keeps a **whole level** in memory (the current level plus the next
  one), while the queue drops each path as soon as it has been processed. The recursive one is
  mostly 0-30% slower (a few cases are a tie), and on the path searches it always uses
  more memory, up to about 5x.
- **Directed graphs are a bit faster** for the path searches: with the edges going one way
  there are fewer paths (184 094 vs 269 541 at `n = 16`). The **coloring** is much faster on the
  directed graphs: this generator gives them more edges, and more neighbours means fewer valid
  colorings to try.
- **For the coloring (extra)**, the loop and the recursion are almost the same: same search,
  and a function call costs very little.
- **Start-up matters for small graphs:** Java needs about 80-100 ms just to start the JVM and
  Python about 20-30 ms. For a small graph that is more time than the algorithm itself.

---

## Limits

- **Memory grows with `n²`:** the adjacency matrix has `n × n` cells, about 1.6 GB at
  `n = 20000` in C++ and Java, more in Python. Benchmark mode therefore refuses `n > 20000`.
- **All paths / cheapest / most expensive are exponential:** the number of paths explodes. At
  30% density, `n = 16` has about 130 000 paths, and Python already needs about 25 s at `n = 18`.
  The benchmark's timeout (30 s by default) kills a slow run and skips the bigger sizes.
- **Coloring** tries up to `5ⁿ` colorings, so it is also only for small graphs.
- **Recursion depth** is fine: recursive BFS only goes as deep as the number of levels (at most
  `n`). Python's limit is raised to 100 000, and Java runs on a 512 MB stack.

---

## How to change things

| I want to... | Change |
|---|---|
| test other graph sizes / densities by default | `benchmark/config.py` |
| change repeats, timeout or seed | `benchmark/config.py` (or the command-line options) |
| add a language | make a `<Lang>_version` folder with a `run_terminal/graf` launcher, then add it to `benchmark/languages.py` |
| add an algorithm | add it to the `bench` file of every language, then to `ALGORITHMS` in `benchmark/config.py` |
| change the charts | `benchmark/charts.py` |
| change the simple table | `benchmark/table.py` |
| change the graph pictures in the results | `benchmark/graphs.py` (size limit: `DRAW_MAX_N` in `config.py`) |
| change the CSV files / terminal table / answer check | `benchmark/report.py` |
| change how runs are started or measured | `benchmark/runner.py` |

**Requirements:** `g++` (C++17), JDK 17+ (`javac`, `java`), Python 3.10+, Graphviz (`dot`)
for the pictures, and a C compiler (`cc`) for `benchmark/measure.c`.
Tested on Linux.
