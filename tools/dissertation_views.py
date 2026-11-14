#!/usr/bin/env python3
"""Проверить декларативную карту и получить представления без изменения рукописи."""

import argparse
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STATUSES = {"доказано", "измерено", "пилот", "предложено", "план"}
EVIDENCE_KINDS = {"model", "skill_contract", "proposition", "lemma", "method", "study"}


def read_sources(model, root):
    texts = {}
    root = root.resolve()
    for source_id, source in model["sources"].items():
        relative = Path(source["path"])
        path = (root / relative).resolve()
        if relative.is_absolute() or not path.is_relative_to(root):
            raise ValueError(f"source outside repository: {source_id}")
        if not path.is_file():
            raise ValueError(f"missing source: {source_id}: {relative}")
        texts[source_id] = path.read_text(encoding="utf-8")
    return texts


def resolve_pointer(document, pointer):
    if not pointer:
        return document
    if not pointer.startswith("/") or re.search(r"~(?![01])", pointer):
        raise ValueError(f"invalid JSON Pointer: {pointer}")
    value = document
    for encoded in pointer[1:].split("/"):
        key = encoded.replace("~1", "/").replace("~0", "~")
        if isinstance(value, list):
            if not re.fullmatch(r"0|[1-9][0-9]*", key):
                raise ValueError(f"unresolved JSON Pointer: {pointer}")
            key = int(key)
        try:
            value = value[key]
        except (KeyError, IndexError, TypeError) as error:
            raise ValueError(f"unresolved JSON Pointer: {pointer}") from error
    return value


def validate_status(node):
    kind, status = node["kind"], node.get("status")
    if kind in EVIDENCE_KINDS and status not in STATUSES:
        raise ValueError(f"{node['id']} requires evidence status")
    if status is not None and status not in STATUSES:
        raise ValueError(f"unknown evidence status: {node['id']}")
    if kind in {"proposition", "lemma"}:
        if status != "доказано" or not node.get("assumptions"):
            raise ValueError(f"proof requires assumptions and proven status: {node['id']}")
    if status == "доказано" and kind not in {"proposition", "lemma"}:
        raise ValueError(f"proven status requires formal proof: {node['id']}")
    if kind != "study":
        return
    if node.get("execution") == "not_run":
        if status != "план" or node.get("metric_refs"):
            raise ValueError(f"not_run study requires plan status without results: {node['id']}")
        return
    if node.get("execution") != "completed" or status not in {"измерено", "пилот"}:
        raise ValueError(f"completed study requires measured or pilot status: {node['id']}")


def validate_references(record, ids, sources):
    for key, value in record.items():
        if not key.endswith(("_refs", "_ref")):
            continue
        targets = value if key.endswith("_refs") else [value]
        known = sources if key in {"source_refs", "source_ref"} else ids
        if not isinstance(targets, list) or not all(isinstance(item, str) for item in targets):
            raise ValueError(f"references must be strings: {record['id']}.{key}")
        for target in targets:
            if target not in known:
                raise ValueError(f"unknown reference: {record['id']}.{key} → {target}")


def validate_model(model, texts):
    if model["schema_version"] != 1:
        raise ValueError("unsupported schema_version")
    if set(model["statuses"]) != STATUSES:
        raise ValueError("status vocabulary mismatch")
    records = model["nodes"] + model["metrics"]
    ids = [record["id"] for record in records]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate ID")
    if not all(re.fullmatch(r"[a-z][a-z0-9_.]*", item) for item in ids):
        raise ValueError("invalid ID")
    for record in records:
        if not record.get("title"):
            raise ValueError(f"missing title: {record['id']}")
        validate_references(record, set(ids), texts)
    for node in model["nodes"]:
        validate_status(node)
        if not node.get("source_refs"):
            raise ValueError(f"node requires source evidence: {node['id']}")
        if node.get("anchor") and not any(node["anchor"] in texts[key] for key in node["source_refs"]):
            raise ValueError(f"missing source anchor: {node['id']}")
    nodes_by_id = {node["id"]: node for node in model["nodes"]}
    for metric in model["metrics"]:
        if "study_ref" not in metric:
            continue
        study = nodes_by_id.get(metric["study_ref"], {})
        if study.get("kind") != "study" or study.get("execution") != "completed":
            raise ValueError(f"metric requires completed study: {metric['id']}")


def build_views(model, root):
    texts = read_sources(model, root)
    validate_model(model, texts)
    documents = {}
    metrics = []
    for metric in model["metrics"]:
        if "value" in metric:
            raise ValueError(f"metric value must come from source: {metric['id']}")
        source = metric["source_ref"]
        if source not in documents:
            documents[source] = json.loads(texts[source])
        value = resolve_pointer(documents[source], metric["pointer"])
        metrics.append({**metric, "value": value})
    data = {**model, "metrics": metrics}
    lines = ["# Декларативная карта диссертации", "", model["scope"], "",
             "Порождено tools/dissertation_views.py; изменения вносить в model.json и первичные источники.", "",
             "| ID | Структура | Статус | Источники |", "|---|---|---|---|"]
    for node in model["nodes"]:
        sources = ", ".join(model["sources"][key]["path"] for key in node["source_refs"])
        lines.append(f"| {node['id']} | {node['title']} | {node.get('status', '—')} | {sources} |")
    lines.extend(["", "## Значения из первичных JSON", "",
                  "| ID | Значение | Единица | Источник и JSON Pointer |", "|---|---|---|---|"])
    for metric in metrics:
        path = model["sources"][metric["source_ref"]]["path"]
        value = json.dumps(metric["value"], ensure_ascii=False)
        lines.append(f"| {metric['id']} | {value} | {metric['unit']} | {path}#{metric['pointer']} |")
    lines.extend(["", model.get("mapping_note", ""), ""])
    return {"overview.md": "\n".join(lines),
            "dissertation.json": json.dumps(data, ensure_ascii=False, indent=2) + "\n"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--model", type=Path, default=ROOT / "specs/dissertation/model.json")
    parser.add_argument("--output", type=Path, default=ROOT / "specs/dissertation/generated")
    parser.add_argument("--check", action="store_true", help="проверить актуальность представлений без записи")
    args = parser.parse_args()
    try:
        model = json.loads(args.model.read_text(encoding="utf-8"))
        views = build_views(model, args.root)
        for name, content in views.items():
            path = args.output / name
            if args.check and (not path.is_file() or path.read_text(encoding="utf-8") != content):
                raise ValueError(f"stale generated view: {path}")
            if not args.check:
                args.output.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(f"dissertation_views: {error}", file=sys.stderr)
        return 1
    print(f"OK: {len(model['nodes'])} structures, {len(model['metrics'])} metric references")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
