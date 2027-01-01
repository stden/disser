"""Явная DOCX-проекция данных DSL; произвольный Typst не исполняется."""

import argparse
import ast
import json
import math
import re
import shutil
import subprocess
import tempfile
from dataclasses import asdict
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from .citations import BIBLIOGRAPHY
from .education import NUMERIC_FINDINGS
from .generation import _education_projection, flatten_metrics
from .loyalty import BASE_RULE, UPDATED_RULE
from .metrics import load_metrics
from .passport import METADATA

NATIVE = {"align", "figure", "grid", "h", "heading", "image", "include", "link", "pagebreak",
          "raw", "set", "show", "table", "text", "v"}
IMPORTS = {"metrics.typ", "education.typ", "loyalty-parameters.typ", "citations.typ"}
STATIC_PROJECTIONS = {"generated/loyalty.typ", "generated/loyalty-updated.typ", "generated/taxonomy.typ",
                      *(f"generated/passport/{name}.typ" for name in ("goal-tasks", "tasks", "novelty", "positions"))}
ALIASES = {"base-rule": "base_rule", "updated-rule": "updated_rule",
           "series1-min-p": "series1_min_p", "dsl-task-results": "dsl_task_results"}


def compiler_references(root, entry):
    """Получить настоящие ref из компилятора, включая функции нумерации цели."""
    root, entry = Path(root).resolve(), Path(entry)
    if entry.is_absolute() or ".." in entry.parts:
        raise ValueError("Главный файл DOCX должен находиться внутри корня")
    source = '#include ' + json.dumps("/" + entry.as_posix()) + '''
#pagebreak()
#set page(paper: "a4", margin: 10mm)
#set text(font: "DejaVu Sans", size: 9pt)
#context {
  for target in query(figure).filter(item => item.label != none) {
    [DSLREF #str(target.label) #ref(target.label, supplement: none) ENDREF #linebreak()]
    [DSLFULL #str(target.label) #ref(target.label) ENDFULL #linebreak()]
  }
}
'''
    with tempfile.TemporaryDirectory(prefix="docx-references-") as temporary:
        pdf = Path(temporary)/"references.pdf"
        compiled = subprocess.run(["typst", "compile", "--root", str(root), "-", str(pdf)],
                                  input=source, text=True, capture_output=True, timeout=120)
        if compiled.returncode:
            raise ValueError(f"Не получены номера ссылок Typst для {entry}: {compiled.stderr.strip()}")
        rendered = subprocess.run(["pdftotext", str(pdf), "-"], text=True, capture_output=True, check=True, timeout=30).stdout
    numbers = dict(re.findall(r"DSLREF\s+((?:fig|tab):[\w:-]+)\s+([^\r\n]+?)\s+ENDREF", rendered))
    defaults = dict(re.findall(r"DSLFULL\s+((?:fig|tab):[\w:-]+)\s+([^\r\n]+?)\s+ENDFULL", rendered))
    if numbers.keys() != defaults.keys():
        raise ValueError(f"Неполная карта ссылок из компилятора: {entry}")
    return {label: {"number": number.strip(), "default": defaults[label].strip()} for label, number in numbers.items()}


def projection_context(root):
    metrics = load_metrics(Path(root))
    results = [tuple(map(int, result["K_C_dsl"].split("/")))
               for result in metrics["series2"]["by_task"].values()]
    education, _ = _education_projection()
    marker = "#let education-competency-table() = ["
    if marker not in education or not education.rstrip().endswith("]"):
        raise ValueError("Неизвестный формат проекции таблицы компетенций")
    return {
        "root": Path(root).resolve(), "metrics": flatten_metrics(metrics),
        "education": {item.key: item.value for item in NUMERIC_FINDINGS},
        "education_table": education.split(marker, 1)[1].rstrip()[:-1],
        "citations": {item.source_id: item.number for item in BIBLIOGRAPHY},
        "bindings": {"metrics": metrics, "stats": metrics["stats"],
                     "base_rule": asdict(BASE_RULE), "updated_rule": asdict(UPDATED_RULE),
                     "series1_min_p": min(pair["p_mcnemar"] for pair in metrics["series1"]["pairs"].values()),
                     "dsl_task_results": results},
        "computed": {"calc.min(..dsl-task-results.map(result=>result.first()))": min(row[0] for row in results)},
    }


def _number(value, digits=None):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"Ожидалось конечное число, получено {value!r}")
    number = Decimal(str(value))
    if digits is not None:
        if type(digits) is not int or not 0 <= digits <= 12:
            raise ValueError("digits должен быть целым от 0 до 12")
        number = number.quantize(Decimal(10) ** -digits, rounding=ROUND_HALF_UP)
    text = format(number, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text.replace(".", ",")


def _call_value(node, bindings):
    args = [_value(argument, bindings) for argument in node.args]
    if isinstance(node.func, ast.Name) and node.func.id == "str" and len(args) == 1:
        return str(args[0])
    if not isinstance(node.func, ast.Attribute):
        raise ValueError("Неподдержанный вызов DOCX")
    method = node.func.attr
    if isinstance(node.func.value, ast.Name) and node.func.value.id == "calc":
        if method == "floor" and len(args) == 1:
            return math.floor(args[0])
        raise ValueError(f"Неподдержанная операция calc: {method}")
    value = _value(node.func.value, bindings)
    if isinstance(value, dict) and method == "at" and len(args) == 1:
        return value[args[0]]
    if isinstance(value, (dict, list, tuple)) and method == "len" and not args:
        return len(value)
    if isinstance(value, (list, tuple)) and method in ("first", "last") and not args:
        return value[0 if method == "first" else -1]
    if isinstance(value, str) and method == "replace" and len(args) == 2:
        return value.replace(*args)
    raise ValueError(f"Неподдержанный метод DOCX: {method}")


def _value(node, bindings):
    if isinstance(node, ast.Constant) and type(node.value) in (str, int, float):
        return node.value
    if isinstance(node, ast.Name) and node.id in bindings:
        return bindings[node.id]
    if isinstance(node, ast.Attribute):
        value = _value(node.value, bindings)
        if isinstance(value, dict) and node.attr in value:
            return value[node.attr]
    if isinstance(node, ast.Subscript):
        value, key = _value(node.value, bindings), _value(node.slice, bindings)
        if isinstance(value, dict) and key in value:
            return value[key]
    if isinstance(node, ast.BinOp):
        left, right = _value(node.left, bindings), _value(node.right, bindings)
        if isinstance(node.op, ast.Add) and isinstance(left, str) and isinstance(right, str):
            return left + right
        if type(left) not in (int, float) or type(right) not in (int, float):
            raise ValueError("Арифметика DOCX требует числовые операнды")
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            return left / right
    if isinstance(node, ast.Call) and not node.keywords:
        return _call_value(node, bindings)
    raise ValueError(f"Неподдержанное выражение DOCX: {ast.dump(node)}")


def expression_value(expression, context):
    compact = re.sub(r"\s+", "", expression)
    if compact in context["computed"]:
        return context["computed"][compact]
    for source, target in ALIASES.items():
        expression = re.sub(r"\b" + re.escape(source) + r"\b", target, expression)
    expression = re.sub(r"\.pass\b", '["pass"]', expression)
    try:
        return _value(ast.parse(expression.strip(), mode="eval").body, context["bindings"])
    except (SyntaxError, KeyError, TypeError, IndexError, ZeroDivisionError) as error:
        raise ValueError(f"Не раскрыто выражение DOCX: {expression}") from error


def _group_end(text, start):
    closing = {"(": ")", "[": "]", "{": "}"}[text[start]]
    position = start + 1
    while position < len(text):
        char = text[position]
        if char == '"':
            match = re.match(r'"(?:\\.|[^"\\])*"', text[position:])
            if match is None:
                break
            position += len(match[0])
        elif char in "([{":
            position = _group_end(text, position)
        elif char == closing:
            return position + 1
        else:
            position += 1
    raise ValueError("Незакрытое выражение проекции DOCX")


def _expression_end(text, start):
    position = start
    while position < len(text):
        match = re.match(r"[\w.-]+", text[position:])
        if match:
            position += len(match[0])
        elif text[position] == "(":
            position = _group_end(text, position)
        else:
            break
    while position > start and text[position-1] == ".":
        position -= 1
    return position


def _arguments(source):
    try:
        call = ast.parse("helper(" + re.sub(r"\bdigits\s*:", "digits=", source) + ")", mode="eval").body
        args = [ast.literal_eval(argument) for argument in call.args]
        kwargs = {keyword.arg: ast.literal_eval(keyword.value) for keyword in call.keywords}
        return args, kwargs
    except (SyntaxError, ValueError) as error:
        raise ValueError(f"Неизвестные аргументы helper DOCX: {source}") from error


def _helper(name, source, context):
    args, kwargs = _arguments(source)
    if name in {"metric", "education-metric", "p-value"}:
        allowed_options = {"digits"} if name == "metric" else set()
        if len(args) != 1 or not isinstance(args[0], str) or set(kwargs) - allowed_options:
            raise ValueError(f"Неизвестные аргументы {name}")
        values = context["education" if name == "education-metric" else "metrics"]
        if args[0] not in values:
            raise ValueError(f"Нет значения {name}: {args[0]}")
        value = values[args[0]]
        if name == "p-value" and 0 < value < 0.001:
            exponent = math.floor(math.log10(value))
            return _number(value / 10**exponent, 2) + f" $times 10^({exponent})$"
        return _number(value, 3 if name == "p-value" else kwargs.get("digits"))
    if name == "education-competency-table" and not args and not kwargs:
        return context["education_table"]
    if name == "source-anchor" and len(args) == 1 and not kwargs and args[0] in context["citations"]:
        return ""
    if name == "source-cite" and args and not kwargs:
        missing = [identifier for identifier in args if identifier not in context["citations"]]
        if missing:
            raise ValueError(f"Неизвестный источник: {missing}")
        return "[" + ", ".join(map(str, sorted({context["citations"][identifier] for identifier in args}))) + "]"
    raise ValueError(f"Неизвестный helper DOCX: {name}")


def _protected_end(text, position):
    protected = re.match(r'https?://[^\s]+|\\.|//[^\n]*|/\*[\s\S]*?\*/|`+|"(?:\\.|[^"\\])*"', text[position:])
    if protected is None:
        return None
    end = position + len(protected[0])
    if not protected[0].startswith("`"):
        return end
    closing = text.find(protected[0], end)
    if closing < 0:
        raise ValueError("Незакрытый пример DOCX")
    return closing + len(protected[0])


def _reference(label, context):
    if label not in context["references"]:
        raise ValueError(f"Нет номера ссылки в скомпилированном документе: {label}")
    return context["references"][label]


def project_text(text, context):
    """Раскрыть известные DSL-вставки, сохранив статическую Typst-разметку."""
    out, position = [], 0
    while position < len(text):
        end = _protected_end(text, position)
        if end is not None:
            out.append(text[position:end])
            position = end
            continue
        reference = re.match(r"@((?:fig|tab):[\w:-]+)", text[position:])
        if reference and "references" in context:
            label = reference[1]
            end = position + len(reference[0])
            actual = _reference(label, context)
            if text[end:end+1] == "[":
                closing = _group_end(text, end)
                out.append(text[end+1:closing-1] + "~" + actual["number"])
                end = closing
            else:
                out.append(actual["default"])
            position = end
            continue
        if text[position:position+2] == "#(":
            end = _group_end(text, position+1)
            out.append(_number(expression_value(text[position+2:end-1], context)))
            position = end
            continue
        match = re.match(r"#([A-Za-z][\w-]*)", text[position:])
        if match is None:
            out.append(text[position])
            position += 1
            continue
        name = match[1]
        start = position + len(match[0])
        if name == "import":
            end = text.find("\n", start)
            end = len(text) if end < 0 else end
            imported = re.match(r'\s+"([^"]+)"\s*:', text[start:end])
            if imported is None or Path(imported[1]).name not in IMPORTS or "generated/" not in imported[1]:
                raise ValueError(f"Неизвестный import DOCX: {text[position:end]}")
            position = end
            continue
        if name == "let":
            declaration = text[start:].lstrip()
            if declaration.startswith("plural("):
                opening = text.index("{", start)
                position = _group_end(text, opening)
            elif re.match(r"(?:stats|series1-min-p|dsl-task-results)\s*=", declaration):
                position = text.find("\n", start)
                position = len(text) if position < 0 else position
            else:
                raise ValueError(f"Неизвестное объявление DOCX: {declaration[:70]}")
            continue
        if name == "metadata":
            position = _group_end(text, start)
            continue
        if name == "plural":
            end = _group_end(text, start)
            args = re.fullmatch(r'\s*(stats\.\w+)\s*,\s*\[([^]]*)\]\s*,\s*\[([^]]*)\]\s*,\s*\[([^]]*)\]\s*', text[start+1:end-1])
            if args is None:
                raise ValueError("Неизвестное склонение DOCX")
            count = expression_value(args[1], context)
            form = 1 if count % 10 == 1 and count % 100 != 11 else 2 if 2 <= count % 10 <= 4 and not 12 <= count % 100 <= 14 else 3
            out.append(args[form+1])
            position = end
            continue
        if name in {"metric", "p-value", "education-metric", "education-competency-table", "source-cite", "source-anchor"}:
            end = _group_end(text, start)
            out.append(_helper(name, text[start+1:end-1], context))
            position = end
            continue
        if name == "raw" and text[start:].startswith('("начислять если сумма > " +'):
            end = _group_end(text, start)
            expression = text[start+1:end-1].split(', lang:', 1)[0]
            out.append("```text\n" + expression_value(expression, context) + "\n```")
            position = end
            continue
        if name in {"metrics", "stats", "base-rule", "updated-rule", "dsl-task-results", "calc", "str"}:
            end = _expression_end(text, position+1)
            value = expression_value(text[position+1:end], context)
            out.append(value if isinstance(value, str) else _number(value))
            position = end
            continue
        if name == "figure" and "references" in context:
            end = _group_end(text, start)
            label = re.match(r"\s*<((?:fig|tab):[\w:-]+)>", text[end:])
            body = text[start+1:end-1]
            caption = re.search(r"\bcaption\s*:\s*\[", body)
            if label and caption:
                actual = _reference(label[1], context)
                body = body[:caption.end()] + actual["default"] + ". " + body[caption.end():]
            out.append("#figure(" + project_text(body, context) + ")")
            position = end
            continue
        if name not in NATIVE:
            raise ValueError(f"Неизвестный helper DOCX: {name}")
        out.append(match[0])
        position = start
    return "".join(out)


def prepare_tree(root, stage):
    from tools.pandoc_preprocess import preprocess

    context = projection_context(root)
    for relative in ("typst", "generated"):
        shutil.copytree(Path(root)/relative, Path(stage)/relative)
    context["root"] = Path(stage).resolve()
    paths = [*Path(stage).glob("typst/parts/**/*.typ"), *Path(stage).glob("typst/autoref/**/*.typ"),
             *(Path(stage)/relative for relative in STATIC_PROJECTIONS if (Path(stage)/relative).is_file())]
    for path in paths:
        if path.name == "cover.typ":
            continue
        source = path.read_text(encoding="utf-8")
        for relative in re.findall(r'#include\s+"([^"]+)"', source):
            included = (Path(stage)/relative.lstrip("/") if relative.startswith("/") else path.parent/relative).resolve()
            if not included.is_relative_to(context["root"]):
                raise ValueError(f"Включение DOCX вне корня: {relative}")
            relative_path = included.relative_to(context["root"]).as_posix()
            if relative_path.startswith("generated/") and relative_path not in STATIC_PROJECTIONS:
                raise ValueError(f"Неизвестная проекция DOCX: {relative}")
        def inline_include(match, path=path):
            relative = match[1]
            included = (path.parent / relative).resolve()
            if not included.is_relative_to(context["root"] / "generated") or included.name not in {"loyalty.typ", "loyalty-updated.typ", "taxonomy.typ"}:
                raise ValueError(f"Неизвестное встроенное включение DOCX: {relative}")
            content = included.read_text(encoding="utf-8")
            content = re.sub(r"(?m)^//[^\n]*\n?", "", content).strip()
            content = re.sub(r"(?m)^#set[^\n]*\n?", "", content).strip()
            if not content.startswith("#table("):
                raise ValueError(f"Встроенная проекция DOCX должна быть статической таблицей: {relative}")
            return preprocess(content.removeprefix("#"))
        source = re.sub(r'\{\s*include\s+"([^"]+)"\s*\}', inline_include, source)
        try:
            projected = project_text(source, context)
        except ValueError as error:
            raise ValueError(f"{path.relative_to(stage)}: {error}") from error
        path.write_text(preprocess(projected), encoding="utf-8")
    return context


def build_documents(root, output_dir):
    from tools.pandoc_preprocess import build_docx

    root, output_dir = Path(root).resolve(), Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="thesis-docx-") as temporary:
        stage = Path(temporary)
        context = prepare_tree(root, stage)
        entries = {
            "disser": ["parts/introduction", "parts/section1", "parts/section2", "parts/section3", "parts/section4",
                       "parts/conclusion", "parts/abbreviations", "parts/bibliography", "parts/appendix-a"],
            "autoref": ["autoref/general", "autoref/content", "autoref/conclusion", "autoref/publications"],
        }
        for name, parts in entries.items():
            entry = stage / "typst" / ("docx-" + name + ".typ")
            text = "= " + METADATA.title + "\n\n"
            if name == "autoref":
                text += "Автореферат диссертации на соискание учёной степени кандидата технических наук\n\n"
            text += "".join(f'#include "{part}.typ"\n' for part in parts)
            entry.write_text(text, encoding="utf-8")
            context["references"] = compiler_references(root, "typst/" + name + ".typ")
            build_docx(entry, output_dir / (name + ".docx"), stage/"typst/figures", root=stage,
                       rewrite=lambda source: project_text(source, context))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output-dir", type=Path, default=Path("build"))
    args = parser.parse_args()
    build_documents(args.root, args.output_dir)


if __name__ == "__main__":
    main()
