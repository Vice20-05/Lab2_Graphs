"""The languages being compared.

To add a language: make a <Lang>_version folder with a run_terminal/graf launcher that
understands the benchmark arguments, then add one entry to LANGUAGES below.
"""
from dataclasses import dataclass
from pathlib import Path

from config import LAB_DIR


@dataclass(frozen=True)
class Language:
    name: str                 # short id used on the command line and in the CSV
    label: str                # pretty name for charts / tables
    folder: str               # folder inside Lab2
    build_cmd: str | None     # shell command run inside the folder before benchmarking (None = nothing to build)
    color: str                # chart color

    @property
    def path(self) -> Path:
        return LAB_DIR / self.folder

    def run_cmd(self, args: list[str]) -> list[str]:
        """Command that runs one benchmark case."""
        return [str(self.path / "run_terminal" / "graf"), *args]


# chart colors: fixed order, validated colorblind-safe for 3 series
LANGUAGES: dict[str, Language] = {
    "cpp": Language(
        name="cpp", label="C++", folder="CPP_version",
        build_cmd="g++ -std=c++17 -O2 -Wall -Wextra source/*.cpp -o run_terminal/graf",
        color="#257de0",
    ),
    "java": Language(
        name="java", label="Java", folder="Java_version",
        build_cmd="mkdir -p build && javac -d build source/*.java",
        color="#f47230",
    ),
    "python": Language(
        name="python", label="Python", folder="Python_version",
        build_cmd=None,
        color="#00b894",
    ),
}
