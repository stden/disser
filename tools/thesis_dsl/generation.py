"""Детерминированные проекции Python-данных; запись ограничена явным списком."""

from dataclasses import asdict, fields, replace
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile

from .education import COMPETENCY_ROWS, NUMERIC_FINDINGS, SOURCES
from .citations import render_bibliography, render_citation_helpers
from .loyalty import BASE_RULE, UPDATED_RULE, bonus, boundary_rows
from .metrics import load_metrics
from .passport import METADATA, PASSPORT
from .traces import load_trace_graph
from .taxonomy import render_taxonomy


GENERATED_HEADER = "// Автоматически порождено tools.thesis_dsl; изменяется Python-источник.\n"
RULES_PATH = "tools/thesis_dsl/rules_dsl.py"


def _json(value):
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def _typst_string(value):
    return json.dumps(value, ensure_ascii=False)


def flatten_metrics(metrics: dict) -> dict:
    """Числовые листья с точными ключами JSON; для rate/ci добавлены проценты."""
    flat = {}
    pending = [("", metrics)]
    while pending:
        prefix, value = pending.pop()
        if type(value) in (int, float):
            flat[prefix] = value
            continue
        if isinstance(value, list):
            pending.extend((f"{prefix}.{index}", item) for index, item in enumerate(value))
            continue
        if not isinstance(value, dict):
            continue
        for key, item in value.items():
            path = f"{prefix}.{key}" if prefix else key
            pending.append((path, item))
            if key == "rate" and type(item) in (int, float):
                flat[path + "_pct"] = item * 100
            if key == "ci" and isinstance(item, list):
                flat.update({f"{path}_pct.{index}": bound * 100 for index, bound in enumerate(item)})
    return dict(sorted(flat.items()))


def _passport_blocks():
    passport = PASSPORT
    tasks = "".join("+ " + item.text + "\n" for item in passport.tasks)
    return {
        "goal-tasks": passport.goal_prefix + passport.goal.text + passport.goal_suffix + "\n\n" + tasks,
        "tasks": tasks,
        "novelty": passport.novelty_heading + "\n" + "".join("+ " + item.text + "\n" for item in passport.novelty),
        "positions": passport.positions_heading + "\n" + "".join("+ " + item.text + "\n" for item in passport.positions),
    }


def render_metadata():
    lines = [GENERATED_HEADER.rstrip(), "// title остаётся строкой для scripts/build_docx.sh.", "#let meta = ("]
    for field in fields(METADATA):
        value = getattr(METADATA, field.name)
        if value is None:
            source = "none"
        elif field.name in ("organization", "organization_loc"):
            source = "[" + value + "]"
        elif isinstance(value, tuple):
            source = "(" + "".join(_typst_string(item) + "," for item in value) + ")"
        else:
            source = _typst_string(value)
        lines.append(f"  {field.name.replace('_', '-')}: {source},")
    return "\n".join([*lines, ")", ""])


def _loyalty_table(rule):
    rows = boundary_rows(rule)
    mutant = replace(rule, threshold=rule.threshold - 1)
    cells = ['[Сумма покупки]', '[Строгое условие >]', '[Мутация ≥]']
    cells.extend(f"[{row.amount}], [{row.expected}], [{bonus(row.amount, mutant)}]" for row in rows)
    return GENERATED_HEADER + '#table(columns: (1fr, 1fr, 1fr), inset: 5pt,\n  ' + ",\n  ".join(cells) + ",\n)\n"


METRICS_TYPST = '''#let metrics = json("metrics.json")
#let metric-values = json("metric-values.json")
#let metric(key, digits: none) = {
  let value = metric-values.at(key)
  if digits != none { value = calc.round(value, digits: digits) }
  str(value).replace(".", ",")
}
#let p-value(key) = {
  let p = metric-values.at(key)
  if p > 0 and p < 0.001 {
    let exponent = calc.floor(calc.log(p, base: 10))
    let mantissa = calc.round(p / calc.pow(10, exponent), digits: 2)
    [#str(mantissa).replace(".", ",") $times 10^#exponent$]
  } else { metric(key, digits: 3) }
}
'''


def _education_projection():
    values = {item.key: item.value for item in NUMERIC_FINDINGS}
    references = {source.key: ", ".join(author.split()[-1] for author in source.authors[:2])
                  + f", {source.year}" for source in SOURCES}
    cells = ["Традиционный акцент", "Риск использования ИИ", "Новая компетенция", "Поддержка моделью"]
    for row in COMPETENCY_ROWS:
        source_text = "; ".join(references[key] for key in row.source_keys)
        cells.extend((row.traditional_focus, row.ai_risk, row.new_competency,
                      row.model_support + " (" + source_text + ")"))
    table = ",\n    ".join("[" + "#text(" + _typst_string(cell) + ")]" for cell in cells)
    source = GENERATED_HEADER + '''#let education-values = json("education-values.json")
#let education-metric(key) = str(education-values.at(key)).replace(".", ",")
#let education-competency-table() = [
  #set text(size: 11pt)
  #show figure: set block(breakable: true)
  #figure(table(
  columns: (1fr, 1fr, 1.3fr, 1.5fr), inset: 4pt,
    ''' + table + ',\n), kind: table, caption: [Сдвиг акцентов подготовки программиста при использовании ИИ]) <tab:education-competencies>\n]\n'
    return source, values


def _write_text(stage, relative, text):
    path = stage / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def generate_outputs(root: Path, output_dir: Path, *, figures=True, slides=False) -> tuple[str, ...]:
    """Собрать проекции в отдельном корне; активные рукописи не изменяются."""
    root, stage = Path(root), Path(output_dir)
    metrics = load_metrics(root)
    education_source, education_values = _education_projection()
    outputs = {
        "typst/metadata.typ": render_metadata(),
        "typst/parts/bibliography.typ": render_bibliography(),
        "generated/citations.typ": render_citation_helpers(),
        "generated/metrics.json": _json(metrics),
        "generated/metric-values.json": _json(flatten_metrics(metrics)),
        "generated/metrics.typ": GENERATED_HEADER + METRICS_TYPST,
        "generated/education.typ": education_source,
        "generated/taxonomy.typ": render_taxonomy(),
        "generated/education-values.json": _json(education_values),
        "generated/education-sources.json": _json([asdict(source) for source in SOURCES]),
        "generated/trace-graph.json": _json(asdict(load_trace_graph(root))),
        "generated/loyalty.typ": _loyalty_table(BASE_RULE),
        "generated/loyalty-updated.typ": _loyalty_table(UPDATED_RULE),
        "generated/loyalty-values.json": _json({"base": asdict(BASE_RULE), "updated": asdict(UPDATED_RULE)}),
        "generated/loyalty-parameters.typ": GENERATED_HEADER + '#let loyalty-values = json("loyalty-values.json")\n#let base-rule = loyalty-values.base\n#let updated-rule = loyalty-values.updated\n',
    }
    for name, block in _passport_blocks().items():
        metadata = '(thesis_dsl: "passport", block: ' + _typst_string(name) + ', text: ' + _typst_string(block) + ')'
        begin = '(thesis_dsl: "passport-boundary", block: ' + _typst_string(name) + ', edge: "begin")'
        outputs[f"generated/passport/{name}.typ"] = GENERATED_HEADER + "#metadata(" + begin + ")\n" + block + "\n#metadata(" + metadata + ")\n"
    for relative, text in outputs.items():
        _write_text(stage, relative, text)
    if figures:
        from .illustrations import render_illustrations
        render_illustrations(root, stage / "generated/figures")
    if slides:
        subprocess.run([sys.executable, str(root / "presentation/build.py"),
                        "--output-dir", str(stage / "presentation")], check=True, cwd=root, stdout=sys.stderr)
    return tuple(sorted(path.relative_to(stage).as_posix() for path in stage.rglob("*") if path.is_file()))


def managed_path(relative):
    path = PurePosixPath(relative)
    if path.is_absolute() or ".." in path.parts:
        return False
    if relative in {"typst/metadata.typ", "typst/parts/bibliography.typ"} or relative.startswith("generated/"):
        return True
    if relative.startswith(("presentation/assets/", "presentation/slides/")):
        return path.suffix in (".svg", ".png")
    return relative in {"presentation/disser-presentation.typ", "presentation/disser-presentation.pdf",
                        "presentation/preview.png", "presentation/verification.json"}


def apply_outputs(root: Path, stage: Path, paths) -> None:
    paths = tuple(paths)
    for relative in paths:
        if not managed_path(relative):
            raise ValueError(f"Запись вне списка проекций: {relative}")
        destination = Path(root) / relative
        chain = [destination, *destination.parents]
        if any(path.is_symlink() for path in chain if path != Path(root).parent):
            raise ValueError(f"Символьная ссылка в пути проекции: {relative}")
        if not destination.resolve().is_relative_to(Path(root).resolve()):
            raise ValueError(f"Символьная ссылка выводит за корень: {relative}")
    for relative in paths:
        destination = Path(root) / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        # Замена записи каталога не меняет inode другого hardlink на этот файл.
        with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
            temporary = Path(stream.name)
            with (Path(stage) / relative).open("rb") as source:
                shutil.copyfileobj(source, stream)
        try:
            os.replace(temporary, destination)
        finally:
            temporary.unlink(missing_ok=True)


def create_manifest(root, stage, paths, protected=None):
    return {
        "schema_version": 1,
        "files": {relative: hashlib.sha256((Path(stage)/relative).read_bytes()).hexdigest() for relative in sorted(paths)},
        "protected": protected if protected is not None else {
            RULES_PATH: hashlib.sha256((Path(root)/RULES_PATH).read_bytes()).hexdigest()},
    }
