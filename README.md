# Graphs - Lab 2

The same graph program written in **C++**, **Java** and **Python**, plus a benchmark
that compares the three languages, and the **iterative** and **recursive** version of
every algorithm, on time and memory.

<p align="center">
  <img src="CPP_version/source/graf.png" height="260" alt="graph with nodes colored by price">
  &nbsp;&nbsp;&nbsp;
  <img src="CPP_version/source/coloring.png" height="260" alt="cheapest and most expensive coloring">
</p>

---

## Contents

- [What the program does](#what-the-program-does)
- [Folder structure](#folder-structure)
- [Quick start](#quick-start)
- [The benchmark](#the-benchmark)
- [Results](#results)
- [How to change things](#how-to-change-things)

---

## What the program does

The class `Graf` stores a graph as an **adjacency matrix** (nodes are numbered `1..n`),
and every **node has a price**.

| Task | What | Iterative version | Recursive version |
|---|---|---|---|
| a) b) | Traversal from node 1 | BFS (the teacher's, with a queue array) | DFS |
| c) | All paths `from -> to` | queue of unfinished paths | backtracking |
| d) e) | Cheapest and most expensive path<br>(cost = sum of the node prices) | queue of unfinished paths | backtracking |
| f) | Graphviz picture, nodes colored by price (green = cheap, red = expensive) | - | - |
| g) | Cheapest and most expensive **valid coloring** | loop that tracks the current node | `tryColor` backtracking |

### Graph coloring (g)

Neighbouring nodes can never have the same color, and every color has a price:

| White | Black | Red | Green | Blue |
|:-:|:-:|:-:|:-:|:-:|
| 10 | 20 | 30 | 40 | 50 |

The backtracking colors nodes `1, 2, ..., n` in order. For each node it tries every color that
no neighbour already has, goes one node deeper, then **undoes** the color and tries the next one.
Each time all `n` nodes are colored, it compares that coloring's cost with the cheapest and the most
expensive found so far.

Test graph `1-2, 1-3, 1-4, 3-4`:

```
Cheapest coloring - cost: 70
1: Black, 2: White, 3: White, 4: Red
Most expensive coloring - cost: 170
1: Red, 2: Blue, 3: Green, 4: Blue
```

All three languages print **exactly the same output** (byte for byte), so the pictures are only
made once, from the fastest version (C++).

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
│   │                     + out.txt, graf.png, coloring.png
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

### Pictures (Graphviz)

```bash
cd CPP_version
./run_terminal/graf | sed -n '/graph G {/,/^}/p'        | dot -Tpng -o source/graf.png
./run_terminal/graf | sed -n '/graph Coloring {/,/^}/p' | dot -Tpng -o source/coloring.png
```

### Benchmark mode (any language)

```bash
./run_terminal/graf <algo> <mode> <n> <density> <seed> [directed]
./run_terminal/graf coloring rec 8 30 42
# RESULT time_ns=298767 answer=170/310
```

| Argument | Values |
|---|---|
| `algo` | `traverse`, `paths`, `extremes`, `coloring` |
| `mode` | `iter`, `rec` |
| `n` | number of nodes |
| `density` | `0..100`, chance (%) of each extra edge |
| `seed` | same seed = same graph |
| `directed` | `0` (default) or `1` |

The random graph always contains the chain `1-2-...-n`, so node 1 can always reach node `n`.

---

## The benchmark

```bash
./bench.py
```

This builds C++ and Java, then runs every algorithm in both modes, in all 3 languages,
3 times each. Languages take turns on every case, so they all run under the same conditions.
It starts the Python from `benchmark/.venv` by itself (that one has matplotlib for the charts).

**What gets measured**

| Measure | Meaning |
|---|---|
| algorithm time | measured **inside** the program, around the algorithm only |
| process time | the whole run, **including** start-up (JVM, Python interpreter) |
| peak memory | the most memory the process used (from the kernel, via `benchmark/measure.c`) |

It also checks that **every language and both modes give the same answer** on the same graph.

**Output** (in `results/<date_time>/`)

| File | |
|---|---|
| `results.md` | simple table: algorithm time, `iter / rec` per language, fastest |
| `summary.csv` | median per language / algorithm / mode / size |
| `raw.csv` | every single run |
| `<algo>.png` | chart: algorithm time, process time and memory vs. size |

**Useful options**

```bash
./bench.py --algos coloring                          # one algorithm
./bench.py --langs cpp java --modes rec              # some languages / modes
./bench.py --algos paths --sizes 8 10 12 --density 50
./bench.py --repeats 5 --seed 7 --directed
./bench.py --timeout 10                              # slow runs are killed, bigger sizes skipped
./bench.py --no-build --no-charts
./bench.py --table results/2026-12-03_13-20-53       # only remake results.md of an old run
./bench.py --help
```

First-time setup, if `benchmark/.venv` is missing:

```bash
python3 -m venv benchmark/.venv
benchmark/.venv/bin/pip install -r benchmark/requirements.txt
```

---

## Results

Largest size of each algorithm, **algorithm time in ms** (median of 3 runs), from the run
`results/2026-12-03_13-20-53`:

| Algorithm | n | C++ iter / rec | Java iter / rec | Python iter / rec | Fastest |
|---|--:|--:|--:|--:|---|
| traverse (10% edges) | 3000 | 13.4 / 17.1 | 27.4 / 61.8 | 237 / 294 | **C++ iter** |
| all paths (30%) | 16 | 169 / 21.5 | 286 / 44.2 | 1053 / 542 | **C++ rec** |
| cheapest / priciest path (30%) | 16 | 166 / 24.3 | 261 / 45.7 | 1166 / 648 | **C++ rec** |
| coloring (30%) | 13 | 34.7 / 36.6 | 52.2 / 47.5 | 1482 / 1426 | **C++ iter** |

Peak memory for all paths at `n = 16`:

| | C++ | Java | Python |
|---|--:|--:|--:|
| iterative | 22 MB | 183 MB | 50 MB |
| recursive | 4 MB | 49 MB | 13 MB |

**What this shows**

- **C++ is the fastest everywhere**, Java usually comes second, and Python is roughly
  15-45x slower than C++.
- **Paths: recursive wins by a lot** (about 2-8x faster, and much less memory). The iterative
  version keeps a queue of whole paths and copies a path on every step, while backtracking
  works on just one path and undoes each step.
- **Traversal and coloring: iterative and recursive are about the same.** They do the same
  amount of work, and the cost of a function call barely shows.
- **Start-up matters for small inputs:** Java needs about 80-100 ms just to start the JVM and
  Python about 20-30 ms. For a small graph that is more time than the algorithm itself.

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
| change the CSV files / terminal table / answer check | `benchmark/report.py` |
| change how runs are started or measured | `benchmark/runner.py` |

**Requirements:** `g++` (C++17), JDK 17+ (`javac`, `java`), Python 3.10+, Graphviz (`dot`)
for the pictures, and a C compiler (`cc`) for `benchmark/measure.c`.
Tested on Linux.
