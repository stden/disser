"""Проверки документальных контрактов и существующих средств сборки."""

import json
import re
import subprocess
import tempfile
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from math import floor, log10
from pathlib import Path

from bdd.inventory import (
    contains_math_macro,
    document_sources,
    lexical_tokens,
    source_items,
    visible_source,
)

LANGUAGE_PARTS = {"абстрактный синтаксис", "конкретный синтаксис", "семантика", "ограничения"}


def language_complete(parts):
    return LANGUAGE_PARTS <= set(parts)


def read_model(root):
    return json.loads((Path(root) / "specs/dissertation/model.json").read_text(encoding="utf-8"))


def shared_intro(root):
    sources = []
    for relative in ("typst/parts/introduction.typ", "typst/autoref/general.typ"):
        path = Path(root) / relative
        text = visible_source(path.read_text(encoding="utf-8"))
        includes = re.findall(r'#include\s+"([^"]+)"', text)
        sources.append({(path.parent / name).resolve() for name in includes if "/intro/" in "/" + name})
    return sources


def command_result(root, arguments):
    return subprocess.run(arguments, cwd=root, capture_output=True, text=True, check=False, timeout=120)


def document_statistics(root):
    from tools.thesis_dsl.citations import BIBLIOGRAPHY, validate_citation_metadata
    from tools.thesis_dsl.layout import bibliography_entries, query_document
    root = Path(root)
    stats = json.loads((root / "typst/stats.json").read_text(encoding="utf-8"))
    layout = query_document(root, "typst/disser.typ")
    errors = validate_citation_metadata(BIBLIOGRAPHY, layout["metadata"])
    if errors:
        raise ValueError("\n".join(errors))
    rendered = {"pages": layout["pages"], "figures": sum(item["kind"] == "image" for item in layout["figures"]),
                "tables": sum(item["kind"] == "table" for item in layout["figures"])}
    sources = len(bibliography_entries(layout))
    return stats, rendered, sources


def projection_errors(root):
    from tools.thesis_dsl.generation import generate_outputs
    from tools.thesis_dsl.rules_dsl import evaluate
    with tempfile.TemporaryDirectory(prefix="bdd-projection-") as directory:
        stage = Path(directory)
        paths = generate_outputs(root, stage, figures=False)
        expected = {name: (stage / name).read_bytes() for name in paths}
        return evaluate({"root": root, "expected": expected}, selected=["projection-drift"])


def rendered_math_count(root):
    result = command_result(root, ["typst", "eval", "query(math.equation).len()", "--root", str(root), "--in", "typst/disser.typ"])
    if result.returncode:
        raise ValueError(result.stderr)
    return int(result.stdout)


def expected_math_count(root):
    """Нижняя граница вхождений из источников, не число фактического рендера."""
    return math_render_audit(root)["expected_occurrences"]


def _math_key(body):
    return json.dumps(body, ensure_ascii=False, sort_keys=True)


def _math_oracles(expressions):
    expressions = list(dict.fromkeys(expressions))
    source = "\n".join(f"#metadata((index: {index}, body: [${expression}$]))" for index, expression in enumerate(expressions))
    result = subprocess.run(["typst", "eval", "--in", "-", "query(metadata).map(e=>e.value)"],
                            input=source, capture_output=True, text=True, timeout=120, check=False)
    if result.returncode:
        raise ValueError("Не удалось независимо разобрать математический эталон: " + result.stderr)
    return {expressions[item["index"]]: _math_key(item["body"]["body"]) for item in json.loads(result.stdout)}


def _loyalty_expression(expression):
    from tools.thesis_dsl.loyalty import BASE_RULE, UPDATED_RULE
    rules = {"base-rule": BASE_RULE, "updated-rule": UPDATED_RULE}
    resolved = re.sub(r'#\(\s*(base-rule|updated-rule)\.threshold\s*\+\s*1\s*\)',
                      lambda match: f"#({rules[match[1]].threshold + 1})", expression)
    resolved = re.sub(r'#(base-rule|updated-rule)\.(threshold|base_rate|high_rate|denominator)\b',
                      lambda match: f"#({getattr(rules[match[1]], match[2])})", resolved)
    if resolved == expression or "#" in re.sub(r'#\(-?\d+\)', "", resolved):
        raise ValueError(f"Не назначен динамический математический контракт: {expression}")
    return resolved


def literal_call_arguments(text, function):
    """Литеральные аргументы вызова вне комментариев и примеров кода."""
    text = visible_source(text)
    for kind, start, end in lexical_tokens(text):
        if kind == "string" and re.search(r'\b' + re.escape(function) + r'\s*\(\s*$', text[:start]):
            yield json.loads(text[start:end])


def _metric_math(root, paths):
    from tools.thesis_dsl.generation import flatten_metrics
    from tools.thesis_dsl.metrics import load_metrics
    values = flatten_metrics(load_metrics(root))
    result = []
    for path in paths:
        if path.suffix != ".typ":
            continue
        text = path.read_text(encoding="utf-8")
        keys = list(literal_call_arguments(text, "p-value"))
        calls = len(re.findall(r'#p-value\s*\(', visible_source(text)))
        if calls != len(keys):
            raise ValueError(f"Не назначен динамический контракт аргумента p-value: {path}")
        for key in keys:
            if key not in values:
                raise ValueError(f"Неизвестная метрика p-value: {key}")
            value = values[key]
            expression = f"times 10^#({floor(log10(value))})" if 0 < value < .001 else None
            result.append({"source": str(path.relative_to(root)), "family": "metric", "key": key,
                           "value": value, "resolved": expression,
                           "reason": "степень и мантисса из исходных метрик" if expression else "текстовая ветвь p-value, проверяемая отдельным оракулом"})
    return result


def _metric_helper_errors(root, contracts):
    lines = ['#import "/generated/metrics.typ": p-value']
    for contract in {item["key"]: item for item in contracts}.values():
        value = contract["value"]
        if 0 < value < .001:
            exponent = floor(log10(value))
            number = Decimal(str(value / 10 ** exponent)).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
            expected = format(number.normalize(), "f").replace(".", ",") + f" $times 10^#({exponent})$"
        else:
            number = Decimal(str(value)).quantize(Decimal(".001"), rounding=ROUND_HALF_UP)
            expected = format(number.normalize(), "f").replace(".", ",")
        key = json.dumps(contract["key"])
        lines.append(f'#metadata((key: {key}, actual: [#p-value({key})], expected: [{expected}]))')
    result = subprocess.run(["typst", "eval", "--root", str(root), "--in", "-", "query(metadata).map(e=>e.value)"],
                            input="\n".join(lines), cwd=root, text=True, capture_output=True, timeout=120)
    if result.returncode:
        raise ValueError(result.stderr)
    return [item["key"] for item in json.loads(result.stdout) if item["actual"] != item["expected"]]


def math_render_audit(root, entry="typst/disser.typ"):
    """Сравнить исходные математические тела с независимым запросом рендера.

    Повторные включения могут увеличить фактическую кратность. Поэтому
    проверяется нижняя граница каждого нормализованного тела, а не равенство
    двух несопоставимых счётчиков. Все #подстановки имеют явный контракт.
    """
    root = Path(root).resolve()
    paths = document_sources(root, (entry,))
    authored = [item for path in paths for item in source_items(path, root) if item["kind"] == "math"]
    expected, dynamic = [], []
    metric_template = False
    for item in authored:
        expression = item["expression"]
        if not contains_math_macro(expression):
            expected.append(expression)
        elif item["source"] == "generated/metrics.typ" and expression == "times 10^#exponent":
            metric_template = True
        else:
            resolved = _loyalty_expression(expression)
            dynamic.append({**item, "family": "loyalty", "resolved": resolved})
            expected.append(resolved)
    helper_errors = []
    if metric_template:
        metrics = _metric_math(root, paths)
        dynamic.extend(metrics)
        expected.extend(item["resolved"] for item in metrics if item["resolved"] is not None)
        helper_errors = _metric_helper_errors(root, metrics)
    oracles = _math_oracles(expected)
    result = command_result(root, ["typst", "eval", "query(math.equation)", "--root", str(root), "--in", entry])
    if result.returncode:
        raise ValueError(result.stderr)
    actual = json.loads(result.stdout)
    required = Counter(oracles[expression] for expression in expected)
    rendered = Counter(_math_key(item["body"]) for item in actual)
    missing = [{"expressions": sorted(expression for expression, key in oracles.items() if key == body), "count": count}
               for body, count in (required - rendered).items()]
    return {"authored_occurrences": len(authored), "rendered_occurrences": len(actual),
            "expected_occurrences": len(expected), "checked_bodies": len(required),
            "missing": missing, "dynamic_contracts": dynamic, "helper_errors": helper_errors}
