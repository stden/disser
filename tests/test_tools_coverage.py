"""High-coverage unit tests for standalone utilities in `tools/`."""

from __future__ import annotations

import json
import runpy
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from tools import (
    check_typst,
    dissertation_views,
    doc_stats,
    export_stats,
    pandoc_preprocess,
)

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# tools/doc_stats.py
# ---------------------------------------------------------------------------


def test_doc_stats_helpers_and_main(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    parts = tmp_path / "typst/parts"
    parts.mkdir(parents=True)
    for n in (1, 2, 3, 4):
        sub = parts / f"section{n}/01-intro.typ"
        sub.parent.mkdir(parents=True)
        sub.write_text(f"== Глава {n} раздел\nТекст https://example.org // коммент\n", encoding="utf-8")
        (parts / f"section{n}.typ").write_text(f'#include "section{n}/01-intro.typ"\n', encoding="utf-8")
    (parts / "introduction.typ").write_text("Введение текст\n", encoding="utf-8")
    (parts / "conclusion.typ").write_text("Заключение текст\n", encoding="utf-8")
    (parts / "bibliography.typ").write_text("+ Иванов А. Работа.\n", encoding="utf-8")

    assert "https://example.org" in doc_stats.strip_comments("https://example.org // drop")
    title, chars, words = doc_stats.part_stats(parts / "section1/01-intro.typ")
    assert title == "Глава 1 раздел"
    assert chars > 0 and words > 0
    assert doc_stats.part_stats(parts / "introduction.typ")[0] == "introduction"
    assert len(doc_stats.chapter_files(parts / "section1.typ")) == 1

    pdf = tmp_path / "build/disser.pdf"
    monkeypatch.setattr(doc_stats, "ROOT", tmp_path)
    monkeypatch.setattr(doc_stats, "PARTS", parts)
    monkeypatch.setattr(doc_stats, "PDF", pdf)
    assert doc_stats.pdf_pages() is None

    pdf.parent.mkdir(parents=True)
    pdf.write_bytes(b"%PDF-1.7 /Count 12 /Count 198")
    assert doc_stats.pdf_pages() == 198

    monkeypatch.setattr(sys, "argv", ["doc_stats", "--details"])
    doc_stats.main()
    out = capsys.readouterr().out
    assert "Глава 1:" in out
    assert "01-intro.typ" in out
    assert "PDF: 198 страниц" in out

    monkeypatch.setattr(sys, "argv", ["doc_stats"])
    pdf.unlink()
    doc_stats.main()
    out2 = capsys.readouterr().out
    assert "Всего:" in out2
    assert "PDF:" not in out2


# ---------------------------------------------------------------------------
# tools/export_stats.py
# ---------------------------------------------------------------------------


def test_export_stats_query_and_main(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    parts = tmp_path / "typst/parts"
    parts.mkdir(parents=True)
    (parts / "bibliography.typ").write_text("+ Первый источник.\n+ Второй источник.\n", encoding="utf-8")
    out_file = tmp_path / "typst/stats.json"

    monkeypatch.setattr(export_stats, "ROOT", tmp_path)
    monkeypatch.setattr(export_stats, "PARTS", parts)
    monkeypatch.setattr(export_stats, "ENTRY", tmp_path / "typst/disser.typ")
    monkeypatch.setattr(export_stats, "OUT", out_file)

    assert export_stats.count_sources() == 2

    ok_proc = subprocess.CompletedProcess([], 0, stdout='{"pages": 10, "figures": 2, "tables": 1}', stderr="")
    with patch.object(export_stats.subprocess, "run", return_value=ok_proc):
        assert export_stats.query_document() == {"pages": 10, "figures": 2, "tables": 1}
        export_stats.main()

    saved = json.loads(out_file.read_text(encoding="utf-8"))
    assert saved == {"figures": 2, "pages": 10, "sources": 2, "tables": 1}
    assert "OK:" in capsys.readouterr().out

    bad_proc = subprocess.CompletedProcess([], 1, stdout="", stderr="boom")
    with patch.object(export_stats.subprocess, "run", return_value=bad_proc), pytest.raises(SystemExit, match="boom"):
        export_stats.query_document()


# ---------------------------------------------------------------------------
# tools/dissertation_views.py
# ---------------------------------------------------------------------------


def _minimal_model() -> dict:
    return {
        "schema_version": 1,
        "scope": "Test scope",
        "mapping_note": "Note",
        "statuses": ["доказано", "измерено", "пилот", "предложено", "план"],
        "sources": {
            "doc": {"path": "doc.typ"},
            "data": {"path": "data.json"},
        },
        "nodes": [
            {
                "id": "proof.p1",
                "kind": "proposition",
                "title": "Prop 1",
                "status": "доказано",
                "assumptions": ["A1"],
                "source_refs": ["doc"],
                "anchor": "ANCHOR",
            },
            {
                "id": "study.s1",
                "kind": "study",
                "title": "Study 1",
                "status": "измерено",
                "execution": "completed",
                "source_refs": ["data"],
                "metric_refs": ["metric.m1"],
            },
            {
                "id": "study.plan",
                "kind": "study",
                "title": "Planned",
                "status": "план",
                "execution": "not_run",
                "source_refs": ["doc"],
            },
        ],
        "metrics": [
            {
                "id": "metric.m1",
                "title": "M1",
                "source_ref": "data",
                "study_ref": "study.s1",
                "pointer": "/items/0/a~1b~0c",
                "unit": "%",
            }
        ],
    }


def test_dissertation_views_pointers_and_sources(tmp_path: Path) -> None:
    (tmp_path / "doc.typ").write_text("ANCHOR\n", encoding="utf-8")
    (tmp_path / "data.json").write_text(json.dumps({"items": [{"a/b~c": 42}]}), encoding="utf-8")

    model = _minimal_model()
    texts = dissertation_views.read_sources(model, tmp_path)
    assert "ANCHOR" in texts["doc"]

    bad_abs = {"sources": {"x": {"path": "/etc/passwd"}}}
    with pytest.raises(ValueError, match="outside repository"):
        dissertation_views.read_sources(bad_abs, tmp_path)

    bad_rel = {"sources": {"x": {"path": "../secret.txt"}}}
    with pytest.raises(ValueError, match="outside repository"):
        dissertation_views.read_sources(bad_rel, tmp_path)

    missing = {"sources": {"x": {"path": "nope.typ"}}}
    with pytest.raises(ValueError, match="missing source"):
        dissertation_views.read_sources(missing, tmp_path)

    doc = {"items": [{"a/b~c": 42}], "scalar": 1}
    assert dissertation_views.resolve_pointer(doc, "") == doc
    assert dissertation_views.resolve_pointer(doc, "/items/0/a~1b~0c") == 42
    for ptr in ("no_slash", "/~2", "/items/01", "/items/99", "/missing", "/scalar/x"):
        with pytest.raises(ValueError, match="JSON Pointer"):
            dissertation_views.resolve_pointer(doc, ptr)


def test_dissertation_views_validation_errors(tmp_path: Path) -> None:
    (tmp_path / "doc.typ").write_text("ANCHOR\n", encoding="utf-8")
    (tmp_path / "data.json").write_text(json.dumps({"items": [{"a/b~c": 42}]}), encoding="utf-8")
    texts = dissertation_views.read_sources(_minimal_model(), tmp_path)

    with pytest.raises(ValueError, match="requires evidence status"):
        dissertation_views.validate_status({"id": "n", "kind": "method"})
    with pytest.raises(ValueError, match="unknown evidence status"):
        dissertation_views.validate_status({"id": "n", "kind": "other", "status": "bad"})
    with pytest.raises(ValueError, match="assumptions"):
        dissertation_views.validate_status({"id": "n", "kind": "lemma", "status": "доказано"})
    with pytest.raises(ValueError, match="formal proof"):
        dissertation_views.validate_status({"id": "n", "kind": "method", "status": "доказано"})
    with pytest.raises(ValueError, match="not_run study"):
        dissertation_views.validate_status({"id": "n", "kind": "study", "execution": "not_run", "status": "измерено"})
    with pytest.raises(ValueError, match="completed study"):
        dissertation_views.validate_status({"id": "n", "kind": "study", "execution": "completed", "status": "план"})

    with pytest.raises(ValueError, match="must be strings"):
        dissertation_views.validate_references({"id": "n", "node_refs": [1]}, {"n"}, {"doc"})
    with pytest.raises(ValueError, match="unknown reference"):
        dissertation_views.validate_references({"id": "n", "source_ref": "missing"}, {"n"}, {"doc"})

    for mutate, msg in [
        (lambda m: m.__setitem__("schema_version", 2), "schema_version"),
        (lambda m: m.__setitem__("statuses", ["план"]), "vocabulary"),
        (lambda m: m["nodes"].append(dict(m["nodes"][0])), "duplicate ID"),
        (lambda m: m["nodes"][0].__setitem__("id", "BAD-ID"), "invalid ID"),
        (lambda m: m["nodes"][0].__setitem__("title", ""), "missing title"),
        (lambda m: m["nodes"][0].__setitem__("source_refs", []), "source evidence"),
        (lambda m: m["nodes"][0].__setitem__("anchor", "MISSING"), "source anchor"),
        (lambda m: m["metrics"][0].__setitem__("study_ref", "study.plan"), "completed study"),
    ]:
        bad = _minimal_model()
        mutate(bad)
        with pytest.raises(ValueError, match=msg):
            dissertation_views.validate_model(bad, texts)

    bad_val = _minimal_model()
    bad_val["metrics"][0]["value"] = 1
    with pytest.raises(ValueError, match="must come from source"):
        dissertation_views.build_views(bad_val, tmp_path)


def test_dissertation_views_build_and_main(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "doc.typ").write_text("ANCHOR\n", encoding="utf-8")
    (tmp_path / "data.json").write_text(json.dumps({"items": [{"a/b~c": 42}]}), encoding="utf-8")
    model_path = tmp_path / "model.json"
    out_dir = tmp_path / "gen"
    model_path.write_text(json.dumps(_minimal_model(), ensure_ascii=False), encoding="utf-8")

    monkeypatch.setattr(sys, "argv", ["dissertation_views", "--root", str(tmp_path), "--model", str(model_path), "--output", str(out_dir)])
    assert dissertation_views.main() == 0
    assert (out_dir / "overview.md").is_file()
    assert (out_dir / "dissertation.json").is_file()
    assert "OK: 3 structures, 1 metric references" in capsys.readouterr().out

    monkeypatch.setattr(sys, "argv", ["dissertation_views", "--root", str(tmp_path), "--model", str(model_path), "--output", str(out_dir), "--check"])
    assert dissertation_views.main() == 0

    (out_dir / "overview.md").write_text("drifted", encoding="utf-8")
    assert dissertation_views.main() == 1
    assert "stale generated view" in capsys.readouterr().err

    # Also verify real dissertation model.json builds cleanly.
    real_model = json.loads((ROOT / "specs/dissertation/model.json").read_text(encoding="utf-8"))
    views = dissertation_views.build_views(real_model, ROOT)
    assert "overview.md" in views and "dissertation.json" in views


# ---------------------------------------------------------------------------
# tools/check_typst.py
# ---------------------------------------------------------------------------


def test_check_typst_rules(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert check_typst.typ_files()
    assert check_typst.autoref_files()

    p = Path("sample.typ")
    assert check_typst.check_latex_remnants(p, r"Текст \textbf{x} // \cite{a}")
    assert not check_typst.check_latex_remnants(p, "Чистый текст")
    assert check_typst.check_todo(p, "Здесь TODO исправить")
    assert check_typst.check_deprecated(p, "angle.l x angle.r")
    assert check_typst.check_dash(p, "Слово - слово")
    assert not check_typst.check_dash(p, "- пункт списка")
    assert check_typst.strip_inline_code('Текст #(fn(")")) и `CODE`') == "Текст   и  "

    counts = check_typst.abbreviation_counts("DSL DSL DSL A/B A-C foo.py", ["A/B", "A-C"])
    assert counts["DSL"] == 3 and "A/B" not in counts and "A-C" not in counts

    parts = tmp_path / "parts"
    parts.mkdir()
    monkeypatch.setattr(check_typst, "PARTS", parts)
    assert check_typst.check_abbreviations("DSL")[0][0] == "error"

    (parts / "abbreviations.typ").write_text("UNUSED — не используется\nUSED — используется\n", encoding="utf-8")
    abbr_findings = check_typst.check_abbreviations("USED XXX XXX XXX")
    assert any("UNUSED" in msg for _, msg in abbr_findings)
    assert any("XXX" in msg for _, msg in abbr_findings)

    entries = check_typst.parse_bib_entries("+ Бета.\n+ Альфа.\n+ Böhm.\n+ Alpha.\n+ Кириллица.\n")
    order_findings = check_typst.check_bib_order(entries)
    assert any(lvl == "error" for lvl, _ in order_findings)
    assert any(lvl == "warn" for lvl, _ in order_findings)

    mention_findings = check_typst.check_bib_mentions(["Иванов А.", "Smith J.", "А Б."], "Только Петров.")
    assert len(mention_findings) == 1 and "Иванов" in mention_findings[0][1]

    assert check_typst.check_bib_count("нет числа", ["a"])[0][0] == "warn"
    assert check_typst.check_bib_count("#metrics.stats.sources наименований", ["a"], None)[0][0] == "error"
    assert check_typst.check_bib_count("списка литературы (2 наименований)", ["a"])[0][0] == "error"
    assert check_typst.check_bib_count("списка литературы (1 наименование)", ["a"]) == []


def test_check_typst_main(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    parts = tmp_path / "typst/parts"
    parts.mkdir(parents=True)
    intro = parts / "introduction.typ"
    intro.write_text("списка литературы (1 наименование)\n", encoding="utf-8")
    bib = parts / "bibliography.typ"
    bib.write_text("+ Иванов И.\n", encoding="utf-8")
    abbr = parts / "abbreviations.typ"
    abbr.write_text("АББ — тест\n", encoding="utf-8")
    body = parts / "section1.typ"
    body.write_text("Иванов и АББ.\n", encoding="utf-8")

    monkeypatch.setattr(check_typst, "ROOT", tmp_path)
    monkeypatch.setattr(check_typst, "PARTS", parts)
    monkeypatch.setattr(check_typst, "typ_files", lambda: [intro, bib, abbr, body])
    monkeypatch.setattr(check_typst, "autoref_files", lambda: [])

    monkeypatch.setattr(sys, "argv", ["check_typst", "--strict"])
    assert check_typst.main() == 0
    assert "0 ошибок, 0 предупреждений" in capsys.readouterr().out

    body.write_text("Иванов и АББ - тест.\n", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["check_typst"])
    assert check_typst.main() == 0
    monkeypatch.setattr(sys, "argv", ["check_typst", "--strict"])
    assert check_typst.main() == 1

    bib.unlink()
    monkeypatch.setattr(check_typst, "typ_files", lambda: [intro, abbr, body])
    assert check_typst.main() == 1
    assert "нет файла bibliography.typ" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# tools/pandoc_preprocess.py
# ---------------------------------------------------------------------------


def test_pandoc_preprocess_transforms_and_segments(tmp_path: Path) -> None:
    assert pandoc_preprocess.unwrap_call("a table.header([x], (1, 2)), b", "table.header") == "a [x], (1, 2), b"
    assert pandoc_preprocess.drop_call_args("table.cell(colspan: 2)[ok]", "table.cell") == "[ok]"
    assert pandoc_preprocess.preprocess("chevron.l x chevron.r table.header([a], ) , table.cell(x: 1)[b]") == "⟨ x ⟩ [a],   [b]"

    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "leaf.typ").write_text("Лист\n", encoding="utf-8")
    main_file = tmp_path / "main.typ"
    main_file.write_text('До\n#include "sub/leaf.typ"\nПосле\n', encoding="utf-8")

    assert "Лист" in pandoc_preprocess.flatten(main_file)
    segs = pandoc_preprocess.segments(main_file, root=tmp_path)
    assert len(segs) == 3

    cyc = tmp_path / "cyc.typ"
    cyc.write_text('#include "cyc.typ"\n', encoding="utf-8")
    with pytest.raises(ValueError, match="Цикл"):
        pandoc_preprocess.segments(cyc, root=tmp_path)

    outside = tmp_path.parent / "outside.typ"
    with pytest.raises(ValueError, match="вне корня"):
        pandoc_preprocess.segments(outside, root=tmp_path)

    chunks = list(pandoc_preprocess.document_chunks("A $x + y$ B\n\n+ Первый\n+ Второй\n\n#table(a, b)"))
    assert len(chunks) >= 3


def test_pandoc_preprocess_build_docx_and_main(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    entry = tmp_path / "doc.typ"
    img_svg = tmp_path / "fig.svg"
    img_svg.write_text("<svg/>", encoding="utf-8")
    entry.write_text('+ Первый\n\n+ Второй\n\n#image("fig.svg")\n', encoding="utf-8")
    out = tmp_path / "out.docx"

    def fake_run(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        if cmd[0] == "convert":
            Path(cmd[-1]).write_bytes(b"PNG")
            return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
        if cmd[:3] == ["pandoc", "-f", "typst"]:
            payload = {
                "pandoc-api-version": [1, 23],
                "meta": {},
                "blocks": [{"t": "OrderedList", "c": [[1, {"t": "Decimal"}, {"t": "Period"}], [[[{"t": "Str", "c": "item"}]]]]}],
            }
            return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps(payload), stderr="")
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    with patch("subprocess.run", side_effect=fake_run):
        pandoc_preprocess.build_docx(entry, out, tmp_path, root=tmp_path, rewrite=lambda t: t)
    assert (tmp_path / "fig.png").is_file()

    # Missing image raises ValueError
    bad_entry = tmp_path / "bad.typ"
    bad_entry.write_text('#image("missing.png")\n', encoding="utf-8")
    with pytest.raises(ValueError, match="Недоступное изображение DOCX"):
        pandoc_preprocess.build_docx(bad_entry, out, tmp_path, root=tmp_path)

    # Pandoc non-zero returncode raises ValueError
    ok_entry = tmp_path / "ok.typ"
    ok_entry.write_text("Привет\n", encoding="utf-8")
    with patch("subprocess.run", return_value=subprocess.CompletedProcess([], 1, stdout="", stderr="err")), pytest.raises(ValueError, match="Pandoc:"):
        pandoc_preprocess.build_docx(ok_entry, out, tmp_path, root=tmp_path)

    # CLI branches
    flat_out = tmp_path / "flat.typ"
    monkeypatch.setattr(sys, "argv", ["pandoc_preprocess", "--flatten", str(ok_entry), str(flat_out)])
    pandoc_preprocess.main()
    assert flat_out.read_text(encoding="utf-8") == "Привет\n"

    dir_mode = tmp_path / "raw"
    dir_mode.mkdir()
    raw_file = dir_mode / "a.typ"
    raw_file.write_text("chevron.l a chevron.r", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["pandoc_preprocess", str(dir_mode)])
    pandoc_preprocess.main()
    assert raw_file.read_text(encoding="utf-8") == "⟨ a ⟩"

    with patch.object(pandoc_preprocess, "build_docx") as mock_build:
        monkeypatch.setattr(sys, "argv", ["pandoc_preprocess", "--docx", str(ok_entry), str(out), str(tmp_path)])
        pandoc_preprocess.main()
        mock_build.assert_called_once()


def test_tools_main_guards_100_percent(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for script in ("tools/check_typst.py", "tools/dissertation_views.py", "tools/doc_stats.py"):
        monkeypatch.setattr(sys, "argv", [script, "--help"])
        with pytest.raises(SystemExit):
            runpy.run_path(str(ROOT / script), run_name="__main__")

    with (
        patch("subprocess.run", return_value=subprocess.CompletedProcess([], 0, stdout='{"pages": 1, "figures": 0, "tables": 0}', stderr="")),
        patch.object(Path, "write_text"),
    ):
        monkeypatch.setattr(sys, "argv", ["export_stats.py"])
        runpy.run_path(str(ROOT / "tools/export_stats.py"), run_name="__main__")

    in_typ = tmp_path / "in.typ"
    out_typ = tmp_path / "out.typ"
    in_typ.write_text("Привет\n", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["pandoc_preprocess.py", "--flatten", str(in_typ), str(out_typ)])
    runpy.run_path(str(ROOT / "tools/pandoc_preprocess.py"), run_name="__main__")
    assert out_typ.read_text(encoding="utf-8") == "Привет\n"

    with patch("unittest.main") as umock:
        runpy.run_path(str(ROOT / "tools/test_check_typst.py"), run_name="__main__")
        umock.assert_called_once()
