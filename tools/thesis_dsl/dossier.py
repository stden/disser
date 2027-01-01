"""Автоматическая генерация комплекта бумаг для аспирантуры и защиты диссертации.

Единый источник правды: паспорт и метаданные диссертации (`passport.py`),
пересчитываемые показатели эксперимента, верификации и пилота (`metrics.py`),
библиография (`citations.py`), общие разделы введения (`typst/parts/intro/`),
живые байтовые размеры и SHA-256 исходников ПО, а также редактируемый файл
реквизитов (`defense_materials/dossier_config.json`).

Недостающие на момент подготовки реквизиты совета, приказов, оппонентов,
публикаций и личных сведений соискателя не выдумываются и отображаются в виде
аккуратных бланковых полей для заполнения перед подачей.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .citations import BIBLIOGRAPHY
from .education import COMPETENCY_ROWS
from .metrics import load_metrics
from .passport import METADATA, PASSPORT
from .pilot import PILOT

BLANK = "«__________»"
DEFAULT_MAX_ABSTRACT_CHARS = 900

DOSSIER_TYPST_PREAMBLE = """#set page(
  paper: "a4",
  margin: (left: 2.5cm, right: 1.5cm, top: 2cm, bottom: 2cm),
  numbering: "1",
)
#set text(
  font: ("Times New Roman", "Liberation Serif", "DejaVu Serif"),
  size: 11.5pt,
  lang: "ru",
  hyphenate: false,
)
#set par(justify: true, leading: 0.62em, spacing: 0.68em)
#show table: set par(justify: false)
"""

TYPST_ESCAPE_RE = re.compile(r"([\\#$@<>_`*\[\]~;])")
TYPST_COMMENT_RE = re.compile(r"(?<![:\\])//.*")

ROSPATENT_PACKAGES: tuple[dict[str, Any], ...] = (
    {
        "slug": "adsl-k",
        "title": "ADSL-K — программа проверки и исполнения аналитических расчётов по ДТП",
        "purpose": (
            "Программа предназначена для исследовательской аналитики "
            "дорожно-транспортных происшествий и трансляции компактного текстового ПОЯ."
        ),
        "functions": (
            "Проверяет и исполняет декларативные JSON-программы и компактный текстовый "
            "синтаксис ПОЯ над таблицами происшествий и населения. Поддерживает фильтрацию, "
            "группировку, соединение, вычисляемые столбцы, оконные функции и отбор столбцов. "
            "Преобразует предметные конструкции показателей, множеств, порогов, долей "
            "и изменений в базовые операции; выполняет двустороннюю трансляцию AST ↔ текст."
        ),
        "environment": "Python 3.12+; внешние библиотеки: pandas, NumPy",
        "draft_app": "defense_materials/applications/01-adsl-k.md",
        "draft_abstract": "defense_materials/abstracts/01-adsl-k.txt",
        "files": (
            "experiment/adsl_k.py",
            "experiment/adsl.py",
            "experiment/adsl_check.py",
            "experiment/adsl_run.py",
            "experiment/adsl_k_text.py",
        ),
    },
    {
        "slug": "regen-from-spec",
        "title": "regen_from_spec — программа детерминированной генерации проекций по спецификации",
        "purpose": (
            "Программа предназначена для поддержания согласованности текстовых, табличных, "
            "метрических и графических артефактов с единой декларативной моделью."
        ),
        "functions": (
            "Порождает детерминированные проекции метаданных, паспорта исследования, "
            "библиографии, числовых метрик, трассировочного графа и таблиц в изоляции, "
            "проверяет неизменность защищённых правил и контролирует список управляемых "
            "путей перед обновлением целевых артефактов."
        ),
        "environment": "Python 3.12+; Typst 0.15.1",
        "draft_app": "defense_materials/applications/02-regen-from-spec.md",
        "draft_abstract": "defense_materials/abstracts/02-regen-from-spec.txt",
        "files": (
            "tools/thesis_dsl/generation.py",
            "tools/thesis_dsl/passport.py",
            "tools/thesis_dsl/models.py",
            "tools/thesis_dsl/build.py",
        ),
    },
    {
        "slug": "normocontrol",
        "title": "normocontrol — программа автоматизированной проверки согласованности и норм Typst",
        "purpose": (
            "Программа предназначена для автоматизированного выявления структурных, "
            "ссылочных, терминологических и статистических расхождений в научной документации."
        ),
        "functions": (
            "Проверяет исходники Typst и скомпилированный PDF на отсутствие остатков LaTeX, "
            "полноту списка сокращений, алфавитный порядок и взаимное покрытие библиографии, "
            "типизированные перекрёстные ссылки на рисунки и таблицы, геометрические границы "
            "схем и согласованность сводных статистик и DOCX-проекций."
        ),
        "environment": "Python 3.12+; Typst 0.15.1, Pandoc, Poppler, ImageMagick",
        "draft_app": "defense_materials/applications/03-normocontrol.md",
        "draft_abstract": "defense_materials/abstracts/03-normocontrol.txt",
        "files": (
            "tools/check_typst.py",
            "tools/thesis_dsl/layout.py",
            "tools/thesis_dsl/docx.py",
            "tools/metrics_report.py",
        ),
    },
)


def typst_escape(text: str) -> str:
    """Экранировать служебные символы разметки Typst в произвольной строке."""
    return TYPST_ESCAPE_RE.sub(r"\\\1", text)


def clean_typst_prose(text: str, metrics: dict[str, Any] | None = None) -> str:
    """Преобразовать текст из `typst/parts/intro/*.typ` и паспорта в чистую прозу."""
    lines: list[str] = []
    for raw_line in text.splitlines():
        no_comment = TYPST_COMMENT_RE.sub("", raw_line).rstrip()
        stripped = no_comment.strip()
        if stripped.startswith(("#import ", "#include ")):
            continue
        lines.append(no_comment)
    cleaned = "\n".join(lines)
    if metrics is not None:
        cleaned = cleaned.replace(
            '#metric("total_runs", digits: 0)',
            str(metrics["total_runs"]),
        )
    replacements = (
        ("$M = chevron.l L_D, L_P, L_S, Phi, Psi chevron.r$", "M = ⟨L_D, L_P, L_S, Φ, Ψ⟩"),
        ("$M$", "M"),
        ("$Phi$", "Φ"),
        ("$Psi$", "Ψ"),
        ("$L_D$", "L_D"),
        ("$L_P$", "L_P"),
        ("$L_S$", "L_S"),
        ("~", " "),
    )
    for src, dst in replacements:
        cleaned = cleaned.replace(src, dst)
    cleaned = re.sub(r"\*([^*]+)\*", r"\1", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def _md_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ").strip()


INLINE_CODE_RE = re.compile(r"`([^`]+)`")


def _typst_inline(line: str) -> str:
    """Преобразовать инлайн-код в `...` и экранировать остальной текст Typst."""
    parts: list[str] = []
    pos = 0
    for match in INLINE_CODE_RE.finditer(line):
        if match.start() > pos:
            parts.append(typst_escape(line[pos:match.start()]))
        code = typst_escape(match.group(1))
        parts.append(f'#text(font: ("DejaVu Sans Mono", "Liberation Mono"), size: 9.5pt)[{code}]')
        pos = match.end()
    if pos < len(line):
        parts.append(typst_escape(line[pos:]))
    return "".join(parts)


def _typst_text(text: str) -> str:
    """Отформатировать многострочный текст для блока разметки Typst."""
    return " \\\n".join(_typst_inline(part) for part in text.split("\n"))


@dataclass(frozen=True)
class ApprovalBlock:
    """Блок грифа «УТВЕРЖДАЮ»."""

    left_lines: tuple[str, ...] = ()
    right_lines: tuple[str, ...] = ()

    def to_markdown(self) -> str:
        parts = []
        if self.left_lines:
            parts.append("\n".join(f"> {line}" for line in self.left_lines))
        if self.right_lines:
            parts.append("\n".join(f"> **{line}**" if i == 0 else f"> {line}" for i, line in enumerate(self.right_lines)))
        return "\n\n".join(parts)

    def to_typst(self) -> str:
        left = " \\\n".join(typst_escape(line) for line in self.left_lines) if self.left_lines else ""
        right_parts = [
            f"*{typst_escape(line)}*" if i == 0 else typst_escape(line)
            for i, line in enumerate(self.right_lines)
        ]
        right = " \\\n".join(right_parts) if right_parts else ""
        return (
            "#block[\n"
            "  #set par(justify: false)\n"
            "  #grid(\n"
            "    columns: (1fr, 1fr),\n"
            "    gutter: 12pt,\n"
            f"    [#text(size: 10pt)[{left}]],\n"
            f"    [#align(right)[#text(size: 10pt)[{right}]]],\n"
            "  )\n"
            "]\n"
        )


@dataclass(frozen=True)
class AddresseeBlock:
    """Блок адресата заявления (правый верхний угол)."""

    lines: tuple[str, ...]

    def to_markdown(self) -> str:
        return "\n".join(f"> {line}" for line in self.lines)

    def to_typst(self) -> str:
        body = " \\\n".join(typst_escape(line) for line in self.lines)
        return (
            "#align(right)[\n"
            "  #block(width: 62%)[\n"
            "    #set align(left)\n"
            f"    #text(size: 10.5pt)[{body}]\n"
            "  ]\n"
            "]\n"
        )


@dataclass(frozen=True)
class HeadingBlock:
    """Заголовок раздела внутри документа."""

    text: str
    level: int = 2

    def to_markdown(self) -> str:
        return f"{'#' * self.level} {self.text}"

    def to_typst(self) -> str:
        size = {1: "14pt", 2: "12.5pt", 3: "11.5pt"}.get(self.level, "11.5pt")
        return (
            f"#v(0.5em)\n"
            f"#text(size: {size}, weight: \"bold\")[{typst_escape(self.text)}]\n"
            f"#v(0.2em)\n"
        )


@dataclass(frozen=True)
class ParagraphBlock:
    """Обычный или выделенный абзац."""

    text: str
    bold: bool = False
    centered: bool = False

    def to_markdown(self) -> str:
        return f"**{self.text}**" if self.bold else self.text

    def to_typst(self) -> str:
        content = _typst_text(self.text)
        if self.bold:
            content = f"*{content}*"
        if self.centered:
            return f"#align(center)[{content}]\n"
        return f"{content}\n"


@dataclass(frozen=True)
class BulletListBlock:
    """Маркированный список."""

    items: tuple[str, ...]

    def to_markdown(self) -> str:
        return "\n".join(f"- {item}" for item in self.items)

    def to_typst(self) -> str:
        lines = [f"- {_typst_text(item)}" for item in self.items]
        return "\n".join(lines) + "\n"


@dataclass(frozen=True)
class NumberedListBlock:
    """Нумерованный список."""

    items: tuple[str, ...]

    def to_markdown(self) -> str:
        return "\n".join(f"{idx}. {item}" for idx, item in enumerate(self.items, 1))

    def to_typst(self) -> str:
        lines = [f"+ {_typst_text(item)}" for item in self.items]
        return "\n".join(lines) + "\n"


@dataclass(frozen=True)
class TableBlock:
    """Таблица с заголовками и строками."""

    headers: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]
    col_widths: tuple[str, ...] | None = None

    def to_markdown(self) -> str:
        head = "| " + " | ".join(_md_cell(h) for h in self.headers) + " |"
        sep = "| " + " | ".join("---" for _ in self.headers) + " |"
        body = ["| " + " | ".join(_md_cell(cell) for cell in row) + " |" for row in self.rows]
        return "\n".join([head, sep, *body])

    def to_typst(self) -> str:
        cols = (
            f"({', '.join(self.col_widths)})"
            if self.col_widths
            else f"({', '.join('1fr' for _ in self.headers)})"
        )
        header_cells = ", ".join(f"[*{typst_escape(h)}*]" for h in self.headers)
        row_cells: list[str] = []
        for row in self.rows:
            row_cells.append("  " + ", ".join(f"[{_typst_text(cell)}]" for cell in row) + ",")
        return (
            "#block(breakable: true)[\n"
            "  #set text(size: 10pt)\n"
            "  #table(\n"
            f"    columns: {cols},\n"
            "    stroke: 0.5pt + luma(145),\n"
            "    inset: 5pt,\n"
            "    align: left,\n"
            f"    table.header({header_cells}),\n"
            + "\n".join(row_cells)
            + "\n  )\n"
            "]\n"
        )


@dataclass(frozen=True)
class SignatureBlock:
    """Строки подписей, дат и отметки о печати."""

    rows: tuple[tuple[str, str], ...]

    def to_markdown(self) -> str:
        return "\n\n".join(f"**{role}:** {sign}" for role, sign in self.rows)

    def to_typst(self) -> str:
        lines = ["#v(0.7em)", "#set par(justify: false)"]
        for role, sign in self.rows:
            lines.append(
                "#grid(\n"
                "  columns: (42%, 58%),\n"
                "  gutter: 8pt,\n"
                f"  [*{typst_escape(role)}*],\n"
                f"  [#align(right)[{typst_escape(sign)}]],\n"
                ")"
            )
            lines.append("#v(0.35em)")
        return "\n".join(lines) + "\n"


DocBlock = (
    ApprovalBlock
    | AddresseeBlock
    | HeadingBlock
    | ParagraphBlock
    | BulletListBlock
    | NumberedListBlock
    | TableBlock
    | SignatureBlock
)


@dataclass(frozen=True)
class DossierDocument:
    """Формализованный документ комплекта аспирантуры/защиты."""

    doc_id: str
    slug: str
    category: str
    title: str
    subtitle: str
    norm_basis: str
    blocks: tuple[DocBlock, ...]

    @property
    def filename_stem(self) -> str:
        return f"{self.doc_id}-{self.slug}"

    def to_markdown(self) -> str:
        chunks = [
            f"# {self.doc_id}. {self.title}",
            f"**Категория:** {self.category}  \n**Назначение:** {self.subtitle}  \n**Нормативное основание:** {self.norm_basis}",
            *(block.to_markdown() for block in self.blocks),
        ]
        return "\n\n".join(chunks).rstrip() + "\n"

    def to_typst_body(self, *, outlined: bool = False) -> str:
        lines: list[str] = []
        if outlined:
            lines.append(f"#heading(level: 1, numbering: none, outlined: true)[{typst_escape(self.doc_id + '. ' + self.title)}]")
        else:
            lines.append(
                f"#text(size: 9pt, fill: luma(95))[{typst_escape(self.category)} · {typst_escape(self.norm_basis)}]\n"
                f"#v(0.25em)\n"
                f"#align(center)[#text(size: 13.5pt, weight: \"bold\")[{typst_escape(self.doc_id + '. ' + self.title)}]]"
            )
        lines.append(f"#align(center)[#text(size: 10pt, style: \"italic\")[{_typst_inline(self.subtitle)}]]")
        lines.append("#line(length: 100%, stroke: 0.4pt + luma(160))")
        if outlined:
            lines.append(f"#text(size: 9pt, fill: luma(95))[Основание: {_typst_inline(self.norm_basis)}]")
        lines.append("#v(0.3em)")
        lines.extend(block.to_typst() for block in self.blocks)
        return "\n".join(lines).rstrip() + "\n"

    def to_typst(self) -> str:
        return f"{DOSSIER_TYPST_PREAMBLE}\n{self.to_typst_body(outlined=False)}"


@dataclass(frozen=True)
class SourceFileInfo:
    """Сведения об исходном файле для описи и Роспатента."""

    path: str
    size_bytes: int
    lines: int
    sha256: str


@dataclass(frozen=True)
class SoftwarePackageSummary:
    """Собранный программный объект для Роспатента."""

    slug: str
    title: str
    purpose: str
    functions: str
    environment: str
    draft_app: str
    draft_abstract: str
    files: tuple[SourceFileInfo, ...]
    total_bytes: int
    total_lines: int
    abstract_text: str


@dataclass(frozen=True)
class DossierContext:
    """Полный снимок проверенных фактов и реквизитов для генерации комплекта."""

    root: Path
    config: dict[str, Any]
    meta: dict[str, str]
    metrics: dict[str, Any]
    intro: dict[str, str]
    goal: str
    tasks: tuple[str, ...]
    novelty: tuple[str, ...]
    positions: tuple[str, ...]
    bibliography_count: int
    packages: tuple[SoftwarePackageSummary, ...]


def _pick(cfg_val: Any, meta_val: Any = None, fallback: str = BLANK) -> str:
    if isinstance(cfg_val, str) and cfg_val.strip():
        return cfg_val.strip()
    if isinstance(meta_val, str) and meta_val.strip():
        return meta_val.replace("~", " ").strip()
    return fallback


def _read_intro_texts(root: Path, metrics: dict[str, Any]) -> dict[str, str]:
    intro_dir = root / "typst" / "parts" / "intro"
    names = ("relevance", "object-subject", "methods", "significance", "approbation", "contribution")
    result: dict[str, str] = {}
    for name in names:
        raw = (intro_dir / f"{name}.typ").read_text(encoding="utf-8")
        result[name] = clean_typst_prose(raw, metrics=metrics)
    return result


def _inspect_package(root: Path, spec: dict[str, Any], max_abstract_chars: int) -> SoftwarePackageSummary:
    files: list[SourceFileInfo] = []
    for rel in spec["files"]:
        path = root / rel
        data = path.read_bytes()
        text = data.decode("utf-8")
        files.append(
            SourceFileInfo(
                path=rel,
                size_bytes=len(data),
                lines=len(text.splitlines()),
                sha256=hashlib.sha256(data).hexdigest(),
            )
        )
    total_bytes = sum(item.size_bytes for item in files)
    total_lines = sum(item.lines for item in files)
    abstract = (
        f"{spec['title']}. "
        f"{spec['purpose']} "
        f"{spec['functions']} "
        f"Язык программирования: Python. "
        f"Объём программы: {total_bytes} байт."
    )
    if len(abstract) > max_abstract_chars:
        raise ValueError(
            f"Реферат для {spec['slug']} превышает лимит {max_abstract_chars} знаков ({len(abstract)})"
        )
    return SoftwarePackageSummary(
        slug=spec["slug"],
        title=spec["title"],
        purpose=spec["purpose"],
        functions=spec["functions"],
        environment=spec["environment"],
        draft_app=spec["draft_app"],
        draft_abstract=spec["draft_abstract"],
        files=tuple(files),
        total_bytes=total_bytes,
        total_lines=total_lines,
        abstract_text=abstract,
    )


def build_dossier_context(
    root: Path,
    *,
    config_path: Path | None = None,
    max_abstract_chars: int = DEFAULT_MAX_ABSTRACT_CHARS,
) -> DossierContext:
    """Собрать единый контекст из диссертации, метрик, конфига и исходников."""
    root = Path(root).resolve()
    cfg_file = Path(config_path) if config_path is not None else root / "defense_materials" / "dossier_config.json"
    config = json.loads(cfg_file.read_text(encoding="utf-8"))
    metrics = load_metrics(root)
    intro = _read_intro_texts(root, metrics)

    council_cfg = config.get("council", {})
    leading_cfg = config.get("leading_organization", {})
    contacts_cfg = config.get("applicant_contacts", {})
    aspirantura_cfg = config.get("aspirantura", {})

    meta = {
        "title": METADATA.title,
        "author": METADATA.author,
        "author_short": METADATA.author_short,
        "speciality_code": METADATA.speciality_code,
        "speciality_name": METADATA.speciality_name,
        "degree": METADATA.degree,
        "ministry": METADATA.ministry,
        "organization_full": _pick(config.get("organization_full"), METADATA.organization),
        "organization_short": _pick(config.get("organization_short"), "СПбГЭТУ «ЛЭТИ»"),
        "organization_loc": _pick(None, METADATA.organization_loc),
        "organization_address": _pick(config.get("organization_address")),
        "organization_website": _pick(config.get("organization_website")),
        "organization_phone": _pick(config.get("organization_phone")),
        "organization_email": _pick(config.get("organization_email")),
        "faculty": _pick(config.get("faculty")),
        "department": _pick(config.get("department")),
        "branch_of_science": _pick(config.get("branch_of_science")),
        "city": METADATA.city,
        "year": METADATA.year,
        "preparation_date": _pick(config.get("preparation_date")),
        "status": _pick(config.get("status")),
        "udk": _pick(config.get("udk")),
        "grnti": _pick(config.get("grnti")),
        "oecd": _pick(config.get("oecd")),
        "supervisor_role": METADATA.supervisor_role,
        "supervisor_degree": METADATA.supervisor_degree,
        "supervisor_position": METADATA.supervisor_position,
        "supervisor_name": METADATA.supervisor_name,
        "council_code": _pick(council_cfg.get("code"), METADATA.council),
        "council_org": _pick(council_cfg.get("organization"), METADATA.council_org),
        "council_address": _pick(council_cfg.get("address"), METADATA.defense_address),
        "council_chair": _pick(council_cfg.get("chair")),
        "council_deputy_chair": _pick(council_cfg.get("deputy_chair")),
        "council_secretary": _pick(council_cfg.get("scientific_secretary"), METADATA.secretary),
        "defense_date": _pick(council_cfg.get("defense_date"), METADATA.defense_date),
        "defense_time": _pick(council_cfg.get("defense_time")),
        "mailing_date": _pick(council_cfg.get("mailing_date"), METADATA.mailing_date),
        "website_url": _pick(council_cfg.get("website_publication_url"), METADATA.website),
        "website_date": _pick(council_cfg.get("website_publication_date")),
        "leading_name": _pick(leading_cfg.get("name"), METADATA.leading_org),
        "leading_department": _pick(leading_cfg.get("department")),
        "leading_reviewer": _pick(leading_cfg.get("reviewer")),
        "leading_address": _pick(leading_cfg.get("address")),
        "leading_contacts": f"тел. {_pick(leading_cfg.get('phone'))}, e-mail {_pick(leading_cfg.get('email'))}, сайт {_pick(leading_cfg.get('website'))}",
        "birth_year": _pick(contacts_cfg.get("birth_year")),
        "citizenship": _pick(contacts_cfg.get("citizenship"), "Российская Федерация"),
        "diploma": _pick(contacts_cfg.get("higher_education_diploma")),
        "workplace": _pick(contacts_cfg.get("workplace_and_position")),
        "phone": _pick(contacts_cfg.get("phone")),
        "email": _pick(contacts_cfg.get("email")),
        "postal_address": _pick(contacts_cfg.get("postal_address")),
        "program_type": _pick(aspirantura_cfg.get("program_type")),
        "enrollment_order": _pick(aspirantura_cfg.get("enrollment_order")),
        "study_form": _pick(aspirantura_cfg.get("study_form")),
        "study_period": _pick(aspirantura_cfg.get("study_period")),
        "department_head": _pick(aspirantura_cfg.get("department_head")),
        "department_secretary": _pick(aspirantura_cfg.get("department_secretary")),
    }

    goal = clean_typst_prose(PASSPORT.goal_prefix + PASSPORT.goal.text)
    tasks = tuple(clean_typst_prose(item.text) for item in PASSPORT.tasks)
    novelty = tuple(clean_typst_prose(item.text) for item in PASSPORT.novelty)
    positions = tuple(clean_typst_prose(item.text) for item in PASSPORT.positions)
    packages = tuple(_inspect_package(root, spec, max_abstract_chars) for spec in ROSPATENT_PACKAGES)

    return DossierContext(
        root=root,
        config=config,
        meta=meta,
        metrics=metrics,
        intro=intro,
        goal=goal,
        tasks=tasks,
        novelty=novelty,
        positions=positions,
        bibliography_count=len(BIBLIOGRAPHY),
        packages=packages,
    )


def _stats_line(ctx: DossierContext) -> str:
    stats = ctx.metrics["stats"]
    return (
        f"{stats['pages']} стр., {stats['figures']} рис., "
        f"{stats['tables']} табл., {stats['sources']} библиографических источников"
    )


def _opponents_rows(ctx: DossierContext) -> list[tuple[str, str]]:
    opponents_cfg = ctx.config.get("opponents", [])
    if opponents_cfg:
        return [
            (
                f"Оппонент {idx}",
                f"{item.get('name', BLANK)}, {item.get('degree', BLANK)}, "
                f"{item.get('rank', BLANK)}, {item.get('position', BLANK)}, "
                f"{item.get('organization', BLANK)}",
            )
            for idx, item in enumerate(opponents_cfg, 1)
        ]
    if METADATA.opponents:
        return [(f"Оппонент {idx}", opp) for idx, opp in enumerate(METADATA.opponents, 1)]
    return [
        ("Официальный оппонент 1 (д-р наук)", f"ФИО: {BLANK}; степень/звание: {BLANK}; место работы/должность: {BLANK}"),
        ("Официальный оппонент 2 (д-р/канд. наук)", f"ФИО: {BLANK}; степень/звание: {BLANK}; место работы/должность: {BLANK}"),
    ]


def _publication_items(ctx: DossierContext) -> list[str]:
    pubs = ctx.config.get("publications", {})
    entries: list[str] = []
    for section, label in (
        ("vak", "Перечень ВАК"),
        ("scopus_wos", "Scopus / Web of Science"),
        ("conferences_and_other", "Конференции и прочие издания"),
        ("software_registrations", "Свидетельства Роспатента"),
    ):
        for item in pubs.get(section, []):
            entries.append(f"[{label}] {item}")
    return entries


def _exam_rows(ctx: DossierContext) -> tuple[tuple[str, ...], ...]:
    exams = ctx.config.get("aspirantura", {}).get("candidate_exams", {})
    labels = (
        ("history_and_philosophy_of_science", "История и философия науки"),
        ("foreign_language", "Иностранный язык"),
        (
            "special_discipline_2_3_1",
            f"Специальная дисциплина ({ctx.meta['speciality_code']} «{ctx.meta['speciality_name']}»)",
        ),
    )
    rows: list[tuple[str, ...]] = []
    for key, title in labels:
        entry = exams.get(key, {})
        rows.append((title, _pick(entry.get("grade")), _pick(entry.get("date")), _pick(entry.get("protocol"))))
    return tuple(rows)


def _doc_a01(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    ver = ctx.metrics["verification"]
    qual = ctx.metrics["quality"]
    blocks: tuple[DocBlock, ...] = (
        ApprovalBlock(
            left_lines=(m["organization_full"], m["faculty"], m["department"]),
            right_lines=("УТВЕРЖДАЮ", f"Декан: {m['faculty']}", BLANK, "«___» __________ 202_ г."),
        ),
        ParagraphBlock(m["status"], bold=True),
        TableBlock(
            headers=("Реквизит", "Значение"),
            col_widths=("35%", "65%"),
            rows=(
                ("Аспирант / соискатель", m["author"]),
                ("Программа аспирантуры", m["program_type"]),
                ("Приказ о зачислении / форма обучения", f"{m['enrollment_order']} / {m['study_form']}"),
                ("Срок освоения", m["study_period"]),
                ("Научная специальность", f"{m['speciality_code']} — {m['speciality_name']} ({m['branch_of_science']})"),
                ("Тема диссертации", m["title"]),
                ("Научный руководитель", f"{m['supervisor_name']}, {m['supervisor_degree']}, {m['supervisor_position']}"),
            ),
        ),
        HeadingBlock("1. Научный компонент (план-график по разделам диссертации)"),
        TableBlock(
            headers=("Этап / раздел", "Содержание работ и выходной артефакт", "Статус готовности"),
            col_widths=("24%", "54%", "22%"),
            rows=(
                ("Глава 1", "Анализ моделей и методов поддержки взаимодействия эксперта и программиста; обзор 2025–2026 гг.", f"Выполнено ({ctx.bibliography_count} источников)"),
                ("Глава 2", "Построение многоуровневой модели M = ⟨L_D, L_P, L_S, Φ, Ψ⟩, доказательство утверждений 1–5 и лемм 1–3; формализация в Lean 4.", f"Выполнено ({ver['lean_modules']} мод. Lean, {ver['lean_theorems']} теор.)"),
                ("Глава 3", "Методика совместного проектирования ПОЯ, синтез/верификация с эскалацией к эксперту, защита проверяющего контура.", "Выполнено + верифицировано в Lean 4"),
                ("Глава 4", f"Эталонная архитектура платформы, вычислительный эксперимент ({ctx.metrics['total_runs']} прогонов ADSL/ADSL-K), учебный пилот.", f"Выполнено ({qual['bdd_scenarios']} определений BDD)"),
                ("Рукописи и аттестация", "Сборка диссертации, автореферата, презентации (20 слайдов), DOCX и полного пакета документов.", f"Собрано ({_stats_line(ctx)})"),
                ("Публикации и Роспатент", "Подготовка и подача статей ВАК/МБД; подача 3 заявок на регистрацию программ для ЭВМ (ADSL-K, regen_from_spec, normocontrol).", "Черновики комплектов готовы"),
            ),
        ),
        HeadingBlock("2. Образовательный компонент и кандидатские экзамены"),
        TableBlock(
            headers=("Экзамен / дисциплина", "Оценка", "Дата сдачи", "Номер справки / протокола"),
            col_widths=("40%", "18%", "18%", "24%"),
            rows=_exam_rows(ctx),
        ),
        SignatureBlock(
            rows=(
                ("Аспирант", f"________________ / {m['author_short']} /"),
                ("Научный руководитель", f"________________ / {m['supervisor_name']} /"),
                ("Заведующий кафедрой", f"________________ / {m['department_head']} /"),
            )
        ),
    )
    return DossierDocument(
        "A01", "individual-plan", "Аспирантура и кафедра",
        "Индивидуальный план научной и образовательной деятельности аспиранта",
        f"ФГТ по научной специальности {m['speciality_code']}",
        "Постановление Правительства РФ от 30.11.2021 № 2122; локальный регламент вуза",
        blocks,
    )


def _doc_a02(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    blocks: tuple[DocBlock, ...] = (
        ParagraphBlock(f"Соискатель: {m['author']}. Научный руководитель: {m['supervisor_degree']}, {m['supervisor_position']} {m['supervisor_name']}."),
        ParagraphBlock(f"Организация и подразделение: {m['organization_short']}, {m['department']}. УДК (проект): {m['udk']}; ГРНТИ (проект): {m['grnti']}."),
        HeadingBlock("1. Актуальность и постановка задачи"),
        ParagraphBlock(ctx.intro["relevance"]),
        HeadingBlock("2. Объект, предмет, цель и задачи исследования"),
        ParagraphBlock(ctx.intro["object-subject"]),
        ParagraphBlock(ctx.goal),
        NumberedListBlock(ctx.tasks),
        HeadingBlock("3. Научная новизна и теоретико-практическая значимость"),
        BulletListBlock(ctx.novelty),
        ParagraphBlock(ctx.intro["significance"]),
        HeadingBlock("4. Положения, выносимые на защиту"),
        NumberedListBlock(ctx.positions),
        SignatureBlock(
            rows=(
                ("Соискатель", f"________________ / {m['author_short']} /"),
                ("Научный руководитель", f"________________ / {m['supervisor_name']} /"),
                ("Заведующий кафедрой", f"________________ / {m['department_head']} /"),
            )
        ),
    )
    return DossierDocument(
        "A02", "topic-justification", "Аспирантура и кафедра",
        "Обоснование темы диссертации и развёрнутый план-проспект исследования",
        "Для утверждения темы и плана-проспекта на кафедре и учёном совете факультета",
        "ФГТ (ПП РФ № 2122); ГОСТ Р 7.0.11-2011 (элементы введения)",
        blocks,
    )


def _doc_a03(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    s1 = ctx.metrics["series1"]["by_condition"]
    s2 = ctx.metrics["series2"]["by_condition"]
    ver = ctx.metrics["verification"]
    qual = ctx.metrics["quality"]
    comp = ctx.metrics["compactness"]
    pubs = _publication_items(ctx)
    pub_block: DocBlock = BulletListBlock(tuple(pubs)) if pubs else ParagraphBlock("Публикации по теме находятся в стадии подготовки (позиции добавляются через `defense_materials/dossier_config.json` после выхода).")
    blocks: tuple[DocBlock, ...] = (
        ParagraphBlock(f"{m['organization_full']}, {m['department']}."),
        ParagraphBlock(f"Аспирант: {m['author']}. Специальность: {m['speciality_code']} «{m['speciality_name']}». Научный руководитель: {m['supervisor_name']}. Дата формирования: {m['preparation_date']}."),
        HeadingBlock("1. Выполненный объём диссертационной работы"),
        TableBlock(
            headers=("Показатель", "Фактическое значение (автоматический учёт)", "Источник подтверждения"),
            col_widths=("40%", "30%", "30%"),
            rows=(
                ("Объём диссертации (Typst + DOCX)", _stats_line(ctx), "typst/stats.json, build/disser.docx"),
                ("Объём автореферата", "Не более 20 с. (проверяется скриптом сборки)", "typst/autoref.typ"),
                ("Вычислительный эксперимент (всего прогонов)", f"{ctx.metrics['total_runs']} (S1: {ctx.metrics['series1']['n_runs']}, S2: {ctx.metrics['series2']['n_runs']})", "experiment/results/runs*.jsonl"),
                ("Серия 1 (C_dsl vs A_python)", f"{s1['C_dsl']['pass']}/{s1['C_dsl']['n']} ({s1['C_dsl']['rate']*100:.1f}%) vs {s1['A_python']['pass']}/{s1['A_python']['n']} ({s1['A_python']['rate']*100:.1f}%)", "tools/thesis_dsl/metrics.py"),
                ("Серия 2 (K_C_dsl vs K_B_glossary vs K_A_none)", f"{s2['K_C_dsl']['pass']}/{s2['K_C_dsl']['n']} ({s2['K_C_dsl']['rate']*100:.1f}%) vs {s2['K_B_glossary']['pass']}/{s2['K_B_glossary']['n']} ({s2['K_B_glossary']['rate']*100:.1f}%) vs {s2['K_A_none']['pass']}/{s2['K_A_none']['n']} ({s2['K_A_none']['rate']*100:.1f}%)", "tools/thesis_dsl/metrics.py"),
                ("Компактность ADSL-K (JSON → текст)", f"{comp['conditions']['K_C_dsl']['original_median']} → {comp['conditions']['K_C_dsl']['compact_median']} лексем", "experiment/measure_compactness.py"),
                ("Формальная верификация на Lean 4", f"{ver['lean_modules']} модулей, {ver['lean_lines']} строк, {ver['lean_theorems']} теорем, {ver['lean_guards']} проверок #guard", "lean/Disser/*.lean"),
                ("Модульные тесты pytest и BDD-сценарии", f"{qual['pytest_files']} файлов ({qual['pytest_functions']} тестов), 100% покрытие tools/bdd/presentation; {qual['bdd_scenarios']} определений BDD", "tests/, features/"),
            ),
        ),
        HeadingBlock("2. Апробация, публикации и программные активы"),
        ParagraphBlock(ctx.intro["approbation"]),
        pub_block,
        SignatureBlock(
            rows=(
                ("Аспирант", f"________________ / {m['author_short']} /"),
                ("Научный руководитель", f"________________ / {m['supervisor_name']} /"),
            )
        ),
    )
    return DossierDocument(
        "A03", "attestation-report", "Аспирантура и кафедра",
        "Отчёт аспиранта о выполнении индивидуального плана НИД к аттестации",
        "Ежегодная / итоговая аттестация на кафедре и отделе аспирантуры",
        "ПП РФ № 2122; внутренний порядок аттестации аспирантов",
        blocks,
    )


def _doc_a04(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    pilot_specs = ctx.metrics["pilot"].get("specifications", 49)
    comp_rows = tuple(
        (row.traditional_focus, row.ai_risk, row.new_competency, row.model_support)
        for row in COMPETENCY_ROWS
    )
    blocks: tuple[DocBlock, ...] = (
        ParagraphBlock(f"Место прохождения практики: {m['organization_short']}, {m['department']}. Практикант: {m['author']}. Руководитель: {m['supervisor_name']}. Сроки практики: {BLANK}."),
        HeadingBlock("1. Выполненные виды учебно-методической и наставнической работы"),
        BulletListBlock((
            f"Методическое сопровождение и консультирование по выпускной квалификационной работе (учебный пилот на базе {pilot_specs} декларативных спецификаций и автонормоконтроля Typst; роль соискателя — программист-наставник и разработчик инструментария).",
            "Разработка и отладка комплекса инструментов: генератора проекций из спецификаций, модулей автоматической проверки норм оформления и воспроизводимых BDD-проверок.",
            "Формирование методической матрицы сдвига компетенций программиста при работе с ИИ-ассистентами (по материалам § 1.11.4 и главы 4 диссертации).",
        )),
        HeadingBlock("2. Методическая матрица компетенций (источник: tools/thesis_dsl/education.py)"),
        TableBlock(
            headers=("Традиционный фокус", "Риск при ИИ", "Новая компетенция", "Опора на модель M"),
            col_widths=("22%", "26%", "26%", "26%"),
            rows=comp_rows,
        ),
        SignatureBlock(
            rows=(
                ("Аспирант", f"________________ / {m['author_short']} /"),
                ("Руководитель практики", f"________________ / {m['supervisor_name']} /"),
            )
        ),
    )
    return DossierDocument(
        "A04", "pedagogical-practice-report", "Аспирантура и кафедра",
        "Дневник и отчёт о научно-педагогической практике аспиранта",
        "Документ образовательного блока аспирантуры",
        "ФГТ (ПП РФ № 2122); рабочая программа педагогической практики",
        blocks,
    )


def _doc_a05(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    blocks: tuple[DocBlock, ...] = (
        ParagraphBlock(f"Специальность: {m['speciality_code']} «{m['speciality_name']}» ({m['branch_of_science']}). Исполнитель: {m['author']}. Научный руководитель: {m['supervisor_name']}."),
        HeadingBlock("1. Связь исследования с паспортом научной специальности 2.3.1"),
        ParagraphBlock(ctx.intro["object-subject"]),
        HeadingBlock("2. Структура реферата к кандидатскому экзамену"),
        TableBlock(
            headers=("Раздел реферата", "Ключевое содержание", "Опора на разделы и литературу"),
            col_widths=("26%", "46%", "28%"),
            rows=(
                ("1. Анализ проблемной области", "Семантический разрыв между экспертом и программистом; эволюция ПОЯ, ИИ-генерации кода и спецификационных практик.", f"Глава 1; {ctx.bibliography_count} проанализированных источников"),
                ("2. Формальная модель M", "Трёхуровневое представление M = ⟨L_D, L_P, L_S, Φ, Ψ⟩, контракты навыков, критерий граничной неоднозначности, типизация изменений.", "Глава 2; утверждения 1–5, леммы 1–3; Lean 4"),
                ("3. Методы синтеза и защиты", "Совместное проектирование ПОЯ, конечный цикл генерации с вопросом эксперту, изоляция проверяющего контура и мутационный контроль.", "Глава 3; сквозная модель лояльности"),
                ("4. Архитектура и эксперимент", f"Ядро «документ как программа», вычислительный эксперимент ({ctx.metrics['total_runs']} прогонов), измерение компактности ADSL-K, учебный пилот.", "Глава 4; Приложение А; BDD-реестр"),
            ),
        ),
        SignatureBlock(rows=(("Аспирант", f"________________ / {m['author_short']} /"),)),
    )
    return DossierDocument(
        "A05", "exam-referat-outline", "Аспирантура и кафедра",
        "Паспорт и расширенный план реферата к кандидатскому экзамену",
        f"Кандидатский экзамен по научной специальности {m['speciality_code']}",
        "Приказ Минобрнауки России (порядок сдачи кандидатских экзаменов)",
        blocks,
    )


def _doc_a06(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    qual = ctx.metrics["quality"]
    blocks: tuple[DocBlock, ...] = (
        AddresseeBlock((
            f"Председателю диссертационного совета {m['council_code']}",
            f"на базе {m['council_org']}",
            f"от {m['author']}",
        )),
        ParagraphBlock(
            f"Настоящим подтверждаю, что диссертационная работа «{m['title']}», представленная на соискание учёной степени {m['degree']} по специальности {m['speciality_code']} «{m['speciality_name']}», выполнена мною самостоятельно."
        ),
        ParagraphBlock(ctx.intro["contribution"]),
        HeadingBlock("Справка о воспроизводимости и контроле заимствований"),
        TableBlock(
            headers=("Объект проверки", "Результат автоматической верификации", "Статус внешнего «Антиплагиата»"),
            col_widths=("34%", "36%", "30%"),
            rows=(
                ("Библиография диссертации", f"{ctx.bibliography_count} источников; 100% упоминаний сверено автоматически (`thesis_dsl --check`)", "Подлежит загрузке в систему вуза"),
                ("Защищённые данные эксперимента", f"{qual['protected_artifacts']} файлов зафиксированы в `defense-protected-2026-11-14.sha256`", "Хеш-суммы совпадают"),
                ("Математические утверждения и Lean 4", "Проверка без sorry/admit и без пользовательских аксиом", "Итоговый % оригинальности: " + BLANK),
            ),
        ),
        SignatureBlock(rows=(("Автор диссертации", f"________________ / {m['author_short']} /"), ("Дата", m["preparation_date"]))),
    )
    return DossierDocument(
        "A06", "antiplagiat-selfcheck", "Аспирантура и кафедра",
        "Заявление о самостоятельности и справка о проверке заимствований",
        "Комплект к проверке диссертации в системе «Антиплагиат.ВУЗ» и представлению в совет",
        "п. 10, 14 Положения о присуждении учёных степеней (ПП РФ от 24.09.2013 № 842)",
        blocks,
    )


def _doc_a07(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    reviewers = ctx.config.get("aspirantura", {}).get("department_reviewers", [])
    rev_text = ", ".join(reviewers) if reviewers else f"1) {BLANK}; 2) {BLANK}"
    blocks: tuple[DocBlock, ...] = (
        ParagraphBlock(f"ПРОТОКОЛ № {BLANK} расширенного заседания подразделения: {m['department']} ({m['organization_full']}). Дата: «___» __________ 202_ г."),
        BulletListBlock((
            f"Присутствовали: заведующий кафедрой {m['department_head']}, секретарь заседания {m['department_secretary']}, научно-педагогические работники кафедры ({BLANK} чел., из них докторов наук — {BLANK}, кандидатов наук — {BLANK}).",
            f"Повестка дня: предварительная экспертиза (предзащита) диссертации {m['author']} на тему «{m['title']}» по специальности {m['speciality_code']} «{m['speciality_name']}» на соискание учёной степени {m['degree']}.",
            f"Рецензенты по кафедре: {rev_text}.",
            f"Научный руководитель: {m['supervisor_name']}, {m['supervisor_degree']}, {m['supervisor_position']}.",
        )),
        HeadingBlock("Ход заседания и постановляющая часть"),
        NumberedListBlock((
            f"Слушали доклад {m['author']} по основным результатам диссертации ({_stats_line(ctx)}).",
            "Заданы вопросы соискателю (прилагается стенограмма вопросов и ответов).",
            f"Заслушаны отзывы рецензентов кафедры и отзыв научного руководителя {m['supervisor_name']}.",
            f"ПОСТАНОВИЛИ: одобрить диссертацию «{m['title']}», утвердить проект заключения организации (документ A08) и рекомендовать работу к представлению в диссертационный совет {m['council_code']} (голосование: за — {BLANK}, против — {BLANK}, воздержались — {BLANK}).",
        )),
        SignatureBlock(
            rows=(
                ("Председательствующий", f"________________ / {m['department_head']} /"),
                ("Секретарь заседания", f"________________ / {m['department_secretary']} /"),
            )
        ),
    )
    return DossierDocument(
        "A07", "department-protocol", "Аспирантура и кафедра",
        "Проект протокола заседания кафедры (предзащита диссертации)",
        "Фиксация предварительной экспертизы на кафедре алгоритмической математики",
        "п. 16 Положения о присуждении учёных степеней (ПП РФ № 842)",
        blocks,
    )


def _doc_a08(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    pubs = _publication_items(ctx)
    pub_summary = "; ".join(pubs) if pubs else "Публикации по теме диссертации находятся в стадии подготовки (перечень в B05 и typst/autoref/publications.typ)."
    blocks: tuple[DocBlock, ...] = (
        ApprovalBlock(
            left_lines=(m["organization_full"], f"Выписка рассмотрена на: {m['department']}"),
            right_lines=("УТВЕРЖДАЮ", f"Руководитель (проректор по научной работе) {m['organization_short']}", BLANK, "«___» __________ 202_ г.   М.П."),
        ),
        ParagraphBlock(f"Диссертация «{m['title']}» выполнена в структурном подразделении: {m['department']} ({m['organization_full']}, ведомство: {m['ministry']})."),
        ParagraphBlock(f"В период подготовки диссертации соискатель {m['author']} обучался/прикреплён: {m['program_type']} ({m['study_period']}), место работы: {m['workplace']}. Научный руководитель: {m['supervisor_name']}, {m['supervisor_degree']}, {m['supervisor_position']}."),
        HeadingBlock("1. Личное участие соискателя и степень достоверности"),
        ParagraphBlock(ctx.intro["contribution"]),
        ParagraphBlock(f"Достоверность результатов подтверждена формализацией доказательств в Lean 4 ({ctx.metrics['verification']['lean_theorems']} теорем), воспроизводимым вычислительным экспериментом ({ctx.metrics['total_runs']} прогонов на скрытых контрольных данных) и апробацией ядра платформы в учебном проекте."),
        HeadingBlock("2. Научная новизна и практическая ценность"),
        BulletListBlock(ctx.novelty),
        ParagraphBlock(ctx.intro["significance"]),
        HeadingBlock("3. Соответствие специальности и полнота изложения в работах"),
        ParagraphBlock(ctx.intro["object-subject"]),
        ParagraphBlock(f"Полнота изложения материалов: {pub_summary}"),
        ParagraphBlock(f"Рекомендация: диссертация «{m['title']}» {m['author']} рекомендуется к защите на соискание учёной степени {m['degree']} по специальности {m['speciality_code']} «{m['speciality_name']}». Заключение принято на заседании ({m['department']}), протокол № {BLANK} от «___» __________ 202_ г."),
        SignatureBlock(
            rows=(
                ("Заведующий кафедрой", f"________________ / {m['department_head']} /"),
                ("Секретарь", f"________________ / {m['department_secretary']} /"),
            )
        ),
    )
    return DossierDocument(
        "A08", "organization-conclusion", "Аспирантура и кафедра",
        "Проект заключения организации, где выполнялась диссертация",
        "Обязательный документ п. 16 Положения о присуждении учёных степеней",
        "п. 16 Положения о присуждении учёных степеней (ПП РФ от 24.09.2013 № 842)",
        blocks,
    )


def _doc_b01(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    blocks: tuple[DocBlock, ...] = (
        AddresseeBlock((
            f"Председателю диссертационного совета {m['council_code']}",
            f"при {m['council_org']}",
            m["council_chair"],
            f"от {m['author']}",
            f"телефон: {m['phone']}, e-mail: {m['email']}",
            f"адрес: {m['postal_address']}",
        )),
        ParagraphBlock("ЗАЯВЛЕНИЕ", bold=True, centered=True),
        ParagraphBlock(
            f"Прошу принять к предварительному рассмотрению и защите в диссертационном совете {m['council_code']} мою диссертацию на тему «{m['title']}», представленную на соискание учёной степени {m['degree']} по научной специальности {m['speciality_code']} «{m['speciality_name']}» ({m['branch_of_science']})."
        ),
        ParagraphBlock("Диссертация представляется к защите впервые (ранее на рассмотрение не направлялась). Защита проводится на русском языке."),
        HeadingBlock("Перечень прилагаемых документов (п. 29 Приказа Минобрнауки России № 1093)"),
        NumberedListBlock((
            f"Анкета (личный листок по учёту кадров) — документ B02 ({BLANK} л.).",
            f"Заверенная копия документа о высшем образовании / диплома об окончании аспирантуры ({m['diploma']}).",
            "Справка о сдаче кандидатских экзаменов (приложение по результатам A01).",
            f"Диссертация на бумажном носителе ({_stats_line(ctx)}) и в электронной форме (PDF/A).",
            "Положительное заключение организации, где выполнялась диссертация (документ A08).",
            f"Отзыв научного руководителя ({m['supervisor_name']}, документ B04).",
            "Заявление о размещении полного текста диссертации на официальном сайте и согласие на обработку ПД (документ B03).",
        )),
        SignatureBlock(rows=(("Соискатель", f"________________ / {m['author_short']} /"), ("Дата", m["preparation_date"]))),
    )
    return DossierDocument(
        "B01", "council-application", "Диссертационный совет и ВАК",
        "Заявление о принятии диссертации к рассмотрению и защите",
        "Подача аттестационного дела в диссертационный совет",
        "Приказ Минобрнауки России от 10.11.2017 № 1093, п. 29; ПП РФ № 842",
        blocks,
    )


def _doc_b02(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    blocks: tuple[DocBlock, ...] = (
        TableBlock(
            headers=("Пункт анкеты / личного листка", "Сведения соискателя"),
            col_widths=("42%", "58%"),
            rows=(
                ("1. Фамилия, имя, отчество", m["author"]),
                ("2. Год рождения", m["birth_year"]),
                ("3. Гражданство", m["citizenship"]),
                ("4. Высшее образование и диплом", m["diploma"]),
                ("5. Подготовка в аспирантуре", f"{m['organization_full']}, {m['department']}; приказ {m['enrollment_order']}; период {m['study_period']}"),
                ("6. Учёная степень / звание (имеющиеся)", "Не имеется (представляется впервые)"),
                ("7. Основное место работы и должность", m["workplace"]),
                ("8. Искомая учёная степень и специальность", f"{m['degree']} по специальности {m['speciality_code']} «{m['speciality_name']}» ({m['branch_of_science']})"),
                ("9. Тема диссертации", m["title"]),
                ("10. Научный руководитель", f"{m['supervisor_name']} ({m['supervisor_degree']}, {m['supervisor_position']})"),
                ("11. Контакты для связи", f"Тел.: {m['phone']}; e-mail: {m['email']}; почтовый адрес: {m['postal_address']}"),
            ),
        ),
        ParagraphBlock("Достоверность приведённых сведений подтверждаю личной подписью. Кадровое заверение выполняется отделом кадров по месту работы/учёбы."),
        SignatureBlock(
            rows=(
                ("Соискатель", f"________________ / {m['author_short']} /"),
                ("Начальник отдела кадров", f"________________ / {BLANK} /   М.П."),
            )
        ),
    )
    return DossierDocument(
        "B02", "personal-sheet-anketa", "Диссертационный совет и ВАК",
        "Анкета (личный листок по учёту кадров) и учётная карточка соискателя",
        "Персональная карточка соискателя в 1-й и 2-й экземпляры дела",
        "Приложение к Приказу Минобрнауки России от 10.11.2017 № 1093",
        blocks,
    )


def _doc_b03(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    blocks: tuple[DocBlock, ...] = (
        AddresseeBlock((
            f"Руководителю {m['council_org']}",
            f"Председателю диссертационного совета {m['council_code']}",
            f"от {m['author']}",
        )),
        ParagraphBlock(
            f"Прошу разместить в информационно-телекоммуникационной сети «Интернет» на официальном сайте {m['council_org']} ({m['organization_website']}) полный текст моей диссертации «{m['title']}» по специальности {m['speciality_code']} «{m['speciality_name']}» до подачи заявления в диссертационный совет. Подтверждаю идентичность электронной версии и печатного экземпляра."
        ),
        HeadingBlock("Согласие на обработку персональных данных"),
        ParagraphBlock(
            f"В соответствии со ст. 9 Федерального закона от 27.07.2006 № 152-ФЗ «О персональных данных» даю согласие {m['council_org']} и Министерству науки и высшего образования РФ (ФИС ГНА ВАК) на обработку моих персональных данных (ФИО, год рождения, сведения об образовании, месте работы, текстах диссертации и автореферата) для рассмотрения аттестационного дела и размещения сведений на сайте."
        ),
        SignatureBlock(rows=(("Субъект персональных данных", f"________________ / {m['author_short']} /"), ("Дата", m["preparation_date"]))),
    )
    return DossierDocument(
        "B03", "website-announcement-and-consent", "Диссертационный совет и ВАК",
        "Заявление о размещении диссертации на сайте и согласие на обработку ПД",
        "Публикация полного текста на сайте организации до приёма в совет и согласие по 152-ФЗ",
        "п. 18 ПП РФ № 842; Приказ Минобрнауки № 1093; ФЗ-152",
        blocks,
    )


def _doc_b04(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    blocks: tuple[DocBlock, ...] = (
        ParagraphBlock(f"ОТЗЫВ НАУЧНОГО РУКОВОДИТЕЛЯ на диссертацию {m['author']} «{m['title']}», представленную на соискание учёной степени {m['degree']} по специальности {m['speciality_code']} «{m['speciality_name']}».", bold=True),
        ParagraphBlock(f"Диссертационная работа выполнялась на кафедре алгоритмической математики {m['organization_short']}. За время подготовки диссертации соискатель {m['author']} продемонстрировал способность самостоятельно ставить системно-аналитические задачи и доводить теоретические построения до проверяемых программных реализаций."),
        HeadingBlock("1. Научные и прикладные результаты соискателя"),
        ParagraphBlock(ctx.intro["contribution"]),
        BulletListBlock(ctx.novelty),
        HeadingBlock("2. Апробация, достоверность и оценка готовности"),
        ParagraphBlock(ctx.intro["approbation"]),
        ParagraphBlock(f"Итоговая оценка: диссертация представляет собой завершённую научно-квалификационную работу ({_stats_line(ctx)}), отвечает требованиям п. 9–14 Положения о присуждении учёных степеней, и может быть представлена к защите по специальности {m['speciality_code']}."),
        SignatureBlock(
            rows=(
                ("Научный руководитель", f"{m['supervisor_degree']}, {m['supervisor_position']} ________________ / {m['supervisor_name']} /"),
                ("Заверение подписи (ОК)", f"________________ / {BLANK} /   М.П.   «___» __________ 202_ г."),
            )
        ),
    )
    return DossierDocument(
        "B04", "supervisor-review", "Диссертационный совет и ВАК",
        "Проект отзыва научного руководителя",
        f"Проект для рассмотрения и подписания научным руководителем ({m['supervisor_name']})",
        "п. 20 ПП РФ № 842; п. 29 Приказа Минобрнауки № 1093",
        blocks,
    )


def _doc_b05(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    pubs = ctx.config.get("publications", {})
    rows: list[tuple[str, ...]] = []
    idx = 0
    for key, label in (
        ("vak", "Статья (перечень ВАК)"),
        ("scopus_wos", "Публикация (Scopus / WoS)"),
        ("conferences_and_other", "Материалы конференции / прочее"),
        ("software_registrations", "Свидетельство о гос. регистрации программы для ЭВМ"),
    ):
        for item in pubs.get(key, []):
            idx += 1
            rows.append((str(idx), str(item), label, m["organization_short"], BLANK))
    if not rows:
        rows.append((
            "1",
            "Публикации по теме диссертации находятся в стадии подготовки (см. typst/autoref/publications.typ и docs/github_issues.md#20). Стенд и данные эксперимента размещены в репозитории диссертации.",
            "В подготовке (заполняется после выхода работ)",
            m["author"],
            "—",
        ))
    blocks: tuple[DocBlock, ...] = (
        ParagraphBlock(f"Соискатель: {m['author']}. Специальность: {m['speciality_code']} «{m['speciality_name']}»."),
        ParagraphBlock("Примечание о достоверности: в настоящем автосгенерированном списке перечисляются только фактически внесённые в `dossier_config.json` подтверждённые публикации и свидетельства; неподтверждённые позиции отсутствуют."),
        TableBlock(
            headers=("№ п/п", "Библиографическое описание по ГОСТ Р 7.0.100-2018", "Вид / категория", "Издание / реквизиты", "Объём / соавторы"),
            col_widths=("7%", "41%", "20%", "18%", "14%"),
            rows=tuple(rows),
        ),
        HeadingBlock("Планируемый портфель публикаций и профильные журналы ВАК (2.3.1)"),
        ParagraphBlock("Детальный план 8 тем статей и проверенный каталог 13 журналов ВАК по специальности 2.3.1 (+ 2 смежных по 2.3.5) размещены в `docs/vak-publications-plan.md`."),
        TableBlock(
            headers=("Публикация", "Охватываемые положения", "Целевые журналы перечня ВАК (2.3.1)"),
            col_widths=("38%", "22%", "40%"),
            rows=(
                ("Статья 1. Многоуровневая модель M и двунаправленная трассировка артефактов", "Положение 1 (гл. 2)", "Информатика и автоматизация (К1); Известия СПбГЭТУ «ЛЭТИ» (К2); Проблемы управления (К2)"),
                ("Статья 2. Метод синтеза с эскалацией, изоляция контура и верификация в Lean 4", "Положения 2–3 (гл. 3)", "Труды ИСП РАН; Системы управления, связи и безопасности (К1); Программная инженерия"),
                ("Статья 3. Вычислительный эксперимент ADSL/ADSL-K и архитектура «документ как программа»", "Положение 4 (гл. 4)", "Научно-технический вестник ИТМО; Искусственный интеллект и принятие решений (К1); Программные продукты и системы (К1)"),
            ),
        ),
        SignatureBlock(
            rows=(
                ("Соискатель", f"________________ / {m['author_short']} /"),
                ("Список верен: зав. кафедрой / учёный секретарь", f"________________ / {m['council_secretary']} /"),
            )
        ),
    )
    return DossierDocument(
        "B05", "publications-list-form", "Диссертационный совет и ВАК",
        "Список опубликованных учебных изданий и научных трудов соискателя (форма № 16)",
        "Библиографическая форма для дела соискателя и автореферата",
        "ГОСТ Р 7.0.100-2018; п. 11–13 ПП РФ № 842",
        blocks,
    )


def _doc_b06(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    members = ctx.config.get("council", {}).get("commission_members", [])
    comm_str = ", ".join(members) if members else f"председатель комиссии {BLANK}; члены комиссии: {BLANK}, {BLANK}"
    blocks: tuple[DocBlock, ...] = (
        ParagraphBlock(f"Комиссия диссертационного совета {m['council_code']} при {m['council_org']} в составе: {comm_str} рассмотрела диссертацию {m['author']} «{m['title']}» по специальности {m['speciality_code']} «{m['speciality_name']}»."),
        NumberedListBlock((
            f"Тема и содержание диссертации соответствуют паспорту научной специальности {m['speciality_code']} ({m['branch_of_science']}).",
            "Материалы диссертации полно изложены в работах соискателя после подтверждения списка публикаций (документ B05) в соответствии с п. 11–13 ПП РФ № 842.",
            "Нарушений требований п. 14 ПП РФ № 842 (некорректных заимствований без ссылок на авторов и источники) проверкой не установлено.",
            "Предложить диссертационному совету: принять диссертацию к защите; назначить официальных оппонентов (B07) и ведущую организацию; утвердить дату защиты и список рассылки автореферата (B08).",
        )),
        SignatureBlock(rows=(("Члены комиссии совета", f"________________ / {comm_str} /"),)),
    )
    return DossierDocument(
        "B06", "commission-preliminary-conclusion", "Диссертационный совет и ВАК",
        "Проект заключения комиссии диссертационного совета о приёме к защите",
        "Этап предварительного рассмотрения диссертации комиссией совета",
        "п. 18–20 Положения о присуждении учёных степеней (ПП РФ № 842)",
        blocks,
    )


def _doc_b07(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    opp_rows = _opponents_rows(ctx)
    blocks: tuple[DocBlock, ...] = (
        HeadingBlock("1. Шаблон письменного согласия официального оппонента (заполняется отдельно на каждого)"),
        ParagraphBlock(
            f"В диссертационный совет {m['council_code']} при {m['council_org']}. Даю согласие выступить официальным оппонентом по диссертации {m['author']} «{m['title']}» ({m['degree']}, специальность {m['speciality_code']} «{m['speciality_name']}»). Совместных публикаций и иных оснований конфликта интересов (п. 22 ПП РФ № 842) не имею."
        ),
        TableBlock(
            headers=("Роль", "Сведения / поля согласия (публикации за 5 лет прилагаются)"),
            col_widths=("30%", "70%"),
            rows=tuple(opp_rows),
        ),
        HeadingBlock("2. Шаблон письменного согласия ведущей организации"),
        ParagraphBlock(
            f"Организация: {m['leading_name']} ({m['leading_address']}; контакты: {m['leading_contacts']}) соглашается выступить ведущей организацией и подготовить отзыв по диссертации {m['author']} по профилю структурного подразделения: {m['leading_department']}. Ответственный составитель отзыва: {m['leading_reviewer']}."
        ),
        SignatureBlock(
            rows=(
                ("Официальный оппонент / Руководитель ведущей организации", f"________________ / {BLANK} /"),
                ("Дата и печать", "«___» __________ 202_ г.   М.П."),
            )
        ),
    )
    return DossierDocument(
        "B07", "consent-letters-templates", "Диссертационный совет и ВАК",
        "Бланки согласий и сведений об официальных оппонентах и ведущей организации",
        "Комплект запросов и согласий оппонентов (2 лица) и ведущей организации",
        "п. 22–24 Положения о присуждении учёных степеней (ПП РФ № 842)",
        blocks,
    )


def _doc_b08(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    blocks: tuple[DocBlock, ...] = (
        ParagraphBlock(f"Диссертация: {m['author']} «{m['title']}». Специальность: {m['speciality_code']} «{m['speciality_name']}». Планируемая дата рассылки (не позднее чем за 1 месяц до защиты): {m['mailing_date']}."),
        HeadingBlock("1. Обязательная рассылка (Приложение 1 к Приказу № 1093 / п. 25 ПП РФ № 842)"),
        TableBlock(
            headers=("№", "Адресат обязательной рассылки", "Почтовый адрес / пометка"),
            col_widths=("8%", "52%", "40%"),
            rows=(
                ("1", "Российская государственная библиотека (РГБ)", "119019, г. Москва, ул. Воздвиженка, д. 3/5"),
                ("2", "Российская национальная библиотека (РНБ)", "191069, г. Санкт-Петербург, ул. Садовая, д. 18"),
                ("3", "Государственная публичная научно-техническая библиотека России (ГПНТБ)", "123298, г. Москва, ул. 3-я Хорошёвская, д. 17"),
                ("4", "Центральная научная медицинская библиотека (при профиле; для 2.3.1 — ФГБУ «ВИНИТИ РАН» / ЦИТиС по регламенту)", "125190, г. Москва, ул. Усиевича, д. 20"),
                ("5", "Библиотека по естественным наукам РАН / ВИНИТИ РАН", "119991, г. Москва, ул. Знаменка, д. 11/11"),
                ("6", f"Библиотека организации по месту работы совета ({m['council_org']})", m["council_address"]),
                ("7", "Члены диссертационного совета, официальные оппоненты и ведущая организация", "По реестру совета и документам B07"),
            ),
        ),
        HeadingBlock("2. Дополнительная рассылка (профильные кафедры и научные центры)"),
        ParagraphBlock(f"Дополнительные адресаты утверждаются диссертационным советом {m['council_code']} (не менее 10–15 профильных организаций по специальности {m['speciality_code']}). Перечень адресатов: {BLANK}."),
        SignatureBlock(rows=(("Учёный секретарь совета", f"________________ / {m['council_secretary']} /"),)),
    )
    return DossierDocument(
        "B08", "autoref-mailing-list", "Диссертационный совет и ВАК",
        "Список обязательной и дополнительной рассылки автореферата диссертации",
        "Реестр рассылки не позднее чем за 1 месяц до даты защиты",
        "п. 25 ПП РФ № 842; Приказ Минобрнауки России от 10.11.2017 № 1093",
        blocks,
    )


def _doc_b09(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    blocks: tuple[DocBlock, ...] = (
        ParagraphBlock(f"ЗАКЛЮЧЕНИЕ ДИССЕРТАЦИОННОГО СОВЕТА {m['council_code']}, созданного на базе {m['council_org']}, по диссертации на соискание учёной степени {m['degree']}.", bold=True),
        ParagraphBlock(f"аттестационное дело № {BLANK}. Решение диссертационного совета от {m['defense_date']} № {BLANK} о присуждении {m['author']} учёной степени {m['degree']} по специальности {m['speciality_code']} «{m['speciality_name']}» ({m['branch_of_science']})."),
        HeadingBlock("Основные квалификационные положения заключения"),
        NumberedListBlock((
            f"Разработаны: {'; '.join(ctx.novelty)}",
            f"Теоретическая и практическая значимость исследования: {ctx.intro['significance']}",
            f"Оценка достоверности результатов: подтверждена строгими доказательствами ({ctx.metrics['verification']['lean_theorems']} теорем в Lean 4), вычислительным экспериментом ({ctx.metrics['total_runs']} прогонов) и пилотным применением ядра платформы.",
            ctx.intro["contribution"],
            f"На заседании {m['defense_date']} диссертационный совет пришёл к выводу о том, что диссертация представляет собой научно-квалификационную работу, соответствующую критериям п. 9–14 Положения о присуждении учёных степеней (результаты тайного голосования: за — {BLANK}, против — {BLANK}, недействительных бюллетеней — {BLANK}).",
        )),
        SignatureBlock(
            rows=(
                ("Председатель диссертационного совета", f"________________ / {m['council_chair']} /"),
                ("Учёный секретарь диссертационного совета", f"________________ / {m['council_secretary']} /"),
            )
        ),
    )
    return DossierDocument(
        "B09", "council-draft-conclusion", "Диссертационный совет и ВАК",
        "Проект заключения диссертационного совета по диссертации",
        "Проект итогового решения совета (Приложение 4 к Приказу № 1093)",
        "п. 32 ПП РФ № 842; Приказ Минобрнауки № 1093",
        blocks,
    )


def _doc_b10(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    s2 = ctx.metrics["series2"]["by_condition"]
    ver = ctx.metrics["verification"]
    comp = ctx.metrics["compactness"]["conditions"]["K_C_dsl"]
    blocks: tuple[DocBlock, ...] = (
        ParagraphBlock(f"Доклад соискателя {m['author']} по диссертации «{m['title']}» рассчитан на 15–18 минут и синхронизирован с 20 слайдами презентации `build/disser-presentation.pdf` (и комплектом `build/ПОЯ.pdf` из 55 слайдов)."),
        HeadingBlock("1. Структурированный сценарий доклада по слайдам 1–20"),
        TableBlock(
            headers=("Слайды", "Блок доклада", "Ключевые тезисы и проверяемые числа"),
            col_widths=("14%", "26%", "60%"),
            rows=(
                ("1–4", "Постановка и паспорт", f"Семантический разрыв между экспертом и программистом. Цель: {ctx.goal}. Пять задач и четыре положения, выносимые на защиту."),
                ("5–8", "Модель M (положение 1)", f"Трёхуровневая модель M = ⟨L_D, L_P, L_S, Φ, Ψ⟩, контракты навыков, утверждения 1–5 и леммы 1–3, граница Трахтенброта; машинная проверка в Lean 4 ({ver['lean_theorems']} теорем)."),
                ("9–13", "Методы (положения 2–3)", "Граничный пример лояльности, совместное проектирование ПОЯ, конечный цикл Generate с четырьмя исходами (включая вопрос эксперту) и изоляция проверяющего контура."),
                ("14–17", "Платформа и эксперимент (пол. 4)", f"Ядро «документ как программа»; {ctx.metrics['total_runs']} прогонов; рост точности S2 с {s2['K_A_none']['rate']*100:.1f}% до {s2['K_C_dsl']['rate']*100:.1f}% в строгой оценке; компактность ADSL-K ({comp['original_median']} → {comp['compact_median']} лексем)."),
                ("18–20", "Пилот, апробация и выводы", f"Учебный пилот ({ctx.metrics['pilot'].get('specifications', 49)} спецификаций, честные границы применимости), матрица компетенций и итоги исследования ({_stats_line(ctx)})."),
            ),
        ),
        HeadingBlock("2. Раздаточный лист и опорные ответы на типовые вопросы комиссии"),
        BulletListBlock((
            "Вопрос о разграничении вклада ПОЯ и полноты знаний: во второй серии форма и полнота знания менялись совместно (честная оговорка зафиксирована в § 4.4 и на слайде 16), поэтому серия 1 проверяет влияние формы, а серия 2 — суммарный эффект формализации знания.",
            "Вопрос о границах разрешимости: проверка конкретного конечного состояния модели M разрешима (утверждения 1–2), тогда как общая выполнимость формул первого порядка неразрешима по теореме Трахтенброта.",
            "Вопрос о масштабе пилота: пилот подтверждает реализуемость на одном учебном проекте без заявления промышленного эффекта; количественные оценки выделены в программу дальнейших испытаний (Issues #11–#17).",
        )),
    )
    return DossierDocument(
        "B10", "defense-speech-and-handout", "Диссертационный совет и ВАК",
        "Текст доклада на защите, раздаточный лист и памятка ответов",
        "Выступление соискателя перед диссертационным советом и раздаточные материалы",
        "По материалам `presentation/disser-presentation.pdf` (20 слайдов)",
        blocks,
    )


def _doc_b11(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    blocks: tuple[DocBlock, ...] = (
        HeadingBlock("1. Карточка полей ИКД ЦИТиС / ЕГИСУ НИОКТР"),
        TableBlock(
            headers=("Поле ИКД", "Значение для заполнения"),
            col_widths=("38%", "62%"),
            rows=(
                ("Наименование диссертации", m["title"]),
                ("Соискатель / дата и место защиты", f"{m['author']} / {m['defense_date']}, {m['council_address']}"),
                ("Шифр совета и организация", f"{m['council_code']} ({m['council_org']})"),
                ("Специальность / отрасль науки", f"{m['speciality_code']} «{m['speciality_name']}» / {m['branch_of_science']}"),
                ("Коды классификации (проект)", f"УДК: {m['udk']}; ГРНТИ: {m['grnti']}; OECD: {m['oecd']}"),
                ("Количественные характеристики", _stats_line(ctx)),
                ("Реферат работы (ключевые тезисы)", ctx.goal),
            ),
        ),
        HeadingBlock("2. Календарный график регламентных сроков защиты и опись 1-го и 2-го дел"),
        TableBlock(
            headers=("Контрольное событие", "Нормативный срок (ПП РФ № 842)", "Плановая дата"),
            col_widths=("44%", "34%", "22%"),
            rows=(
                ("Размещение текста диссертации на сайте", "До подачи заявления в совет", m["website_date"]),
                ("Приём к защите (комиссия + заседание совета)", "Не более 2 месяцев со дня подачи", BLANK),
                ("Публикация объявления на сайте ВАК и автореферата", "Не позднее чем за 2 месяца до защиты", BLANK),
                ("Рассылка автореферата по списку B08", "Не позднее чем за 1 месяц до защиты", m["mailing_date"]),
                ("Отзывы оппонентов и ведущей организации на сайте", "Не позднее чем за 10 дней до защиты", BLANK),
                ("Заседание совета и передача 1-го экз. в ВАК", "Защита / 30 дней после защиты", f"{m['defense_date']} / {BLANK}"),
            ),
        ),
    )
    return DossierDocument(
        "B11", "ikd-citic-and-case-inventory", "Диссертационный совет и ВАК",
        "Информационная карта диссертации (ИКД ЦИТиС), график сроков и опись дел",
        "Сводный чек-лист аттестационного дела для ЦИТиС, ВАК и совета",
        "Приказ Минобрнауки № 1093; регламент ЕГИСУ НИОКТР (ЦИТиС)",
        blocks,
    )


def _doc_c01(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    blocks: tuple[DocBlock, ...] = (
        ParagraphBlock("НЕ ПОДПИСАНО. Черновик для оформления после фактического рассмотрения комиссией/организацией.", bold=True),
        ParagraphBlock("Исходные основания и ограничения зафиксированы в `defense_materials/evidence/registry.md`."),
        HeadingBlock("1. Проект акта апробации в пилотном учебном проекте"),
        ParagraphBlock(f"Объект рассмотрения: модели и программные средства сопровождения разработки на базе диссертации {m['author']} «{m['title']}» (снимок пилота {PILOT.checked_on}, `{PILOT.source_root}`, commit `{PILOT.source_commit}`, описание в § 4.5 диссертации). Детализированный черновик сохранён в `defense_materials/acts/01-pilot-review-draft.md`."),
        TableBlock(
            headers=("Проверяемое свойство", "Подтверждение / протокол", "Примечание об ограничениях"),
            col_widths=("40%", "30%", "30%"),
            rows=(
                ("Соответствие маркированных блоков спецификации", f"Установлено по коду / протокол {BLANK}", "Не заявляется универсальное ускорение труда без замеров"),
                ("Обнаружение расхождения и восстановление блока", f"Установлено по коду / протокол {BLANK}", "Ограничено одним учебным проектом"),
                ("Обнаружение нарушений правил Typst и повторная проверка", f"Протокол {BLANK}", "Конфигурация правил специфична для проекта"),
            ),
        ),
        HeadingBlock("2. Проект акта использования (внедрения) результатов исследования"),
        ParagraphBlock(f"Организация-получатель: {BLANK}. Подразделение: {BLANK}. Использованные результаты: методика выделения предметных понятий и ограничений (главы 2–3), инструменты `regen_from_spec` и `normocontrol` (подробный бланк — `defense_materials/acts/02-use-results-draft.md`)."),
        SignatureBlock(
            rows=(
                ("Уполномоченное лицо / Председатель комиссии", f"________________ / {BLANK} /   М.П."),
                ("Представитель участников / Автор", f"________________ / {m['author_short']} /"),
            )
        ),
    )
    return DossierDocument(
        "C01", "implementation-acts", "Внедрение и Роспатент",
        "Проекты акта апробации в пилотном проекте и акта использования результатов",
        "Единый комплект бланков для подтверждения апробации/использования",
        "п. 29 Приказа № 1093 (документы о внедрении — при наличии); реестр E01, E05–E10",
        blocks,
    )


def _doc_c02(ctx: DossierContext) -> DossierDocument:
    m = ctx.meta
    summary_rows: list[tuple[str, ...]] = []
    file_rows: list[tuple[str, ...]] = []
    abstract_blocks: list[DocBlock] = []
    for pkg in ctx.packages:
        summary_rows.append((
            pkg.slug,
            pkg.title,
            pkg.environment,
            f"{len(pkg.files)} файла ({pkg.total_lines} строк, {pkg.total_bytes} байт)",
            f"{len(pkg.abstract_text)} / 900 зн.",
        ))
        for item in pkg.files:
            file_rows.append((pkg.slug, item.path, str(item.lines), str(item.size_bytes), item.sha256[:16] + "…"))
        abstract_blocks.append(HeadingBlock(f"Реферат для заявки: {pkg.slug} ({len(pkg.abstract_text)} зн.)", level=3))
        abstract_blocks.append(ParagraphBlock(pkg.abstract_text))
        abstract_blocks.append(ParagraphBlock(f"Базовый черновик заявления: `{pkg.draft_app}`; черновик реферата: `{pkg.draft_abstract}`."))

    blocks: tuple[DocBlock, ...] = (
        ParagraphBlock(f"Заявитель / правообладатель (уточнить по форме РП): {BLANK}. Предполагаемый автор: {m['author']} (состав правообладателей и авторов подлежит документальному подтверждению до подачи). Статус: ЧЕРНОВИКИ, НЕ ПОДАНЫ В РОСПАТЕНТ."),
        HeadingBlock("1. Сводка регистрируемых программ для ЭВМ (живые замеры исходников)"),
        TableBlock(
            headers=("Код", "Название программы для ЭВМ", "Среда / зависимости", "Состав и объём исходников", "Длина реферата"),
            col_widths=("16%", "31%", "20%", "20%", "13%"),
            rows=tuple(summary_rows),
        ),
        HeadingBlock("2. Манифест идентифицируемых файлов и контрольных сумм SHA-256"),
        TableBlock(
            headers=("Программа", "Относительный путь в репозитории", "Строк", "Байт", "Префикс SHA-256"),
            col_widths=("17%", "41%", "9%", "12%", "21%"),
            rows=tuple(file_rows),
        ),
        HeadingBlock("3. Готовые рефераты для переноса в форму Роспатента (лимит ≤ 900 знаков)"),
        *abstract_blocks,
        SignatureBlock(rows=(("Представитель заявителя / Автор", f"________________ / {m['author_short']} /"), ("Дата формирования манифеста", m["preparation_date"]))),
    )
    return DossierDocument(
        "C02", "rospatent-applications", "Внедрение и Роспатент",
        "Проекты заявлений, рефератов (≤ 900 зн.) и манифестов программ для Роспатента",
        "Государственная регистрация 3 программ для ЭВМ в ФИПС (Роспатент)",
        "Приказ Минэкономразвития России от 05.04.2016 № 211, п. 30; ст. 1262 ГК РФ",
        blocks,
    )


DOCUMENT_BUILDERS = (
    _doc_a01, _doc_a02, _doc_a03, _doc_a04, _doc_a05, _doc_a06, _doc_a07, _doc_a08,
    _doc_b01, _doc_b02, _doc_b03, _doc_b04, _doc_b05, _doc_b06, _doc_b07, _doc_b08,
    _doc_b09, _doc_b10, _doc_b11,
    _doc_c01, _doc_c02,
)


def build_dossier_documents(ctx: DossierContext) -> tuple[DossierDocument, ...]:
    """Сформировать все 21 структурированный документ комплекта."""
    return tuple(builder(ctx) for builder in DOCUMENT_BUILDERS)


def render_index_markdown(ctx: DossierContext, docs: Sequence[DossierDocument]) -> str:
    """Собрать оглавление `defense_materials/generated/INDEX.md`."""
    stats = ctx.metrics["stats"]
    lines = [
        "# Автоматически сгенерированный комплект бумаг для аспирантуры и защиты",
        "",
        f"- Соискатель: **{ctx.meta['author']}** (`{ctx.meta['speciality_code']}` — {ctx.meta['speciality_name']})",
        f"- Научный руководитель: **{ctx.meta['supervisor_name']}** ({ctx.meta['supervisor_degree']}, {ctx.meta['supervisor_position']})",
        f"- Показатели диссертации: **{stats['pages']}** стр., **{stats['figures']}** рис., **{stats['tables']}** табл., **{stats['sources']}** источников",
        f"- Всего сформировано документов: **{len(docs)}** (Аспирантура: 8, Диссертационный совет и ВАК: 11, Внедрение и Роспатент: 2)",
        "",
        "Для подстановки фактических дат, номера совета, оппонентов, ведущей организации и списка публикаций отредактируйте `defense_materials/dossier_config.json` и запустите `./scripts/build_dossier.sh`.",
        "",
        "| Код | Категория | Документ | Основание | Файл |",
        "|---|---|---|---|---|",
    ]
    for doc in docs:
        filename = f"{doc.filename_stem}.md"
        lines.append(f"| `{doc.doc_id}` | {doc.category} | {doc.title} | {doc.norm_basis} | [{filename}]({filename}) |")
    return "\n".join(lines) + "\n"


def render_expected_markdown_bundle(
    ctx: DossierContext, docs: Sequence[DossierDocument]
) -> dict[str, str]:
    """Подготовить детерминированный набор `.md` файлов и `manifest.json`."""
    payloads: dict[str, str] = {f"{doc.filename_stem}.md": doc.to_markdown() for doc in docs}
    payloads["INDEX.md"] = render_index_markdown(ctx, docs)
    manifest = {
        "schema_version": 1,
        "preparation_date": ctx.meta["preparation_date"],
        "document_count": len(docs),
        "stats": ctx.metrics["stats"],
        "rospatent_abstracts": {
            pkg.slug: {"length": len(pkg.abstract_text), "total_bytes": pkg.total_bytes}
            for pkg in ctx.packages
        },
        "files": {
            name: hashlib.sha256(content.encode("utf-8")).hexdigest()
            for name, content in sorted(payloads.items())
        },
    }
    payloads["manifest.json"] = json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    return payloads


def check_generated_markdown(gen_dir: Path, expected: dict[str, str]) -> list[str]:
    """Проверить точное побайтовое соответствие `defense_materials/generated/`."""
    mismatches: list[str] = []
    if not gen_dir.is_dir():
        return [f"Отсутствует каталог {gen_dir}"]
    actual_names = {p.name for p in gen_dir.iterdir() if p.is_file()}
    for extra in sorted(actual_names - set(expected)):
        mismatches.append(f"Лишний файл в {gen_dir}: {extra}")
    for name, content in sorted(expected.items()):
        path = gen_dir / name
        if not path.is_file():
            mismatches.append(f"Отсутствует файл {path}")
            continue
        if path.read_text(encoding="utf-8") != content:
            mismatches.append(f"Содержимое не синхронизировано: {path}")
    return mismatches


def _run_tool(cmd: Sequence[str], cwd: Path) -> None:
    proc = subprocess.run(cmd, cwd=cwd, check=False, text=True, capture_output=True)
    if proc.returncode != 0:
        detail = proc.stderr.strip() or proc.stdout.strip() or f"exit {proc.returncode}"
        raise RuntimeError(f"Ошибка команды {' '.join(cmd)}: {detail}")


def _write_and_compile_artifacts(
    docs: Sequence[DossierDocument],
    ctx: DossierContext,
    gen_dir: Path,
    out_dir: Path,
) -> list[Path]:
    typst_dir = out_dir / "typst"
    pdf_dir = out_dir / "pdf"
    docx_dir = out_dir / "docx"
    for directory in (typst_dir, pdf_dir, docx_dir):
        directory.mkdir(parents=True, exist_ok=True)

    produced: list[Path] = []
    master_typst_parts = [
        DOSSIER_TYPST_PREAMBLE,
        "#align(center)[\n"
        "  #v(2.5cm)\n"
        f"  #text(size: 11pt)[{typst_escape(ctx.meta['ministry'])}] \\\n"
        f"  #text(size: 12pt, weight: \"bold\")[{typst_escape(ctx.meta['organization_full'])}]\n"
        "  #v(2.2cm)\n"
        "  #text(size: 17pt, weight: \"bold\")[ПОЛНЫЙ КОМПЛЕКТ ДОКУМЕНТОВ ДЛЯ АСПИРАНТУРЫ И ЗАЩИТЫ ДИССЕРТАЦИИ]\n"
        "  #v(1cm)\n"
        f"  #text(size: 12pt)[Соискатель: *{typst_escape(ctx.meta['author'])}*] \\\n"
        f"  #text(size: 11pt)[Специальность {typst_escape(ctx.meta['speciality_code'])} — {typst_escape(ctx.meta['speciality_name'])}] \\\n"
        f"  #text(size: 11pt)[Тема: «{typst_escape(ctx.meta['title'])}»] \\\n"
        f"  #text(size: 11pt)[Дата сборки: {typst_escape(ctx.meta['preparation_date'])} · Документов в комплекте: {len(docs)}]\n"
        "]\n"
        "#pagebreak()\n"
        "#outline(title: \"СОДЕРЖАНИЕ КОМПЛЕКТА ДОКУМЕНТОВ\", depth: 1)\n",
    ]
    master_md_parts = [render_index_markdown(ctx, docs).strip()]

    for doc in docs:
        typ_path = typst_dir / f"{doc.filename_stem}.typ"
        pdf_path = pdf_dir / f"{doc.filename_stem}.pdf"
        docx_path = docx_dir / f"{doc.filename_stem}.docx"
        md_path = gen_dir / f"{doc.filename_stem}.md"

        typ_path.write_text(doc.to_typst(), encoding="utf-8")
        _run_tool(["typst", "compile", "--root", str(out_dir), str(typ_path), str(pdf_path)], out_dir)
        _run_tool(["pandoc", "-f", "gfm", "-t", "docx", str(md_path), "-o", str(docx_path)], out_dir)
        produced.extend((pdf_path, docx_path))

        master_typst_parts.append("#pagebreak()\n" + doc.to_typst_body(outlined=True))
        master_md_parts.append(doc.to_markdown().strip())

    master_typ = typst_dir / "00-master-pack.typ"
    master_pdf = out_dir / "aspirantura-and-defense-pack.pdf"
    master_md = typst_dir / "00-master-pack.md"
    master_docx = out_dir / "aspirantura-and-defense-pack.docx"

    master_typ.write_text("\n".join(master_typst_parts), encoding="utf-8")
    master_md.write_text("\n\n---\n\n".join(master_md_parts) + "\n", encoding="utf-8")
    _run_tool(["typst", "compile", "--root", str(out_dir), str(master_typ), str(master_pdf)], out_dir)
    _run_tool(["pandoc", "-f", "gfm", "-t", "docx", "--toc", str(master_md), "-o", str(master_docx)], out_dir)
    produced.extend((master_pdf, master_docx))
    return produced


def generate_dossier(
    root: Path,
    *,
    config_path: Path | None = None,
    generated_dir: Path | None = None,
    build_dir: Path | None = None,
    markdown_only: bool = False,
    check: bool = False,
    max_abstract_chars: int = DEFAULT_MAX_ABSTRACT_CHARS,
) -> dict[str, Any]:
    """Сгенерировать или проверить весь комплект бумаг аспирантуры и защиты."""
    root = Path(root).resolve()
    gen_dir = Path(generated_dir) if generated_dir is not None else root / "defense_materials" / "generated"
    out_dir = Path(build_dir) if build_dir is not None else root / "build" / "dossier"

    ctx = build_dossier_context(root, config_path=config_path, max_abstract_chars=max_abstract_chars)
    docs = build_dossier_documents(ctx)
    expected = render_expected_markdown_bundle(ctx, docs)

    if check:
        mismatches = check_generated_markdown(gen_dir, expected)
        return {
            "mode": "check",
            "documents": len(docs),
            "mismatches": mismatches,
            "ok": not mismatches,
        }

    gen_dir.mkdir(parents=True, exist_ok=True)
    for stale in list(gen_dir.iterdir()):
        if stale.is_file() and stale.name not in expected:
            stale.unlink()
    for name, content in expected.items():
        (gen_dir / name).write_text(content, encoding="utf-8")

    artifacts: list[Path] = []
    if not markdown_only:
        artifacts = _write_and_compile_artifacts(docs, ctx, gen_dir, out_dir)

    return {
        "mode": "generate",
        "documents": len(docs),
        "generated_dir": str(gen_dir),
        "build_dir": str(out_dir),
        "artifacts": [str(path) for path in artifacts],
        "ok": True,
    }


def main(argv: Sequence[str] | None = None) -> int:
    """Точка входа CLI: `python3 -m tools.thesis_dsl.dossier`."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--config", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--markdown-only", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)

    result = generate_dossier(
        args.root,
        config_path=args.config,
        build_dir=args.output_dir,
        markdown_only=args.markdown_only,
        check=args.check,
    )
    if args.check:
        if not result["ok"]:
            for item in result["mismatches"]:
                print(item, file=sys.stderr)
            return 1
        print(f"OK: комплект документов актуален ({result['documents']} документов).")
        return 0

    print(
        f"Сформировано документов: {result['documents']} -> {result['generated_dir']}"
        + (f"; собрано PDF/DOCX: {len(result['artifacts'])} в {result['build_dir']}" if not args.markdown_only else "")
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
