"""Структурная интроспекция через Typst 0.15 eval/query, без разбора разметки."""

import json
from pathlib import Path
import re
import subprocess
import unicodedata
import xml.etree.ElementTree as ET


LAYOUT_QUERY = '''(
  headings: query(heading).map(e => e.fields() + (page: e.location().page())),
  figures: query(figure).map(e => e.fields() + (page: e.location().page())),
  refs: query(ref).map(e => e.fields()),
  metadata: query(metadata).map(e => e.value),
  enums: query(enum).map(e => e.fields() + (page: e.location().page())),
)'''


def _evaluate(root, entry, expression, source=None):
    result = subprocess.run(["typst", "eval", "--root", str(root), "--in", str(entry), expression],
                            input=source, text=True, capture_output=True, cwd=root)
    if result.returncode:
        raise ValueError(result.stderr.strip())
    return json.loads(result.stdout)


def query_document(root: Path, entry: str) -> dict:
    root = Path(root).resolve()
    relative = Path(entry)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Главный файл должен находиться внутри корня проекта")
    result = _evaluate(root, root / relative, LAYOUT_QUERY)
    include = json.dumps("/" + relative.as_posix())
    source = '#include ' + include + '\n#context [#metadata(here().page()) <dsl-page-count>]\n'
    result["pages"] = _evaluate(root, "-", 'query(<dsl-page-count>).first().value', source)
    return result


def render_figure_pages(root, entry, layout, output_dir):
    pages = sorted({figure["page"] for figure in layout.get("figures", ())})
    if not pages:
        return ()
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(["typst", "compile", "--root", str(Path(root).resolve()), "--format", "png",
                             "--pages", ",".join(map(str, pages)), str(Path(root) / entry),
                             str(output_dir / "page-{p}.png")], capture_output=True, text=True)
    if result.returncode:
        raise ValueError(result.stderr.strip())
    return tuple(sorted(output_dir.glob("*.png")))


def _pdf_text(root, entry, pdf):
    pdf.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["typst", "compile", "--root", str(root), str(entry), str(pdf)],
                   check=True, capture_output=True, text=True)
    result = subprocess.run(["pdftotext", "-nopgbrk", str(pdf), "-"],
                            check=True, capture_output=True, text=True)
    return _normalized_text(result.stdout)


def _normalized_text(text):
    text = re.sub(r"(?m)^\s*\d+\s*$", "", text)
    # Различия переноса и лигатур не являются изменениями формулировки.
    return re.sub(r"[\s\u00ad‐-]+", "", unicodedata.normalize("NFKC", text))


def _passport_regions(root, entry):
    expression = '''query(metadata).filter(e => type(e.value) == dictionary and
      e.value.at("thesis_dsl", default: none) in ("passport", "passport-boundary"))
      .map(e => (value: e.value, location: e.location().position()))'''
    marks = _evaluate(root, root/entry, expression)
    regions, opened = [], {}
    for mark in marks:
        value, location = mark["value"], mark["location"]
        name = value["block"]
        if value["thesis_dsl"] == "passport-boundary":
            if name in opened:
                raise ValueError(f"Вложенные начала блока паспорта: {name}")
            opened[name] = location
        elif name in opened:
            regions.append((name, opened.pop(name), location))
        else:
            raise ValueError(f"Нет начальной границы блока паспорта: {name}")
    if opened:
        raise ValueError(f"Нет конечной границы блока паспорта: {sorted(opened)}")
    return regions


def _region_text(pages, start, end):
    lines = []
    for page_number in range(start["page"], end["page"]+1):
        for line in pages[page_number-1].iter("{http://www.w3.org/1999/xhtml}line"):
            selected = []
            for word in line:
                middle = (float(word.attrib["yMin"]) + float(word.attrib["yMax"]))/2
                if page_number == start["page"] and middle < float(start["y"].removesuffix("pt")):
                    continue
                if page_number == end["page"] and middle >= float(end["y"].removesuffix("pt")):
                    continue
                selected.append(word.text or "")
            lines.append(" ".join(selected))
    return _normalized_text("\n".join(lines))


def visible_passport(root, entry, blocks, output_dir):
    """Проверить каждое видимое вхождение между независимыми PDF-границами."""
    root, output_dir = Path(root).resolve(), Path(output_dir)
    pdf = output_dir/"actual.pdf"
    _pdf_text(root, root/entry, pdf)
    result = subprocess.run(["pdftotext", "-bbox-layout", str(pdf), "-"],
                            capture_output=True, text=True, check=True)
    pages = list(ET.fromstring(result.stdout).iter("{http://www.w3.org/1999/xhtml}page"))
    regions = _passport_regions(root, entry)
    matches = {name: False for name in blocks}
    for name, block in blocks.items():
        source = output_dir/f"canonical-{name}.typ"
        source.write_text('#set text(lang: "ru", hyphenate: false)\n' + block, encoding="utf-8")
        expected = _pdf_text(output_dir, source, output_dir/f"canonical-{name}.pdf")
        occurrences = [_region_text(pages, start, end) for block_name, start, end in regions if block_name == name]
        matches[name] = bool(expected) and bool(occurrences) and all(expected == text for text in occurrences)
    return matches


def content_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(map(content_text, content))
    if not isinstance(content, dict):
        return ""
    if content.get("func") == "space":
        return " "
    if "text" in content:
        return content["text"]
    return content_text(content.get("body", content.get("children", ())))


def bibliography_entries(layout):
    starts = [heading["page"] for heading in layout.get("headings", ())
              if "СПИСОК ЛИТЕРАТУРЫ" in content_text(heading.get("body"))]
    if not starts:
        return ()
    start = min(starts)
    following = [heading["page"] for heading in layout.get("headings", ())
                 if heading.get("level") == 1 and heading["page"] > start]
    end = min(following, default=layout["pages"] + 1)
    return tuple(content_text(child.get("body"))
                 for enumeration in layout.get("enums", ()) if start <= enumeration["page"] < end
                 for child in enumeration.get("children", ()))
