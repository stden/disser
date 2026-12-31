"""Проверки изоляции нового контроля с полным глоссарием."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

try:
    import full_glossary_run
except ModuleNotFoundError:
    full_glossary_run = None


@pytest.fixture
def runner():
    return full_glossary_run


def test_prepare_isolates_full_glossary_and_hidden_data(runner, tmp_path):
    assert runner is not None, "Подготовка полного глоссария ещё не реализована"
    destination = tmp_path / "control"
    runner.prepare_series(destination)
    source = Path(runner.__file__).parent
    full = (source / "GLOSSARY_FULL.md").read_text(encoding="utf-8")
    assert full.startswith((source / "GLOSSARY.md").read_text(encoding="utf-8"))
    assert (destination / "GLOSSARY.md").read_text(encoding="utf-8") == full
    assert (destination / "harness_k.py").read_bytes() == (source / "harness_k.py").read_bytes()
    assert (destination / "data/holdout/accidents.csv").read_bytes() == (
        source / "data/holdout/accidents.csv"
    ).read_bytes()
    assert not (destination / "results/runs_k.jsonl").exists()
    manifest = json.loads((destination / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["protocol"] == "full-glossary-control-v1"
    assert "GLOSSARY.md" in manifest["staged_sha256"]
    assert "data/holdout/accidents.csv" in manifest["staged_sha256"]


def test_prepare_refuses_source_tree(runner):
    destination = Path(runner.__file__).parent / "new-control-must-not-exist"
    with pytest.raises(ValueError):
        runner.prepare_series(destination)
    assert not destination.exists()


def test_prepare_refuses_existing_directory(runner, tmp_path):
    marker = tmp_path / "preserve.txt"
    marker.write_text("сохранить", encoding="utf-8")
    with pytest.raises(FileExistsError):
        runner.prepare_series(tmp_path)
    assert marker.read_text(encoding="utf-8") == "сохранить"


def test_execute_refuses_changed_staged_input(runner, tmp_path):
    destination = tmp_path / "control"
    runner.prepare_series(destination)
    (destination / "GLOSSARY.md").write_text("изменено", encoding="utf-8")
    with pytest.raises(ValueError, match="GLOSSARY"):
        runner.execute_series(destination, "haiku", 1, 1)


def test_execute_refuses_existing_results(runner, tmp_path):
    destination = tmp_path / "control"
    runner.prepare_series(destination)
    (destination / "results").mkdir()
    (destination / "results/runs_k.jsonl").write_text("already exists\n", encoding="utf-8")
    with pytest.raises(FileExistsError):
        runner.execute_series(destination, "haiku", 1, 1)


def test_execute_uses_original_harness_without_shell(runner, tmp_path, monkeypatch):
    destination = tmp_path / "control"
    runner.prepare_series(destination)
    calls = []

    def capture(command, *, cwd, check):
        calls.append((command, cwd, check))

    monkeypatch.setattr(runner.subprocess, "run", capture)
    runner.execute_series(destination, "haiku", 1, 2)
    command, cwd, check = calls[0]
    assert command == [sys.executable, "harness_k.py", "run", "--models", "haiku", "--reps", "1", "--jobs", "2"]
    assert Path(cwd) == destination
    assert check is True


def test_execute_refuses_duplicate_model_ids(runner, tmp_path, monkeypatch):
    destination = tmp_path / "control"
    runner.prepare_series(destination)

    def forbid(command, *, cwd, check):
        pytest.fail("Повтор модели не должен приводить к вызову агента")

    monkeypatch.setattr(runner.subprocess, "run", forbid)
    with pytest.raises(ValueError):
        runner.execute_series(destination, "haiku,haiku", 2, 1)


def test_cli_prepares_without_starting_agent(runner, tmp_path):
    destination = tmp_path / "control"
    environment = {**os.environ, "PATH": str(tmp_path)}
    result = subprocess.run(
        [sys.executable, runner.__file__, "--directory", str(destination)],
        env=environment, capture_output=True, text=True, check=True,
    )
    assert "подготовлен" in result.stdout.lower()
    assert (destination / "manifest.json").exists()
    assert not (destination / "results/runs_k.jsonl").exists()
