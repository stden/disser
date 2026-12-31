"""Регенерация проекций и сборка PDF до стабилизации счётчиков."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from .generation import apply_outputs, generate_outputs

ROOT = Path(__file__).resolve().parents[2]


def regenerate(root, *, figures=True):
    with tempfile.TemporaryDirectory(prefix="thesis-projections-") as directory:
        stage = Path(directory)
        paths = generate_outputs(root, stage, figures=figures, slides=False)
        apply_outputs(root, stage, paths)


def build(root, options=()):
    regenerate(root)
    (root/"build").mkdir(exist_ok=True)
    for _attempt in range(3):
        before = json.loads((root/"typst/stats.json").read_text())
        subprocess.run(["typst", "compile", "--root", str(root), "typst/disser.typ",
                        "build/disser.pdf", *options], check=True, cwd=root)
        subprocess.run([sys.executable, "tools/export_stats.py"], check=True, cwd=root)
        after = json.loads((root/"typst/stats.json").read_text())
        regenerate(root, figures=False)
        if before == after:
            print(f"PDF и счётчики согласованы: {after}")
            return
    raise ValueError("Счётчики вёрстки не стабилизировались после трёх сборок")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projections-only", action="store_true")
    args, options = parser.parse_known_args()
    if args.projections_only:
        regenerate(ROOT)
    else:
        build(ROOT, options)


if __name__ == "__main__":
    main()
