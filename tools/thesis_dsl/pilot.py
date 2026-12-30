"""Замороженный снимок масштаба пилота; статический учёт не равен запуску.

Источники прочитаны 14.11.2026 в /srv/VKR_Elizabeth_Kash без исполнения
кода проекта. Содержимое .mcp.json и других настроек доступа не читалось.
Для новой сверки используйте verify_snapshot(path); сборка документов
использует только сохранённый PILOT и не зависит от внешнего репозитория.
"""

import ast
import hashlib
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PilotMetric:
    key: str
    label: str
    count: int
    source_paths: tuple[str, ...]
    source_sha256: str
    method: str
    limitation: str


@dataclass(frozen=True)
class PilotSnapshot:
    checked_on: str
    source_root: str
    source_commit: str
    metrics: tuple[PilotMetric, ...]
    limitations: tuple[str, ...]

    def metric(self, key: str) -> PilotMetric:
        return next(metric for metric in self.metrics if metric.key == key)


SCENARIO_HEADER = re.compile(
    r"^\s*(?:Сценарий|Структура сценария|Сценарий-образец|"
    r"Scenario|Scenario Outline|Scenario Template)\s*:", re.MULTILINE
)


def count_scenario_definitions(source: str) -> int:
    """Считать описания сценариев, не разворачивая таблицы Examples."""
    return len(SCENARIO_HEADER.findall(source))


def count_mcp_tools(source: str) -> int:
    """Считать явные декораторы mcp.tool, не импортируя сервер."""
    count = 0
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for decorator in node.decorator_list:
            function = decorator.func if isinstance(decorator, ast.Call) else decorator
            if (isinstance(function, ast.Attribute)
                    and isinstance(function.value, ast.Name)
                    and function.value.id == "mcp" and function.attr == "tool"):
                count += 1
    return count


def source_digest(root: Path, paths: tuple[str, ...]) -> str:
    """SHA-256 упорядоченного манифеста: путь, NUL, SHA-256 содержимого."""
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.encode("utf-8") + b"\0")
        digest.update(hashlib.sha256((root / path).read_bytes()).digest())
    return digest.hexdigest()


def verify_snapshot(root: Path) -> tuple[str, ...]:
    """Вернуть ключи изменённых источников; файлы пилота не изменяются."""
    changed = []
    for metric in PILOT.metrics:
        try:
            actual = source_digest(root, metric.source_paths)
        except FileNotFoundError:
            changed.append(metric.key)
            continue
        if actual != metric.source_sha256:
            changed.append(metric.key)
    return tuple(changed)


# Значения, пути и контрольные суммы зафиксированы адресной сверкой.
PILOT = PilotSnapshot(
    checked_on="2026-11-14",
    source_root="/srv/VKR_Elizabeth_Kash",
    source_commit="10e4fb0a6dd779cf58034dbce84801f2bae478a1",
    metrics=(
        PilotMetric(
            key='specifications', label='спецификации', count=49,
            source_paths=(
                'docs/specs/README.md',
                'docs/specs/app-modules-codespeak.md',
                'docs/specs/architecture-roadmap.md',
                'docs/specs/architecture.md',
                'docs/specs/canonical-economic-values.md',
                'docs/specs/ci-image-builds.md',
                'docs/specs/data-formats-codespeak.md',
                'docs/specs/data-requirements.md',
                'docs/specs/data-sources.md',
                'docs/specs/db-schema.md',
                'docs/specs/dotnet-demidov-rules.md',
                'docs/specs/dotnet-strict-review-rules.md',
                'docs/specs/dsl-implementation.md',
                'docs/specs/economic-calculation.md',
                'docs/specs/economic-semantic-llm-checks.md',
                'docs/specs/etalon-canon.md',
                'docs/specs/etalon-xlsx-cells.md',
                'docs/specs/feedback-to-lint.md',
                'docs/specs/file-structure.md',
                'docs/specs/further-simplification-ideas.md',
                'docs/specs/gibdd-api.md',
                'docs/specs/gibdd-fetch-via-ru-proxy.md',
                'docs/specs/gsheet-formulas-logic.md',
                'docs/specs/gsheets-sync.md',
                'docs/specs/kiss-dry.md',
                'docs/specs/linters-codespeak.md',
                'docs/specs/linters-rule-map.md',
                'docs/specs/llm-review-verification.md',
                'docs/specs/llm-wiki.md',
                'docs/specs/normocontrol-reference.md',
                'docs/specs/normocontrol.md',
                'docs/specs/performance-profile-2026.md',
                'docs/specs/presentation-editing.md',
                'docs/specs/presentation.md',
                'docs/specs/pythonic-refactoring.md',
                'docs/specs/quality-security.md',
                'docs/specs/rag-roadmap.md',
                'docs/specs/requirements-catalog.md',
                'docs/specs/rust-build-perf.md',
                'docs/specs/rust-coding.md',
                'docs/specs/spec-driven.md',
                'docs/specs/typ2docx-emission.md',
                'docs/specs/typ2docx.md',
                'docs/specs/typst-diagrams.md',
                'docs/specs/typst2docx-maintenance.md',
                'docs/specs/typst2docx.md',
                'docs/specs/vkr-docx-validation.md',
                'docs/specs/vkr-structure.md',
                'docs/specs/vkr-text.md',
            ),
            source_sha256='94a7ecc6ca7c2b61102cbc812d58394de48a92ac7e47eca68e10cb7bd6d9d33b',
            method='Число файлов Markdown в docs/specs; README включён.',
            limitation='Число файлов не оценивает полноту и качество спецификаций.',
        ),
        PilotMetric(
            key='skills', label='навыки агента', count=31,
            source_paths=(
                'skills/architecture-layers/SKILL.md',
                'skills/check-economic-justification/SKILL.md',
                'skills/check-gitlab-job/SKILL.md',
                'skills/check-moscow-pdd-data/SKILL.md',
                'skills/check-pdd-site/SKILL.md',
                'skills/check-vkr-docx-normocontrol/SKILL.md',
                'skills/ci-mr-speedup-playbook/SKILL.md',
                'skills/compile-vkr-docx/SKILL.md',
                'skills/create-skill/SKILL.md',
                'skills/docs-sync-check/SKILL.md',
                'skills/docx/SKILL.md',
                'skills/dry-dsl-refactor/SKILL.md',
                'skills/economic-calculation-rules/SKILL.md',
                'skills/economic-justification/SKILL.md',
                'skills/enforce-spec-on-commit/SKILL.md',
                'skills/fix-gitlab-pipeline/SKILL.md',
                'skills/git-commit-push/SKILL.md',
                'skills/gitlab-pipeline-inspect/SKILL.md',
                'skills/google-sheet-editor/SKILL.md',
                'skills/lint-pre-commit/SKILL.md',
                'skills/normocontrol/SKILL.md',
                'skills/python-complexity-review/SKILL.md',
                'skills/rag-search/SKILL.md',
                'skills/spec-driven-data/SKILL.md',
                'skills/spec-rule-introduction/SKILL.md',
                'skills/speedup-build-ci-image/SKILL.md',
                'skills/test-docx-render-libreoffice/SKILL.md',
                'skills/triage-gitlab-pipeline/SKILL.md',
                'skills/update-behave-shard-weights/SKILL.md',
                'skills/vkr-progress-report/SKILL.md',
                'skills/web-designer/SKILL.md',
            ),
            source_sha256='979c0707eee97ae39f50596f8c5384bdc8f249ba82e716371950715c36b8281d',
            method='Число канонических SKILL.md, один каталог — один навык.',
            limitation='Наличие инструкции не доказывает успешность выполнения навыка.',
        ),
        PilotMetric(
            key='diagrams_svg', label='векторные схемы', count=8,
            source_paths=(
                'images/schemes/fig_arch.svg',
                'images/schemes/fig_calc_algorithm.svg',
                'images/schemes/fig_cost_structure.svg',
                'images/schemes/fig_data_flow.svg',
                'images/schemes/fig_db_schema.svg',
                'images/schemes/fig_er.svg',
                'images/schemes/fig_factors.svg',
                'images/schemes/fig_indicators.svg',
            ),
            source_sha256='f65f220a8e11d532a9f808d13b42f53723a0531bdc5cce22361f70a4381f763c',
            method='Число SVG в images/schemes; одноимённые PNG не удваивают счёт.',
            limitation='Это каталог из 8 SVG; число 15 диаграмм не подтверждено.',
        ),
        PilotMetric(
            key='mcp_tools', label='операции MCP', count=12,
            source_paths=(
                'app/mcp_server.py',
            ),
            source_sha256='3398db05879978ae9ef908e9a4283c7697d4855b94d30e8bc58c4c0108527cf2',
            method='Число явных декораторов mcp.tool по AST без импорта сервера.',
            limitation='Реализация и сценарии присутствуют; корректность и доступность запуском не проверены.',
        ),
        PilotMetric(
            key='scenario_definitions', label='описания сценариев Behave', count=1127,
            source_paths=(
                'tests/agent_instructions.feature',
                'tests/arch.feature',
                'tests/architecture_compliance.feature',
                'tests/architecture_linter.feature',
                'tests/build_fast_path.feature',
                'tests/chart_specs.feature',
                'tests/charts.feature',
                'tests/ci_pipeline.feature',
                'tests/codespeak.feature',
                'tests/comment_style.feature',
                'tests/compute_stats.feature',
                'tests/config.feature',
                'tests/config_filenames.feature',
                'tests/coverage_edges.feature',
                'tests/coverage_gap.feature',
                'tests/coverage_gap_src.feature',
                'tests/data_contracts_elizaryev_sync.feature',
                'tests/dockerfile_cargo_stubs_sync.feature',
                'tests/docx_calculations.feature',
                'tests/docx_calculations_rs.feature',
                'tests/docx_edit.feature',
                'tests/docx_edit_mcp.feature',
                'tests/docx_linter.feature',
                'tests/docx_to_images.feature',
                'tests/dotnet_demidov_linter.feature',
                'tests/dotnet_pre_defense_review.feature',
                'tests/dotnet_pre_defense_review_v2.feature',
                'tests/dotnet_reference_docx.feature',
                'tests/dotnet_soft_strict.feature',
                'tests/dump_econ_xlsx.feature',
                'tests/economic_chapter.feature',
                'tests/economic_contradictions.feature',
                'tests/economic_type2_indicators.feature',
                'tests/elizaryev.feature',
                'tests/elizaryev_xlsx_source.feature',
                'tests/etalon_xlsx.feature',
                'tests/excel_workbook.feature',
                'tests/external_validation.feature',
                'tests/extraction.feature',
                'tests/feature_flags.feature',
                'tests/feature_flags_ui.feature',
                'tests/file_structure.feature',
                'tests/final_docx_name.feature',
                'tests/forecast.feature',
                'tests/formatting.feature',
                'tests/gibdd/all_regions.feature',
                'tests/gibdd/data.feature',
                'tests/gibdd/loaders.feature',
                'tests/gibdd/moscow.feature',
                'tests/gibdd/regions.feature',
                'tests/linter_rule_catalog.feature',
                'tests/linter_unit.feature',
                'tests/local_rag.feature',
                'tests/mcp_server.feature',
                'tests/money_excel_consistency.feature',
                'tests/money_excel_freshness.feature',
                'tests/money_excel_structure.feature',
                'tests/money_excel_typ_full.feature',
                'tests/money_excel_typ_link.feature',
                'tests/money_yml_canonical.feature',
                'tests/normocontrol/normocontrol_appendices_structure.feature',
                'tests/normocontrol/normocontrol_economic_chapter.feature',
                'tests/normocontrol/normocontrol_figures_tables.feature',
                'tests/normocontrol/normocontrol_fonts.feature',
                'tests/normocontrol/normocontrol_formulas_sources.feature',
                'tests/normocontrol/normocontrol_headings.feature',
                'tests/normocontrol/normocontrol_landscape_page.feature',
                'tests/normocontrol/normocontrol_lists.feature',
                'tests/normocontrol/normocontrol_page.feature',
                'tests/normocontrol/normocontrol_table_compat.feature',
                'tests/normocontrol.feature',
                'tests/numeric_consistency.feature',
                'tests/pages.feature',
                'tests/pptx_edit.feature',
                'tests/presentation_infographics.feature',
                'tests/python_syntax.feature',
                'tests/report.feature',
                'tests/rosstat.feature',
                'tests/ruff_config.feature',
                'tests/rust_toolchain_lint.feature',
                'tests/self_improve.feature',
                'tests/source_links.feature',
                'tests/spec_regen.feature',
                'tests/streamlit_best_practices.feature',
                'tests/structure/vkr_structure.feature',
                'tests/typst2docx_parser.feature',
                'tests/ui_designer.feature',
                'tests/ui_pdd.feature',
                'tests/ui_states.feature',
                'tests/ui_карта.feature',
                'tests/ui_обзор.feature',
                'tests/ui_регионы.feature',
                'tests/vkr_lint_rs.feature',
                'tests/vkr_structure.feature',
                'tests/vkr_structure_dsl.feature',
                'tests/vkr_соответствие.feature',
                'tests/wiki.feature',
                'tests/wiki_rag.feature',
                'tests/wrap_typ_lines.feature',
            ),
            source_sha256='f459679fdf452a3566fe4750cdc74a6e4a87c25cc5cb98babe122a610131710d',
            method='Число заголовков Сценарий и Структура сценария: 1100 + 27; 99 feature-файлов.',
            limitation='Статические определения; таблицы примеров не развёрнуты; успешность прохождения не проверена.',
        ),
        PilotMetric(
            key='normocontrol', label='исходник автоматического нормоконтроля', count=1,
            source_paths=(
                'tools/lint/normocontrol.py',
            ),
            source_sha256='eaec72ba8b6ca5c489d8aed953954967a1bc400a6dc45def52546a033cd5b759',
            method='Наличие исходника автоматического нормоконтроля.',
            limitation='Наличие исходника не доказывает полноты норм и успешного исполнения.',
        ),
    ),
    limitations=(
        "Один учебный проект; нет контролируемой оценки ускорения и снижения дефектов.",
        "Число сценариев описывает статически найденные определения, а не их успешное прохождение.",
        "Таблицы примеров Scenario Outline не развёрнуты в отдельные исполнения.",
        "Подтверждены 8 SVG в images/schemes; заявленные 15 диаграмм не подтверждены единым каталогом.",
        "Наличие нормоконтроля подтверждено исходником, его успешное исполнение здесь не проверялось.",
        "Публичная доступность и права распространения исходного пилота не установлены.",
    ),
)
