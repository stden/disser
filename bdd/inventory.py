"""Реестр математических записей и связей с BDD-сценариями."""

import argparse
import ast
from dataclasses import asdict
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


TOKEN = re.compile(r'//[^\n]*|/\*|"|`+|\\.|\$')
QUOTED = re.compile(r'"(?:\\.|[^"\\])*"')
ROOT = Path(__file__).resolve().parents[1]
ENTRIES = ("typst/disser.typ", "typst/autoref.typ")
MODES = {"reference_model", "existing_implementation", "saved_data", "source_contract"}


def block_comment_end(text, start):
    depth, position = 1, start + 2
    while depth:
        match = re.search(r"/\*|\*/", text[position:])
        if match is None:
            raise ValueError("Незакрытый комментарий")
        depth += 1 if match[0] == "/*" else -1
        position += match.end()
    return position


def lexical_tokens(text):
    position = 0
    while match := TOKEN.search(text, position):
        start, token, end = match.start(), match[0], match.end()
        kind = "special"
        if token.startswith("//"):
            kind = "comment"
        elif token == "/*":
            kind, end = "comment", block_comment_end(text, start)
        elif token == '"':
            quoted = QUOTED.match(text, start)
            if quoted is None:
                raise ValueError("Незакрытая строка")
            kind, end = "string", quoted.end()
        elif token.startswith("`"):
            closing = text.find(token, end)
            if closing < 0:
                raise ValueError("Незакрытый пример кода")
            kind, end = "raw", closing + len(token)
        yield kind, start, end
        position = end


def math_spans(text):
    result, opening = [], None
    for kind, start, end in lexical_tokens(text):
        if kind != "special" or text[start:end] != "$":
            continue
        if opening is None:
            opening = start
            continue
        expression = " ".join(text[opening + 1:start].split())
        result.append({"expression": expression, "line": text.count("\n", 0, opening) + 1})
        opening = None
    if opening is not None:
        raise ValueError("Незакрытая формула")
    return result


def visible_source(text):
    characters = list(text)
    for kind, start, end in lexical_tokens(text):
        if kind not in {"comment", "raw"}:
            continue
        characters[start:end] = ["\n" if char == "\n" else " " for char in text[start:end]]
    return "".join(characters)


def document_sources(root, entries=ENTRIES):
    root = Path(root).resolve()
    visited, active = set(), set()

    def visit(path):
        path = path.resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f"Недоступный исходник: {path}")
        if path in active:
            raise ValueError(f"Цикл включений: {path}")
        if path in visited:
            return
        active.add(path)
        if path.suffix != ".typ":
            active.remove(path)
            visited.add(path)
            return
        source = path.read_text(encoding="utf-8")
        for kind, relative in literal_references(source):
            if relative.startswith("@"):
                continue
            target = root / relative.lstrip("/") if relative.startswith("/") else path.parent / relative
            if kind in {"include", "import", "json", "csv", "read"}:
                visit(target)
                continue
            asset = target.resolve()
            if not asset.is_relative_to(root) or not asset.is_file():
                raise ValueError(f"Недоступный рисунок: {asset}")
            for dependency in illustration_sources(asset, root):
                visit(dependency)
        active.remove(path)
        visited.add(path)

    for entry in entries:
        visit(root / entry)
    return sorted(visited)


def literal_references(text):
    """Литеральные зависимости вне строк, примеров и комментариев."""
    tokens = list(lexical_tokens(text))
    masked = list(text)
    for kind, start, end in tokens:
        if kind in {"string", "comment", "raw"}:
            masked[start:end] = ["\n" if character == "\n" else " " for character in text[start:end]]
    masked = "".join(masked)
    for kind, start, end in tokens:
        if kind != "string":
            continue
        match = re.search(r'\b(include|import)\s*$|\b(image|json|csv|read)\s*\(\s*$', masked[:start])
        if match:
            yield match[1] or match[2], json.loads(text[start:end])


def illustration_sources(asset, root):
    generated = root / "generated/figures"
    if not asset.is_relative_to(generated):
        return (asset.with_suffix(".typ"),)
    from tools.thesis_dsl.illustrations_data import ILLUSTRATIONS, PROFILES
    names = {item.name for item in ILLUSTRATIONS}
    if asset.stem not in names or asset.parent.name not in {profile.name for profile in PROFILES}:
        raise ValueError(f"Рисунок не зарегистрирован в Python: {asset}")
    return (root / "tools/thesis_dsl/illustrations_data.py", root / "tools/thesis_dsl/illustrations.py")


def source_items(path, root):
    text = path.read_text(encoding="utf-8")
    source = path.relative_to(root).as_posix()
    items = [{"kind": "source", "source": source, "line": 1, "expression": source}]
    if path.suffix != ".typ":
        return items
    items.extend({"kind": "math", "source": source, **item} for item in math_spans(text))
    for start, end in markup_strings(text):
        for item in math_spans(json.loads(text[start:end])):
            items.append({"kind": "math", "source": source,
                          "line": text.count("\n", 0, start) + item["line"],
                          "expression": item["expression"]})
    for kind, start, end in lexical_tokens(text):
        if kind == "raw" and text[start:].startswith("```"):
            items.append({"kind": "algorithm", "source": source,
                          "line": text.count("\n", 0, start) + 1,
                          "expression": " ".join(text[start:end].split())})
    for item in list(items):
        if item["kind"] == "math" and contains_math_macro(item["expression"]):
            family = "metric" if source == "generated/metrics.typ" else "loyalty" if re.search(r'(?:base|updated)-rule\.', item["expression"]) else "unassigned"
            items.append({**item, "kind": "dynamic_contract", "family": family})
    return items


def contains_math_macro(expression):
    return bool(re.search(r'(?<!\\)#', QUOTED.sub("", expression)))


def illustration_items(root):
    """Данные активных Python-проекций, отдельно от формул в тексте Typst."""
    from tools.thesis_dsl.illustrations import build_registry
    from tools.thesis_dsl.illustrations_data import Chart, Diagram

    names = set()
    for path in document_sources(root):
        if path.suffix != ".typ":
            continue
        for kind, relative in literal_references(path.read_text(encoding="utf-8")):
            if kind == "image" and "generated/figures/" in relative:
                names.add(Path(relative).stem)
    source = "tools/thesis_dsl/illustrations_data.py"
    tree = ast.parse((root / source).read_text(encoding="utf-8"))
    lines = {node.args[0].value: node.lineno for node in ast.walk(tree)
             if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
             and node.func.id in {"Diagram", "Chart"} and node.args
             and isinstance(node.args[0], ast.Constant)}
    result = []
    for item in build_registry(root):
        if item.name not in names:
            continue
        signature = hashlib.sha256(json.dumps(asdict(item), ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        base = {"source": source, "line": lines[item.name], "illustration": item.name}
        result.append({**base, "kind": "graphic_contract", "expression": f"{item.name}: {item.title}", "signature": signature})
        labels = []
        if isinstance(item, Diagram):
            labels.extend((node.id, value) for layer in item.layers for node in layer.nodes for value in (node.title, node.text))
            labels.extend((f"{edge.source}→{edge.target}", edge.label) for edge in item.edges)
        elif isinstance(item, Chart):
            labels.extend((panel.title, value) for panel in item.panels for row in panel.rows for value in (row.label, row.annotation))
        for field, label in labels:
            if re.search(r'[Α-ω∀∃∩∪⊆⊨≤≥]|\b(?:L|G|M|T|Amb)_', label):
                result.append({**base, "kind": "graphic_math", "field": field, "expression": label})
    return result


def markup_strings(text):
    """Строки eval в markup-режиме; переменные требуют консервативного охвата."""
    tokens = list(lexical_tokens(text))
    masked = list(text)
    for kind, start, end in tokens:
        if kind in {"string", "comment", "raw"}:
            masked[start:end] = " " * (end - start)
    masked = "".join(masked)
    selected = set()
    strings = [(start, end) for kind, start, end in tokens if kind == "string" and "$" in text[start:end]]
    for match in re.finditer(r'\beval\s*\(', masked):
        depth, closing = 1, match.end()
        while closing < len(masked) and depth:
            depth += (masked[closing] == "(") - (masked[closing] == ")")
            closing += 1
        call = text[match.end():closing]
        if not re.search(r'\bmode\s*:\s*"markup"', call):
            continue
        first = match.end() + len(call) - len(call.lstrip())
        if text[first:first+1] == '"':
            selected.update((start, end) for start, end in strings if start == first)
        else:
            selected.update(strings)
    return sorted(selected)


def collect_items(root=ROOT):
    root = Path(root).resolve()
    items = [item for path in document_sources(root) for item in source_items(path, root)]
    items.extend(illustration_items(root))
    model = json.loads((root / "specs/dissertation/model.json").read_text(encoding="utf-8"))
    for node in model["nodes"]:
        source = model["sources"][node["source_refs"][0]]["path"]
        items.append({"kind": "contract", "source": source, "line": 1,
                      "expression": node["title"], "contract_id": node["id"]})
    counts = Counter()
    for item in items:
        key = (item["kind"], item["source"], item["expression"])
        counts[key] += 1
        encoded = json.dumps([*key, counts[key]], ensure_ascii=False).encode()
        item["id"] = item["kind"] + ":" + hashlib.sha256(encoded).hexdigest()[:16]
    return items


def scenario_tags(root=ROOT):
    from behave.parser import parse_file

    tags = set()
    for path in sorted((Path(root) / "features").glob("*.feature")):
        feature = parse_file(str(path), language="ru")
        for scenario in feature.walk_scenarios():
            if not set(scenario.effective_tags) & {"skip", "wip"}:
                tags.update(scenario.effective_tags)
    return tags


def coverage_errors(items, records, tags):
    errors = []
    current = {item["id"]: item for item in items}
    saved = {record["id"]: record for record in records}
    if len(saved) != len(records):
        errors.append("Повтор идентификатора в карте покрытия")
    for item_id in current.keys() - saved.keys():
        errors.append(f"Новый элемент без проверки: {item_id}")
    for item_id in saved.keys() - current.keys():
        errors.append(f"Устаревший элемент: {item_id}")
    for item_id in current.keys() & saved.keys():
        record, item = saved[item_id], current[item_id]
        if any(record.get(key) != value for key, value in item.items()):
            errors.append(f"Изменён исходник или положение элемента: {item_id}")
        if not record.get("scenarios") or not record.get("reason"):
            errors.append(f"Не назначена содержательная проверка: {item_id}")
        for tag in record.get("scenarios", []):
            if tag not in tags:
                errors.append(f"Отсутствующий сценарий: {item_id} → {tag}")
        if record.get("mode") not in MODES:
            errors.append(f"Неизвестный вид проверки: {item_id}")
    return sorted(errors)


def check_coverage(root=ROOT):
    root = Path(root)
    records = json.loads((root / "bdd/coverage.json").read_text(encoding="utf-8"))
    return coverage_errors(collect_items(root), records, scenario_tags(root))


def coverage_report(records):
    counts = Counter(item["kind"] for item in records)
    lines = ["# Карта BDD-покрытия диссертации", "",
             "Каждая запись связывает исходное выражение или контракт со сценариями.",
             "Конечные примеры не заменяют математическое доказательство; документальный контракт не воспроизводит внешнее исследование.", "",
             "Состав: " + ", ".join(f"{kind}: {count}" for kind, count in sorted(counts.items())), "",
             "| Источник | Вид | Выражение | Сценарии | Проверка |", "|---|---|---|---|---|"]
    for item in records:
        expression = item["expression"].replace("|", "\\|").replace("\n", " ")
        scenarios = ", ".join("@" + name for name in item.get("scenarios", []))
        lines.append(f"| {item['source']}:{item['line']} | {item['kind']} | {expression} | {scenarios} | {item.get('mode', 'не назначена')} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--update", action="store_true", help="обновить реестр, оставив новые элементы без проверки")
    args = parser.parse_args()
    path = ROOT / "bdd/coverage.json"
    if args.update:
        old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        saved = {item["id"]: item for item in old}
        records = [{**saved.get(item["id"], {}), **item} for item in collect_items()]
        path.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (ROOT / "bdd/coverage-report.md").write_text(coverage_report(records), encoding="utf-8")
    errors = check_coverage()
    for error in errors:
        print(error)
    if not errors:
        print("Карта покрытия актуальна; все элементы имеют действующие сценарии")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
