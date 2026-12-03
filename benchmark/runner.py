"""Building the programs and running one case while measuring it.

Measured per run:
  wall_ms    - whole process time (includes start-up: JVM, Python interpreter, ...)
  algo_ms    - time of the algorithm only, measured inside the program (RESULT time_ns=...)
  max_rss_kb - peak memory of the program (reported by the small measure.c helper)
"""
import os
import re
import signal
import subprocess
import time
from dataclasses import dataclass

from cases import Case
from config import BENCH_DIR
from languages import Language

RESULT_RE = re.compile(r"^RESULT time_ns=(\d+) answer=(\S+)$", re.MULTILINE)
MEASURE_RE = re.compile(r"^MEASURE maxrss_kb=(\d+)$", re.MULTILINE)

MEASURE_SRC = BENCH_DIR / "measure.c"
MEASURE_BIN = BENCH_DIR / "build" / "measure"


@dataclass
class Measurement:
    lang: str
    case: Case
    repeat: int
    status: str            # ok | timeout | error
    wall_ms: float = 0.0
    algo_ms: float = 0.0
    max_rss_kb: int = 0
    answer: str = ""
    error: str = ""


def build_measure(force: bool = False) -> None:
    """Compile the memory-measuring helper (only if missing, unless force)."""
    if MEASURE_BIN.exists() and not force:
        return
    MEASURE_BIN.parent.mkdir(exist_ok=True)
    subprocess.run(["cc", "-O2", "-Wall", "-o", str(MEASURE_BIN), str(MEASURE_SRC)], check=True)


def build(lang: Language) -> None:
    """Compile a language's program (if it needs it). Raises on compile errors."""
    if not lang.build_cmd:
        return
    print(f"building {lang.label}: {lang.build_cmd}")
    subprocess.run(lang.build_cmd, shell=True, cwd=lang.path, check=True)


def run_once(lang: Language, case: Case, repeat: int, timeout_s: float) -> Measurement:
    m = Measurement(lang.name, case, repeat, "error")
    cmd = [str(MEASURE_BIN), *lang.run_cmd(case.args())]

    start = time.perf_counter()
    # own process group, so on timeout the helper AND the program can be killed together
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, start_new_session=True)
    try:
        output, _ = proc.communicate(timeout=timeout_s)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        proc.communicate()
        m.wall_ms = (time.perf_counter() - start) * 1000
        m.status = "timeout"
        return m
    m.wall_ms = (time.perf_counter() - start) * 1000

    mem = MEASURE_RE.search(output)
    if mem:
        m.max_rss_kb = int(mem.group(1))

    match = RESULT_RE.search(output)
    if proc.returncode != 0 or not match:
        lines = [l for l in output.strip().splitlines() if not l.startswith("MEASURE")]
        m.error = lines[-1] if lines else f"exit code {proc.returncode}"
        return m

    m.status = "ok"
    m.algo_ms = int(match.group(1)) / 1e6
    m.answer = match.group(2)
    return m
