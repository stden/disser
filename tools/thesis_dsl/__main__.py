"""Единый конвейер: Python-источники → проекции → независимые проверки."""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from dataclasses import asdict
from pathlib import Path

from .citations import BIBLIOGRAPHY, validate_citation_metadata
from .generation import (
    _json,
    _passport_blocks,
    apply_outputs,
    create_manifest,
    generate_outputs,
)
from .layout import (
    bibliography_entries,
    content_text,
    query_document,
    render_figure_pages,
    visible_passport,
)
from .rules_dsl import Violation, evaluate

ENTRIES = {"dissertation": "typst/disser.typ", "abstract": "typst/autoref.typ"}
NUMERIC_SOURCES = {"typst/parts/section4/04-evaluation.typ", "typst/autoref/content.typ", "typst/parts/conclusion.typ"}


def _source_texts(root):
    paths = [*root.glob("typst/parts/**/*.typ"), *root.glob("typst/autoref/**/*.typ")]
    excluded = {"bibliography.typ", "abbreviations.typ"}
    return {path.relative_to(root).as_posix(): path.read_text(encoding="utf-8")
            for path in sorted(paths) if path.name not in excluded}


def _geometry(root):
    reports = []
    for path in sorted(root.glob("generated/figures/*/geometry.json")):
        report = json.loads(path.read_text(encoding="utf-8"))
        report["_directory"] = str(path.parent)
        reports.append(report)
    return reports


def _abbreviations(root, pdf, layout):
    from tools.check_typst import (
        ABBREV_WHITELIST,
        abbreviation_counts,
        parse_abbreviations,
    )
    declared = set(parse_abbreviations((root / "typst/parts/abbreviations.typ").read_text()))
    starts = [item["page"] for item in layout.get("headings", ())
              if "СПИСОК ЛИТЕРАТУРЫ" in content_text(item.get("body"))]
    command = ["pdftotext", "-nopgbrk"]
    if starts:
        command.extend(["-l", str(min(starts)-1)])
    result = subprocess.run([*command, str(pdf), "-"], text=True, capture_output=True, check=True)
    corpus = result.stdout
    for heading in layout.get("headings", ()):
        title = content_text(heading.get("body"))
        if title.isupper():
            pattern = r"\s+".join(map(re.escape, title.split()))
            corpus = re.sub(pattern, " ", corpus)
    counts = abbreviation_counts(corpus, declared)
    # Poppler соединяет L с нижним индексом D/P/S в текстовых слоях схем.
    notation = {"LD", "LP", "LS"}
    return tuple(sorted(token for token, count in counts.items()
                        if count >= 3 and token not in declared | ABBREV_WHITELIST | notation))


def _bibliography_audit(layout, texts):
    metadata = [item for item in layout.get("metadata", ()) if isinstance(item, dict)]
    calls = [item for item in metadata if item.get("thesis_dsl") == "citation"]
    cited = {identifier for item in calls for identifier in item["ids"]}
    return {"method": "typed_compiled_metadata",
            "entries": len(bibliography_entries(layout)), "catalogue_entries": len(BIBLIOGRAPHY),
            "citation_calls": len(calls), "cited_entries": len(cited),
            "errors": list(validate_citation_metadata(BIBLIOGRAPHY, metadata)),
            "limitation": "Содержательная привязка проверена редакционно; наличие ссылки не доказывает истинности внешнего исследования."}


def _document_context(root, target, temporary):
    texts = _source_texts(root)
    context = {"texts": texts, "numeric_sources": NUMERIC_SOURCES, "layouts": {},
               "figure_pages": [], "passport_blocks": _passport_blocks(), "require_passport": True,
               "visible_passport": {}}
    extra = []
    targets = ENTRIES if target == "all" else {target: ENTRIES[target]} if target in ENTRIES else {}
    if not targets:
        context["texts"] = {}
        return context, extra
    for name, entry in targets.items():
        try:
            snapshot = query_document(root, entry)
            context["layouts"][name] = snapshot
            context["visible_passport"][name] = visible_passport(
                root, entry, _passport_blocks(), temporary / name / "passport")
            context["figure_pages"].extend(render_figure_pages(root, entry, snapshot, temporary / name))
        except (ValueError, OSError) as error:
            extra.append(Violation("typst-layout", entry, "Не выполнена структурная проверка Typst", str(error)))
    if "dissertation" in context["layouts"]:
        context["bibliography_audit"] = _bibliography_audit(context["layouts"]["dissertation"], texts)
        stats = json.loads((root / "typst/stats.json").read_text(encoding="utf-8"))
        context["document_stats"] = stats
        context["bibliography_counts"] = [(stats["sources"], context["bibliography_audit"]["entries"])]
    if context["layouts"]:
        try:
            name = "dissertation" if "dissertation" in context["layouts"] else next(iter(context["layouts"]))
            context["missing_abbreviations"] = _abbreviations(
                root, temporary / name / "passport/actual.pdf", context["layouts"][name])
        except (ValueError, OSError) as error:
            extra.append(Violation("typst-layout", "abbreviations", "Не выполнена проверка сокращений", str(error)))
    return context, extra


def _manifest_path(target):
    return "generated/manifest.json" if target == "all" else f"generated/manifest-{target}.json"


def _read_manifest(root, relative):
    path = root / relative
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def _report(context, violations, paths, mode, target):
    return {
        "mode": mode, "target": target, "managed_files": len(paths),
        "violations": [asdict(violation) for violation in violations],
        "violation_count": len(violations),
        "pages": {target: layout["pages"] for target, layout in context.get("layouts", {}).items()},
        "figure_pages_rendered": len(context.get("figure_pages", ())),
        "geometry": {"computed": "SVG layout bounds against declared padding",
                     "heuristic": "PNG background bounding box with ImageMagick fuzz 3%; not a proof of text readability"},
        "bibliography": context.get("bibliography_audit"),
        "limits": "Проверяются зарегистрированные ограничения; полнота знаний и отсутствие всех потенциальных ошибок не доказаны. Область записи — протокол, не ОС-песочница.",
    }


def run(root, target, apply=False, accept_rules=False):
    root = Path(root).resolve()
    relative_manifest = _manifest_path(target)
    previous = _read_manifest(root, relative_manifest)
    with tempfile.TemporaryDirectory(prefix="thesis-dsl-") as temporary:
        temporary = Path(temporary)
        stage = temporary / "projection"
        print("Python-данные → изолированные проекции", file=sys.stderr, flush=True)
        paths = generate_outputs(root, stage, slides=target in ("all", "slides"))
        protected = None if accept_rules or not previous else previous.get("protected", {})
        manifest = create_manifest(root, stage, paths, protected)
        manifest_path = stage / relative_manifest
        manifest_path.write_text(_json(manifest), encoding="utf-8")
        paths = (*paths, relative_manifest)
        expected = {relative: (stage/relative).read_bytes() for relative in paths}
        context = {"root": root, "manifest": previous, "expected": expected, "require_manifest": True}
        if apply:
            protected_log = evaluate(context, selected=["protected-rules"]) if previous and not accept_rules else ()
            if protected_log:
                return _report(context, protected_log, paths, "apply", target)
            apply_outputs(root, stage, paths)
            context["manifest"] = manifest
        context["geometry"] = _geometry(root)
        context["model_nodes"] = json.loads((root/"specs/dissertation/model.json").read_text(encoding="utf-8"))["nodes"]
        print("Структура Typst, страницы с рисунками и зарегистрированные правила", file=sys.stderr, flush=True)
        document_context, extra = _document_context(root, target, temporary / "pages")
        context.update(document_context)
        violations = (*evaluate(context), *extra)
        return _report(context, violations, paths, "apply" if apply else "check", target)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--apply", action="store_true", help="записать только перечисленные проекции и проверить")
    action.add_argument("--check", action="store_true", help="проверить без записи активных проекций")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--target", choices=("all", "dissertation", "abstract", "slides"), default="all")
    parser.add_argument("--accept-rules", action="store_true", help="отдельно зафиксировать намеренное обновление исходника правил; только с --apply")
    args = parser.parse_args(argv)
    if args.accept_rules and not args.apply:
        parser.error("--accept-rules допустим только с --apply")
    try:
        report = run(args.root, args.target, args.apply, args.accept_rules)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        report = {"violation_count": 1, "violations": [asdict(Violation("pipeline", "thesis_dsl", "Конвейер не завершился", str(error)))]}
    print(_json(report), end="")
    return int(bool(report["violation_count"]))


if __name__ == "__main__":
    raise SystemExit(main())
