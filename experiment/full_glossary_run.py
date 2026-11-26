#!/usr/bin/env python3
"""Изолированная подготовка нового контроля с полным глоссарием."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

from harness import MODELS

SOURCE = Path(__file__).resolve().parent
PROTOCOL = "full-glossary-control-v1"
MODULES = (
    "adsl.py", "adsl_k.py", "adsl_check.py", "adsl_run.py",
    "tasks.py", "tasks_k.py", "evaluate.py", "evaluate_k.py",
    "harness.py", "harness_k.py",
)
DESCRIPTIONS = ("ADSL.md", "ADSL_K.md", "FULL_GLOSSARY_PROTOCOL.md")


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_revision() -> str | None:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=SOURCE,
            stderr=subprocess.DEVNULL, text=True,
        ).strip()
    except (FileNotFoundError, subprocess.CalledProcessError):
        return None


def series_inputs() -> dict[str, Path]:
    files = {name: SOURCE / name for name in (*MODULES, *DESCRIPTIONS)}
    files["GLOSSARY.md"] = SOURCE / "GLOSSARY_FULL.md"
    for pattern in ("data/*/*.csv", "reference_programs_k/*.json"):
        for path in sorted(SOURCE.glob(pattern)):
            files[path.relative_to(SOURCE).as_posix()] = path
    return files


def checked_destination(directory: Path) -> Path:
    directory = directory.resolve()
    if directory == SOURCE or directory.is_relative_to(SOURCE):
        raise ValueError("Каталог новой серии должен находиться вне исходного experiment/")
    return directory


def prepare_series(directory: Path) -> Path:
    directory = checked_destination(directory)
    files = series_inputs()
    directory.mkdir(parents=True, exist_ok=False)
    for relative, source in files.items():
        target = directory / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    manifest = {
        "protocol": PROTOCOL,
        "status": "prepared; no AI results",
        "source_directory": str(SOURCE),
        "source_commit": source_revision(),
        "original_glossary_sha256": file_hash(SOURCE / "GLOSSARY.md"),
        "source_sha256": {path.relative_to(SOURCE).as_posix(): file_hash(path) for path in files.values()},
        "staged_sha256": {relative: file_hash(directory / relative) for relative in files},
    }
    (directory / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
    )
    return directory


def verify_series(directory: Path) -> Path:
    directory = checked_destination(directory)
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    if manifest["protocol"] != PROTOCOL:
        raise ValueError("Неизвестный протокол серии")
    expected_paths = set(series_inputs())
    if set(manifest["staged_sha256"]) != expected_paths:
        raise ValueError("Состав входов отличается от протокола")
    for relative, expected in manifest["staged_sha256"].items():
        path = directory / relative
        if not path.resolve().is_relative_to(directory) or file_hash(path) != expected:
            raise ValueError(f"Вход изменён: {relative}")
    if (directory / "results/runs_k.jsonl").exists():
        raise FileExistsError("В каталоге уже есть результаты; выберите новую серию")
    return directory


def execute_series(directory: Path, models: str, repetitions: int, jobs: int) -> None:
    model_names = models.split(",")
    if (
        repetitions < 1 or jobs < 1
        or len(model_names) != len(set(model_names))
        or not set(model_names) <= set(MODELS)
    ):
        raise ValueError("Проверьте имена моделей, число повторов и параллельных задач")
    directory = verify_series(directory)
    command = [
        sys.executable, "harness_k.py", "run", "--models", models,
        "--reps", str(repetitions), "--jobs", str(jobs),
    ]
    (directory / "execution.json").write_text(
        json.dumps({"status": "requested", "command": command}, indent=2) + "\n", encoding="utf-8",
    )
    subprocess.run(command, cwd=directory, check=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", required=True, type=Path)
    parser.add_argument("--execute", action="store_true", help="действительно вызвать агента")
    parser.add_argument("--models", default="haiku,sonnet")
    parser.add_argument("--reps", type=int, default=2)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args(argv)
    try:
        if not args.directory.exists():
            prepare_series(args.directory)
        elif not args.execute:
            raise FileExistsError("Каталог уже существует; подготовка его не перезаписывает")
        if args.execute:
            execute_series(args.directory, args.models, args.reps, args.jobs)
        else:
            print(f"Контроль подготовлен: {args.directory}. Агент не запускался.")
    except (ValueError, FileExistsError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
