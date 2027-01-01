#!/usr/bin/env python3
"""Самостоятельный текстовый синтаксис ADSL-K и трансляция без изменения AST.

    python3 adsl_k_text.py from-json program.json
    python3 adsl_k_text.py to-json program.adslk
    python3 adsl_k_text.py check program.adslk
    python3 adsl_k_text.py run program.adslk [каталог_данных]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Транслятор не импортирует pandas; проверка и исполнение используют прежний ADSL-K.
TOKEN = re.compile(r'"(?:[^"\\\n]|\\.)*"|(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?|[^\W\d]\w*|==|!=|>=|<=|[=><+*/(),\[\]-]', re.UNICODE)
IDENTIFIER = re.compile(r"[^\W\d]\w*\Z", re.UNICODE)
PRECEDENCE = {"==": 1, "!=": 1, ">": 1, ">=": 1, "<": 1, "<=": 1, "+": 2, "-": 2, "*": 3, "/": 3}
FUNCTIONS = {"round", "abs", "if", "change_pct", "share_pct"}
CONDITIONS = {"==", "!=", ">", ">=", "<", "<=", "in", "in_set", "above_threshold"}
LITERALS = {"true": True, "false": False, "null": None, "NaN": float("nan"), "Infinity": float("inf")}
RESERVED = set(LITERALS) | {"column", "output"}


class TextSyntaxError(ValueError):
    """Синтаксическая ошибка с номером строки и позиции."""


def _tokens(line: str, number: int) -> list[tuple[str, int]]:
    tokens = []
    position = 0
    while position < len(line):
        if line[position].isspace():
            position += 1
            continue
        if line[position] == "#":
            break
        match = TOKEN.match(line, position)
        if match is None:
            raise TextSyntaxError(f"строка {number}, позиция {position + 1}: недопустимый символ")
        tokens.append((match.group(), position + 1))
        position = match.end()
    return tokens


class _Statement:
    """Курсор одной строки; выражения разбираются с обычным приоритетом операций."""

    def __init__(self, tokens: list[tuple[str, int]], number: int):
        self.tokens = tokens
        self.number = number
        self.index = 0

    def error(self, message: str):
        position = self.tokens[self.index][1] if self.index < len(self.tokens) else self.tokens[-1][1] + len(self.tokens[-1][0])
        raise TextSyntaxError(f"строка {self.number}, позиция {position}: {message}")

    def peek(self) -> str:
        return self.tokens[self.index][0] if self.index < len(self.tokens) else ""

    def take(self) -> str:
        token = self.peek()
        if not token:
            self.error("неожиданный конец команды")
        self.index += 1
        return token

    def accept(self, token: str) -> bool:
        if self.peek() != token:
            return False
        self.index += 1
        return True

    def expect(self, token: str):
        if not self.accept(token):
            self.error(f"ожидалось {token!r}")

    def name(self) -> str:
        token = self.take()
        if token.startswith('"'):
            try:
                return json.loads(token)
            except ValueError:
                self.error("некорректная строка")
        if not IDENTIFIER.fullmatch(token):
            self.error("ожидалось имя или строка в двойных кавычках")
        return token

    def items(self, parse_item) -> list:
        self.expect("(")
        values = []
        if self.accept(")"):
            return values
        values.append(parse_item())
        while self.accept(","):
            values.append(parse_item())
        self.expect(")")
        return values

    def assignments(self, parse_value) -> dict:
        values = {}
        if self.accept("("):
            self.expect(")")
            return values
        while True:
            name = self.name()
            if name in values:
                self.error(f"повторное определение столбца {name!r}")
            self.expect("=")
            values[name] = parse_value()
            if not self.accept(","):
                return values

    def literal(self):
        if self.accept("["):
            values = []
            if not self.accept("]"):
                values.append(self.literal())
                while self.accept(","):
                    values.append(self.literal())
                self.expect("]")
            return values
        negative = self.accept("-")
        token = self.take()
        try:
            value = LITERALS[token] if token in LITERALS else json.loads(token)
        except ValueError:
            self.error("ожидалась строка, число или список констант")
        if negative:
            if type(value) not in {int, float}:
                self.error("минус допустим только перед числом")
            value = -value
        return value

    def expression(self, minimum=0):
        left = self.atom()
        while self.peek() in PRECEDENCE and PRECEDENCE[self.peek()] >= minimum:
            operator = self.take()
            right = self.expression(PRECEDENCE[operator] + 1)
            left = {"op": operator, "args": [left, right]}
        return left

    def atom(self):
        if self.accept("("):
            expression = self.expression()
            self.expect(")")
            return expression
        token = self.peek()
        if token not in LITERALS and IDENTIFIER.fullmatch(token):
            name = self.take()
            if name == "column":
                self.expect("(")
                column = self.name()
                self.expect(")")
                return {"col": column}
            if self.peek() != "(":
                return {"col": name}
            if name not in FUNCTIONS:
                self.error(f"неизвестная функция выражения {name!r}")
            return {"op": name, "args": self.items(self.expression)}
        return self.literal()

    def condition(self) -> dict:
        column, operator = self.name(), self.take()
        if operator not in CONDITIONS:
            self.error(f"неизвестное условие {operator!r}")
        if operator in {"in_set", "above_threshold"}:
            value = self.name()
        else:
            value = self.literal()
        return {"col": column, "op": operator, "value": value}

    def aggregate(self) -> list:
        function = self.name()
        self.expect("(")
        column = self.name()
        self.expect(")")
        return [function, column]

    def sort_item(self) -> list:
        column, direction = self.name(), self.take()
        if direction not in {"asc", "desc"}:
            self.error("порядок должен быть asc или desc")
        return [column, direction]

    def window(self) -> dict:
        spec = {"fn": self.name()}
        self.expect("(")
        if not self.accept(")"):
            spec["col"] = self.name()
            self.expect(")")
        if self.accept("partition"):
            spec["partition"] = self.items(self.name)
        if self.accept("order"):
            spec["order"] = self.items(self.sort_item)
        return spec

    def select_item(self):
        if self.accept("column"):
            self.expect("(")
            column = self.name()
            self.expect(")")
            item = {"col": column}
        else:
            column = self.name()
            item = column
        if self.accept("as"):
            return {"col": column, "as": self.name()}
        return item

    def operation(self, kind: str) -> dict:
        if kind == "join":
            parameters = {"left": self.name()}
            self.expect("with")
            parameters["right"] = self.name()
            if self.accept("on"):
                parameters["on"] = self.items(self.name)
            if self.accept("how"):
                parameters["how"] = self.name()
            return parameters
        parameters = {"table": self.name()}
        if kind == "filter":
            self.expect("where")
            parameters["where"] = [self.condition()]
            while self.accept("and"):
                parameters["where"].append(self.condition())
        elif kind == "group":
            if self.accept("by"):
                parameters["by"] = self.items(self.name)
            self.expect("aggregate")
            parameters["agg"] = self.assignments(self.aggregate)
        elif kind in {"derive", "window"}:
            parameters["cols"] = self.assignments(self.expression if kind == "derive" else self.window)
        elif kind == "metric":
            parameters["name"] = self.name()
            if self.accept("column"):
                parameters["col"] = self.name()
        elif kind == "select":
            parameters["columns"] = self.items(self.select_item)
        else:
            self.error(f"неизвестная операция {kind!r}")
        return parameters

    def output(self) -> dict:
        parameters = {"table": self.name()}
        if self.peek() == "(":
            parameters["columns"] = self.items(self.name)
        if self.accept("sort"):
            parameters["sort"] = self.items(self.sort_item)
        if self.accept("limit"):
            limit = self.literal()
            if limit is not None and type(limit) is not int:
                self.error("limit должен быть целым числом или null")
            parameters["limit"] = limit
        return parameters


def parse_program(source: str) -> dict:
    """Разобрать команды в исходный AST; статическую проверку выполняет adsl_k.check."""
    program = {"steps": []}
    for number, line in enumerate(source.splitlines(), 1):
        tokens = _tokens(line, number)
        if not tokens:
            continue
        statement = _Statement(tokens, number)
        if "output" in program:
            statement.error("после output команды недопустимы")
        if statement.accept("output"):
            program["output"] = statement.output()
        else:
            target = statement.name()
            statement.expect("=")
            kind = statement.take()
            parameters = statement.operation(kind)
            parameters["as"] = target
            program["steps"].append({kind: parameters})
        if statement.peek():
            statement.error("лишний текст в конце команды")
    if "output" not in program:
        raise TextSyntaxError(f"строка {len(source.splitlines()) + 1}, позиция 1: требуется output")
    return program


def _name(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("имя должно быть строкой")
    return value if IDENTIFIER.fullmatch(value) and value not in RESERVED else json.dumps(value, ensure_ascii=False)


def _literal(value) -> str:
    return json.dumps(value, ensure_ascii=False, allow_nan=True)


def _names(values: list) -> str:
    return "(" + ", ".join(_name(value) for value in values) + ")"


def _sort(values: list) -> str:
    return "(" + ", ".join(f"{_name(column)} {direction}" for column, direction in values) + ")"


def _expression(value) -> str:
    if not isinstance(value, dict):
        return _literal(value)
    if "col" in value:
        name = _name(value["col"])
        return f"column({name})" if name.startswith('"') else name
    operator, args = value["op"], value["args"]
    if operator in PRECEDENCE and len(args) == 2:
        return f"({_expression(args[0])} {operator} {_expression(args[1])})"
    if operator not in FUNCTIONS:
        raise ValueError(f"непредставимая операция выражения {operator!r}")
    return f"{operator}(" + ", ".join(_expression(arg) for arg in args) + ")"


def _window(spec: dict) -> str:
    text = _name(spec["fn"]) + "(" + (_name(spec["col"]) if "col" in spec else "") + ")"
    if "partition" in spec:
        text += " partition " + _names(spec["partition"])
    if "order" in spec:
        text += " order " + _sort(spec["order"])
    return text


def _select(item) -> str:
    if isinstance(item, str):
        return _name(item)
    if "as" in item:
        return _name(item["col"]) + " as " + _name(item["as"])
    return "column(" + _name(item["col"]) + ")"


def _mapping_items(value):
    if not isinstance(value, dict):
        raise ValueError("некорректная структура AST: ожидался объект")
    return value.items()


def _step_text(kind: str, parameters: dict) -> str:
    if kind == "join":
        text = "join " + _name(parameters["left"]) + " with " + _name(parameters["right"])
        if "on" in parameters:
            text += " on " + _names(parameters["on"])
        if "how" in parameters:
            text += " how " + _name(parameters["how"])
        return text
    text = kind + " " + _name(parameters["table"])
    if kind == "filter":
        conditions = []
        for condition in parameters["where"]:
            value = _name(condition["value"]) if condition["op"] in {"in_set", "above_threshold"} else _literal(condition["value"])
            conditions.append(f"{_name(condition['col'])} {condition['op']} {value}")
        return text + " where " + " and ".join(conditions)
    if kind == "group":
        if "by" in parameters:
            text += " by " + _names(parameters["by"])
        return text + " aggregate " + ", ".join(f"{_name(name)} = {_name(spec[0])}({_name(spec[1])})" for name, spec in _mapping_items(parameters["agg"]))
    if kind in {"derive", "window"}:
        render = _expression if kind == "derive" else _window
        assignments = ", ".join(f"{_name(name)} = {render(value)}" for name, value in _mapping_items(parameters["cols"]))
        return text + " " + (assignments or "()")
    if kind == "metric":
        text += " " + _name(parameters["name"])
        return text + " column " + _name(parameters["col"]) if "col" in parameters else text
    if kind == "select":
        return text + " (" + ", ".join(_select(item) for item in parameters["columns"]) + ")"
    raise ValueError(f"непредставимая операция {kind!r}")


def format_program(program: dict) -> str:
    """Детерминированно записать AST; отказать вместо утраты непредставимых полей."""
    try:
        lines = []
        for step in program["steps"]:
            if len(step) != 1:
                raise ValueError("шаг должен содержать одну операцию")
            kind, parameters = next(iter(_mapping_items(step)))
            lines.append(_name(parameters["as"]) + " = " + _step_text(kind, parameters))
        output = program["output"]
        text = "output " + _name(output["table"])
        if "columns" in output:
            text += " " + _names(output["columns"])
        if "sort" in output:
            text += " sort " + _sort(output["sort"])
        if "limit" in output:
            text += " limit " + _literal(output["limit"])
        source = "\n".join(lines + [text]) + "\n"
        translated = parse_program(source)
        if json.dumps(translated, sort_keys=True) != json.dumps(program, sort_keys=True):
            raise ValueError("AST содержит непредставимые поля или значения; трансляция отменена")
        return source
    except (KeyError, TypeError, IndexError) as error:
        raise ValueError(f"некорректная структура AST: {error}") from error


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["from-json", "to-json", "check", "run"])
    parser.add_argument("program", type=Path)
    parser.add_argument("data", nargs="?", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    try:
        source = args.program.read_text(encoding="utf-8")
        if args.command == "from-json":
            print(format_program(json.loads(source)), end="")
            return 0
        program = parse_program(source)
        if args.command == "to-json":
            print(json.dumps(program, ensure_ascii=False, indent=2, allow_nan=True))
            return 0
        import adsl_k
        errors = adsl_k.check(program)
        if errors:
            raise ValueError("\n".join(errors))
        if args.command == "check":
            print("OK: программа корректна")
            return 0
        import pandas as pd
        accidents = pd.read_csv(args.data / "accidents.csv")
        population = pd.read_csv(args.data / "population.csv")
        print(adsl_k.run(program, accidents, population).to_csv(index=False), end="")
        return 0
    except (ValueError, OSError, RecursionError) as error:
        print(f"ОШИБКА: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
