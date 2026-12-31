"""Тесты генератора комплекта документов аспирантуры и защиты (100% покрытие)."""

from __future__ import annotations

import json
import runpy
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import pytest

from tools.thesis_dsl import dossier
from tools.thesis_dsl.passport import METADATA

ROOT = Path(__file__).resolve().parents[1]


def test_typst_escape_and_prose_cleaning() -> None:
    escaped = dossier.typst_escape(r"\#$@<>_*[]~;`a")
    assert escaped == r"\\\#\$\@\<\>\_\*\[\]\~\;\`a"

    sample = (
        "#import \"../lib.typ\": source-cite\n"
        "// Комментарий Typst\n"
        "#include \"sub.typ\"\n"
        "*Заголовок.* Модель $M = chevron.l L_D, L_P, L_S, Phi, Psi chevron.r$, "
        "$M$, $Phi$, $Psi$, $L_D$, $L_P$, $L_S$, число~#metric(\"total_runs\", digits: 0), "
        "ссылка https://example.org/a\n\n\n\nФинал."
    )
    cleaned_no_metrics = dossier.clean_typst_prose(sample)
    assert "#import" not in cleaned_no_metrics
    assert "Комментарий" not in cleaned_no_metrics
    assert "M = ⟨L_D, L_P, L_S, Φ, Ψ⟩" in cleaned_no_metrics
    assert "https://example.org/a" in cleaned_no_metrics

    cleaned_with_metrics = dossier.clean_typst_prose(sample, metrics={"total_runs": 264})
    assert "число 264" in cleaned_with_metrics

    assert dossier._typst_inline("Без кода") == "Без кода"
    inline = dossier._typst_inline("Файл `a_b.py`; дальше")
    assert "#text" in inline
    assert r"a\_b.py" in inline
    assert inline.endswith(r"\; дальше")


def test_blocks_markdown_and_typst_variants() -> None:
    empty_approval = dossier.ApprovalBlock()
    assert empty_approval.to_markdown() == ""
    assert "#grid(" in empty_approval.to_typst()

    full_approval = dossier.ApprovalBlock(
        left_lines=("Орг",),
        right_lines=("УТВЕРЖДАЮ", "Декан"),
    )
    assert "> **УТВЕРЖДАЮ**" in full_approval.to_markdown()
    assert "*УТВЕРЖДАЮ*" in full_approval.to_typst()

    para_plain = dossier.ParagraphBlock("Обычный текст")
    assert para_plain.to_markdown() == "Обычный текст"
    assert para_plain.to_typst() == "Обычный текст\n"

    para_centered_bold = dossier.ParagraphBlock("ЗАЯВЛЕНИЕ", bold=True, centered=True)
    assert para_centered_bold.to_markdown() == "**ЗАЯВЛЕНИЕ**"
    assert para_centered_bold.to_typst() == "#align(center)[*ЗАЯВЛЕНИЕ*]\n"

    table_auto = dossier.TableBlock(headers=("Колонка | А", "Колонка Б"), rows=(("1", "2"),))
    assert "Колонка \\| А" in table_auto.to_markdown()
    assert "columns: (1fr, 1fr)" in table_auto.to_typst()


def test_default_context_and_21_documents_consistency() -> None:
    ctx = dossier.build_dossier_context(ROOT)
    docs = dossier.build_dossier_documents(ctx)
    assert len(docs) == 21
    assert sum(doc.doc_id.startswith("A") for doc in docs) == 8
    assert sum(doc.doc_id.startswith("B") for doc in docs) == 11
    assert sum(doc.doc_id.startswith("C") for doc in docs) == 2

    for pkg in ctx.packages:
        assert 0 < len(pkg.abstract_text) <= 900
        assert f"Объём программы: {pkg.total_bytes} байт." in pkg.abstract_text

    bundle = dossier.render_expected_markdown_bundle(ctx, docs)
    assert len(bundle) == 23
    manifest = json.loads(bundle["manifest.json"])
    assert manifest["document_count"] == 21
    assert manifest["stats"] == ctx.metrics["stats"]
    assert ctx.bibliography_count == 250
    assert str(ctx.metrics["stats"]["pages"]) in bundle["A03-attestation-report.md"]
    assert str(ctx.bibliography_count) in bundle["A05-exam-referat-outline.md"]
    assert "В подготовке" in bundle["B05-publications-list-form.md"]
    assert "Информатика и автоматизация" in bundle["B05-publications-list-form.md"]
    assert "vak-publications-plan.md" in bundle["B05-publications-list-form.md"]

    sample_typ = docs[0].to_typst()
    assert sample_typ.startswith("#set page(")
    assert docs[0].to_typst_body(outlined=True).startswith("#heading(level: 1")


def test_config_overrides_and_metadata_fallback(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    custom_cfg = {
        "status": "ГОТОВО К ПОДАЧЕ",
        "preparation_date": "15.05.2027",
        "department": "кафедра алгоритмической математики",
        "faculty": "ФКТИ",
        "organization_full": "СПбГЭТУ ЛЭТИ",
        "organization_short": "ЛЭТИ",
        "organization_address": "Санкт-Петербург",
        "organization_website": "https://etu.ru",
        "branch_of_science": "технические науки",
        "udk": "004.4",
        "grnti": "50.41.25",
        "oecd": "1.02",
        "aspirantura": {
            "program_type": "ФГТ",
            "enrollment_order": "№ 123",
            "study_form": "очная",
            "study_period": "2023–2027",
            "department_head": "Иванов И.И.",
            "department_secretary": "Петров П.П.",
            "department_reviewers": ["Рецензент 1", "Рецензент 2"],
            "candidate_exams": {
                "history_and_philosophy_of_science": {"grade": "отлично", "date": "01.06.2024", "protocol": "П-1"},
                "foreign_language": {"grade": "отлично", "date": "15.06.2024", "protocol": "П-2"},
                "special_discipline_2_3_1": {"grade": "отлично", "date": "20.05.2026", "protocol": "П-3"},
            },
        },
        "council": {
            "code": "24.2.380.01",
            "organization": "СПбГЭТУ ЛЭТИ",
            "address": "ул. Проф. Попова, 5",
            "chair": "Председатель П.П.",
            "scientific_secretary": "Секретарь С.С.",
            "commission_members": ["Член 1", "Член 2", "Член 3"],
            "defense_date": "10.09.2027",
            "mailing_date": "01.08.2027",
        },
        "opponents": [
            {
                "name": "Оппонент Первый О.О.",
                "degree": "д-р техн. наук",
                "rank": "профессор",
                "position": "профессор",
                "organization": "Университет А",
            }
        ],
        "leading_organization": {"name": "ИСП РАН", "department": "отдел компиляторов"},
        "publications": {
            "vak": ["Статья ВАК № 1"],
            "scopus_wos": ["Статья Scopus № 1"],
            "conferences_and_other": ["Доклад на конференции"],
            "software_registrations": ["Свидетельство № 2027000001"],
        },
    }
    cfg_path = tmp_path / "custom_config.json"
    cfg_path.write_text(json.dumps(custom_cfg, ensure_ascii=False), encoding="utf-8")

    ctx = dossier.build_dossier_context(ROOT, config_path=cfg_path)
    docs_by_id = {doc.doc_id: doc.to_markdown() for doc in dossier.build_dossier_documents(ctx)}
    assert "24.2.380.01" in docs_by_id["B01"]
    assert "Оппонент Первый О.О." in docs_by_id["B07"]
    assert "ИСП РАН" in docs_by_id["B07"]
    assert "Член 1, Член 2, Член 3" in docs_by_id["B06"]
    assert "Рецензент 1, Рецензент 2" in docs_by_id["A07"]
    assert "Статья ВАК № 1" in docs_by_id["B05"]
    assert "Свидетельство № 2027000001" in docs_by_id["A03"]

    cfg_meta_fallback: dict[str, object] = {
        "council": {},
        "opponents": [],
        "leading_organization": {},
        "publications": {},
        "aspirantura": {},
    }
    fallback_path = tmp_path / "fallback.json"
    fallback_path.write_text(json.dumps(cfg_meta_fallback), encoding="utf-8")
    monkeypatch.setattr(dossier, "METADATA", replace(METADATA, opponents=("Внешний Оппонент М.М.",)))
    ctx_fb = dossier.build_dossier_context(ROOT, config_path=fallback_path)
    docs_fb = {doc.doc_id: doc.to_markdown() for doc in dossier.build_dossier_documents(ctx_fb)}
    assert "Внешний Оппонент М.М." in docs_fb["B07"]


def test_abstract_limit_check_errors_and_stale_cleanup(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="превышает лимит"):
        dossier.build_dossier_context(ROOT, max_abstract_chars=50)

    gen_dir = tmp_path / "generated"
    out_dir = tmp_path / "build"

    missing = dossier.generate_dossier(ROOT, generated_dir=gen_dir, build_dir=out_dir, check=True)
    assert missing["ok"] is False
    assert "Отсутствует каталог" in missing["mismatches"][0]

    res = dossier.generate_dossier(ROOT, generated_dir=gen_dir, build_dir=out_dir, markdown_only=True)
    assert res["ok"] is True
    assert res["artifacts"] == []

    # Повторный запуск удаляет устаревшие файлы и --check находит отсутствующие/изменённые/лишние.
    (gen_dir / "stale.md").write_text("stale", encoding="utf-8")
    bad_extra = dossier.generate_dossier(ROOT, generated_dir=gen_dir, build_dir=out_dir, check=True)
    assert any("Лишний файл" in msg for msg in bad_extra["mismatches"])

    dossier.generate_dossier(ROOT, generated_dir=gen_dir, build_dir=out_dir, markdown_only=True)
    assert not (gen_dir / "stale.md").exists()
    assert dossier.generate_dossier(ROOT, generated_dir=gen_dir, build_dir=out_dir, check=True)["ok"] is True

    target = gen_dir / "A01-individual-plan.md"
    target.write_text("modified", encoding="utf-8")
    assert any("не синхронизировано" in msg for msg in dossier.generate_dossier(ROOT, generated_dir=gen_dir, build_dir=out_dir, check=True)["mismatches"])

    target.unlink()
    assert any("Отсутствует файл" in msg for msg in dossier.generate_dossier(ROOT, generated_dir=gen_dir, build_dir=out_dir, check=True)["mismatches"])


def test_full_compilation_and_cli_paths(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    gen_dir = tmp_path / "generated"
    out_dir = tmp_path / "build"

    result = dossier.generate_dossier(ROOT, generated_dir=gen_dir, build_dir=out_dir, markdown_only=False)
    assert result["ok"] is True
    # 21 PDF + 21 DOCX + 1 master PDF + 1 master DOCX = 44
    assert len(result["artifacts"]) == 44

    master_pdf = out_dir / "aspirantura-and-defense-pack.pdf"
    master_docx = out_dir / "aspirantura-and-defense-pack.docx"
    assert master_pdf.read_bytes().startswith(b"%PDF-")
    assert master_docx.read_bytes().startswith(b"PK\x03\x04")

    with patch.object(
        dossier.subprocess,
        "run",
        return_value=subprocess.CompletedProcess(["typst"], 1, stdout="", stderr="compile error"),
    ):
        with pytest.raises(RuntimeError, match="compile error"):
            dossier._run_tool(["typst"], out_dir)

    assert dossier.main(["--check", "--root", str(ROOT)]) == 0
    assert dossier.main(["--root", str(ROOT), "--markdown-only", "--output-dir", str(out_dir)]) == 0

    with patch.object(
        dossier,
        "generate_dossier",
        return_value={"mode": "check", "documents": 21, "mismatches": ["mismatch"], "ok": False},
    ):
        assert dossier.main(["--check", "--root", str(ROOT)]) == 1

    monkeypatch.setattr(sys, "argv", ["tools.thesis_dsl.dossier", "--check", "--root", str(ROOT)])
    with pytest.raises(SystemExit) as exc:
        runpy.run_module("tools.thesis_dsl.dossier", run_name="__main__")
    assert exc.value.code == 0
