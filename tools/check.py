"""Run repository checks with the active Python interpreter."""
import argparse
import subprocess
import sys
from pathlib import Path


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    root = Path(__file__).resolve().parents[1]
    subprocess.run([sys.executable, "tools/render_town_meeting_index.py", "--check"], cwd=root, check=True)
    for directory in ("tests", "tools"):
        subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", directory, "-v"],
            cwd=root, check=True,
        )


if __name__ == "__main__":
    main()
