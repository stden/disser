"""Проверить обнаружение намеренных ошибок в изолированной копии репозитория."""

import argparse
import ast
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_scenarios(root, tag, report):
    env = dict(os.environ)
    # Базовый запуск не должен оставлять pyc для последующей мутации той же длины.
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONPATH"] = os.pathsep.join([str(root), str(root / "experiment"), env.get("PYTHONPATH", "")])
    result = subprocess.run(
        [sys.executable, "-m", "behave", "--tags", tag, "--format", "json", "--outfile", str(report), "--no-snippets"],
        cwd=root, env=env, capture_output=True, text=True, timeout=120,
    )
    if not report.is_file():
        raise RuntimeError(f"Behave не создал отчёт: {result.stderr or result.stdout}")
    features = json.loads(report.read_text(encoding="utf-8"))
    statuses = [scenario["status"] for feature in features for scenario in feature.get("elements", [])
                if scenario.get("type") == "scenario" and scenario.get("status") != "skipped"]
    if not statuses or "undefined" in statuses:
        raise RuntimeError(f"Мутация не имеет исполняемого сценария: {tag}")
    return result.returncode, statuses


def apply_mutation(path, mutation):
    source = path.read_text(encoding="utf-8")
    if source.count(mutation["before"]) != 1:
        raise ValueError(f"Мутация должна иметь ровно одну точку применения: {mutation['id']}")
    changed = source.replace(mutation["before"], mutation["after"], 1)
    ast.parse(changed)
    path.write_text(changed, encoding="utf-8")
    return source


def run_campaign(root, mutations, selected=None):
    root = Path(root).resolve()
    mutations = [m for m in mutations if selected is None or m["id"] == selected]
    if not mutations:
        raise ValueError("Не выбраны мутации")
    results = []
    hashes = {m["file"]: hashlib.sha256((root / m["file"]).read_bytes()).hexdigest() for m in mutations}
    with tempfile.TemporaryDirectory(prefix="disser-mutations-") as temporary:
        work = Path(temporary)
        for name in ("bdd", "features", "experiment", "typst", "specs", "tools", "scripts", "generated"):
            if (root / name).is_dir():
                shutil.copytree(root / name, work / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        shutil.copyfile(root / "behave.ini", work / "behave.ini")
        for mutation in mutations:
            report = work / "behave-result.json"
            baseline_code, baseline = run_scenarios(work, mutation["tag"], report)
            if baseline_code or any(status != "passed" for status in baseline):
                raise RuntimeError(f"Неуспешная база мутации: {mutation['id']}")
            path = work / mutation["file"]
            original = apply_mutation(path, mutation)
            try:
                code, statuses = run_scenarios(work, mutation["tag"], report)
            finally:
                path.write_text(original, encoding="utf-8")
                shutil.rmtree(path.parent / "__pycache__", ignore_errors=True)
            detected = code != 0 and any(status in {"failed", "error"} for status in statuses)
            results.append({"id": mutation["id"], "file": mutation["file"], "tag": mutation["tag"],
                            "detected": detected, "scenarios": len(statuses), "statuses": statuses})
            print(f"{mutation['id']}: {'обнаружена' if detected else 'ПРОПУЩЕНА'}", flush=True)
    for relative, expected in hashes.items():
        if hashlib.sha256((root / relative).read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"Изменён исходный файл: {relative}")
    return {"mutations": results, "detected": sum(r["detected"] for r in results),
            "total": len(results), "original_sha256": hashes,
            "scope": "Выбранные содержательные мутации; не гарантия обнаружения всех возможных ошибок."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", help="идентификатор одной мутации")
    parser.add_argument("--output", type=Path, default=ROOT / "bdd/mutation-report.json")
    args = parser.parse_args()
    mutations = json.loads((ROOT / "bdd/mutations.json").read_text(encoding="utf-8"))
    report = run_campaign(ROOT, mutations, args.only)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report["detected"] != report["total"]


if __name__ == "__main__":
    raise SystemExit(main())
