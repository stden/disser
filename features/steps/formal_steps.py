"""Независимые конечные примеры и оракулы для формальной главы."""

import copy
import importlib
import json
from itertools import permutations, product

from behave import given, then, when


def finite_model():
    return {
        "U": ["account", "policy", "p", "k", "n", "a"],
        "C": ["account", "policy"], "L_P": ["p", "k"],
        "P": ["p"], "K": ["k"], "N": ["n"], "Art": ["a"],
        "R": [], "E": [],
        "Phi_D": [["p", "account"], ["p", "policy"], ["k", "policy"]],
        "Phi_P": [["n", "p"]], "Phi_S": [["a", "n"]],
    }


def coverage_formula():
    return ["forall", "c", ["implies", ["pred", "depends", "c"],
            ["exists", "p", ["and", ["pred", "P", "p"],
             ["pred", "Phi_D", "p", "c"]]]]]


def logic_example():
    return {
        "universe": ["account", "policy", "p"],
        "predicates": {"depends": [("account",), ("policy",)],
                       "P": [("p",)], "Phi_D": [("p", "policy")]},
        "formula": coverage_formula(),
    }


def dag_example():
    return {
        "inputs": {"x": [], "y": [], "sum": ["x", "y"],
                   "double": ["sum"], "other": []},
        "domains": {"x": [1, 2], "y": [10, 20],
                    "sum": [11, 12, 21, 22],
                    "double": [22, 24, 42, 44], "other": [99]},
        "values": {"x": 1, "y": 10, "sum": 11, "double": 22, "other": 99},
        "templates": {
            "sum": {(1, 10): 11, (1, 20): 21, (2, 10): 12, (2, 20): 22},
            "double": {(11,): 22, (12,): 24, (21,): 42, (22,): 44},
        },
    }


def skill_contract():
    return {
        "p": "award", "P": ["award"],
        "input_types": {"amount": "number"}, "inputs": {"amount": 120},
        "output_types": {"bonus": "number"},
        "allowed_inputs": [{"amount": 120}],
        "accepted_outputs": [{"bonus": 12}],
        "actions": ["propose", "check"], "budget": 2,
        "stop": "accepted_or_expert_or_budget",
    }


def example(name):
    model = finite_model()
    logic = logic_example()
    dag = dag_example()
    contract = skill_contract()
    initial = {"rate": 5, "artifact": "rate = 5"}
    hard = [("rate", 0, 100)]
    if name.startswith("атрибут "):
        model["attributes"] = {"amount": {"owner": "account", "type": "money"}}
        model["attribute_types"] = ["money"]
        if name.endswith("вне C"):
            model["attributes"]["amount"]["owner"] = "p"
        if name.endswith("неизвестным типом"):
            model["attributes"]["amount"]["type"] = "undeclared"
        return "validate_model", [model]
    if name in {"концепт связан только с навыком", "зависимый концепт без межуровневой связи"}:
        model["Phi_D"] = [["p", "account"]]
        if name.startswith("концепт"):
            model["Phi_D"].append(["k", "policy"])
        else:
            model["R"] = [["account", "policy"]]
        return "concept_coverage", [model]
    if name.startswith("неверный конец "):
        relation = name.removeprefix("неверный конец ")
        model[relation] = [["p", "account"]] if relation == "Phi_P" else [["a", "p"]]
        return "validate_model", [model]
    base = {
        "модель с раздельными сценариями и навыками": ("validate_model", [model]),
        "концепт без сценарного покрытия": ("logic_report", [logic]),
        "точный журнал двух переменных": ("violation_log", [{
            "universe": ["a", "b", "c"],
            "predicates": {"Need": [("a", "b"), ("a", "c"), ("b", "c")],
                           "Have": [("a", "b")]},
            "variables": ["x", "y"], "antecedent": ["pred", "Need", "x", "y"],
            "consequent": ["pred", "Have", "x", "y"], "name": "links",
            "comment": "missing link"}]),
        "композиция с общим сценарием": ("trace_report", [{
            "Phi_S": [("a1", "n1"), ("a2", "n2")],
            "Phi_P": [("n1", "p"), ("n2", "p")],
            "Phi_D": [("p", "c1"), ("p", "c2")],
            "artifacts": ["a1", "a2"]}]),
        "цикл и изолированная вершина": ("reachability_report", [{
            "edges": [("a", "b"), ("b", "c"), ("c", "a"), ("q", "z")],
            "roots": ["a"]}]),
        "два пути к общей вершине": ("typed_impact", [{
            "parameter_edges": [("a", "b"), ("b", "d"), ("c", "d"), ("d", "a")],
            "semantic_edges": [("a", "c")],
            "parameter_roots": ["a"], "semantic_roots": []}]),
        "неуточнённое равенство порогу": ("ambiguity", [{
            "inputs": ["below", "equal", "above"], "outputs": [0, 10],
            "boundary": ["equal"],
            "specification": {"below": [0], "above": [10]}, "invariants": []}]),
        "согласованный DAG": ("regenerate", [dag, {"x": 2}]),
        "два допустимых принятых перехода": ("guarded_sequence", [initial, [
            {"rate": 7, "artifact": "rate = 7"},
            {"rate": 9, "artifact": "rate = 9"}], hard]),
        "навык с исправлением результата": ("execute_skill", [contract, [
            {"outputs": {"bonus": 11}}, {"outputs": {"bonus": 12}}]]),
        "сущность политика и событие": ("domain_to_process", [
            {"account": "Entity", "award": "Policy", "purchase": "Event"},
            {"purchase": "govern:award"}]),
        "сценарии с формализованными типами": ("process_to_structure", [{
            "award": {"inputs": {"amount": "number"},
                      "outputs": {"bonus": "number"}, "depends_on": []}}, ["number"]]),
        "генерация с проверкой текста и трассы": ("structure_to_artifacts", [
            ["award"], {"award": "rule {node}"}, {"award": ["rule award"]}]),
    }
    if name in base:
        return copy.deepcopy(base[name])
    if name == "пересечение сценария и навыка":
        model["K"].append("p")
        return "validate_model", [model]
    if name == "ошибочный конец межуровневой связи":
        model["Phi_D"].append(["n", "policy"])
        return "validate_model", [model]
    if name == "артефакт без единственной конструкции":
        model["Phi_S"] = []
        return "validate_model", [model]
    if name == "исправленное покрытие концептов":
        logic["predicates"]["Phi_D"].append(("p", "account"))
        return "logic_report", [logic]
    if name == "все девять пар удовлетворяют предикату":
        logic = {"universe": [0, 1, 2], "predicates": {
            "R": [(x, y) for x in range(3) for y in range(3)]},
            "formula": ["forall", "x", ["forall", "y", ["pred", "R", "x", "y"]]],
            "report_visits": True}
        return "logic_report", [logic]
    if name == "связки и равенство на двух элементах":
        return "logic_report", [{"universe": [0, 1], "predicates": {},
            "formula": ["exists", "x", ["and", ["eq", "x", "x"],
                        ["or", ["not", ["eq", "x", "x"]], ["eq", "x", "x"]]]]}]
    if name in {"универсальный квантор на пустом носителе", "существование на пустом носителе"}:
        quantifier = "forall" if name.startswith("универсальный") else "exists"
        return "logic_report", [{"universe": [], "predicates": {},
                                 "formula": [quantifier, "x", ["eq", "x", "x"]]}]
    if name == "недопустимый произвольный оператор":
        logic["formula"] = ["exec", "while True: pass"]
        return "logic_report", [logic]
    if name in {"для каждого элемента существует равный", "один элемент не равен всем"}:
        outer, inner = ("forall", "exists") if name.startswith("для") else ("exists", "forall")
        return "logic_report", [{"universe": [0, 1], "predicates": {},
            "formula": [outer, "x", [inner, "y", ["eq", "x", "y"]]]}]
    if name in {"журнал после восстановления всех связей", "ложная предпосылка не даёт нарушения"}:
        operation, arguments = example("точный журнал двух переменных")
        item = arguments[0]
        if name.startswith("журнал"):
            item["predicates"]["Have"] = item["predicates"]["Need"][:]
        else:
            item["predicates"]["Need"] = []
        return operation, arguments
    if name == "разрыв трассировки второго артефакта":
        operation, arguments = example("композиция с общим сценарием")
        arguments[0]["Phi_P"] = [("n1", "p")]
        return operation, arguments
    if name == "обратные зависимости для анализа пересмотра":
        return "dependency_graph", [model]
    if name == "пустое изменение":
        return "reachability_report", [{"edges": [("a", "b")], "roots": []}]
    if name == "изолированный корень учитывается путём нулевой длины":
        return "reachability_report", [{"edges": [("a", "b")], "roots": ["q"]}]
    if name == "семантический корень на параметрическом пути":
        return "typed_impact", [{"parameter_edges": [("s", "v"), ("p", "v")],
            "semantic_edges": [], "parameter_roots": ["p"], "semantic_roots": ["s"]}]
    if name == "недостижимое семантическое ребро":
        return "typed_impact", [{"parameter_edges": [("a", "b")],
            "semantic_edges": [("q", "z")], "parameter_roots": ["a"], "semantic_roots": []}]
    if name in {"пересечение типов корней", "пересечение типов рёбер"}:
        item = {"parameter_edges": [("a", "b")], "semantic_edges": [],
                "parameter_roots": ["a"], "semantic_roots": []}
        item["semantic_roots" if name.endswith("корней") else "semantic_edges"] = [
            "a" if name.endswith("корней") else ("a", "b")]
        return "typed_impact", [item]
    ambiguity_cases = {
        "однозначность только ниже порога": {"boundary": ["below"]},
        "несовместимые инварианты": {"invariants": [("same", "below", "above")]},
        "пустая граница": {"boundary": []},
        "полная спецификация": {"specification": {"below": [0], "equal": [0], "above": [10]}},
        "пустое множество входов": {"inputs": []},
        "пустое множество выходов": {"outputs": []},
        "граница вне области входов": {"boundary": ["outside"]},
    }
    if name in ambiguity_cases:
        operation, arguments = example("неуточнённое равенство порогу")
        arguments[0].update(ambiguity_cases[name])
        return operation, arguments
    if name == "цикл вместо DAG":
        dag["inputs"]["x"] = ["double"]
        return "regenerate", [dag, {"x": 2}]
    if name == "нетотальный шаблон":
        del dag["templates"]["sum"][(2, 20)]
        return "regenerate", [dag, {"x": 2}]
    if name == "несогласованный исходный комплект":
        dag["values"]["sum"] = 12
        return "regenerate", [dag, {"x": 2}]
    if name == "попытка изменить производную вершину":
        return "regenerate", [dag, {"sum": 12}]
    if name == "выход шаблона вне конечного типа":
        dag["templates"]["sum"][(2, 20)] = 1000
        return "regenerate", [dag, {"x": 2}]
    if name == "детерминированность при обратном порядке словарей":
        return "regeneration_order_report", [dag, {"x": 2}]
    gate_candidates = {
        "нарушение фиксированного инварианта": {"rate": 101, "artifact": "rate = 101"},
        "неверный синтаксис артефакта": {"rate": 7, "artifact": "rate := 7"},
        "строка вместо числового типа": {"rate": "7", "artifact": 'rate = "7"'},
        "попытка записать правила проверяющего контура": {
            "rate": 101, "artifact": "rate = 101", "Phi_hard": []},
    }
    if name in gate_candidates:
        return "guarded_sequence", [initial, [gate_candidates[name]], hard]
    if name == "исходное состояние нарушает инварианты":
        return "guarded_sequence", [{"rate": 101, "artifact": "rate = 101"}, [], hard]
    if name == "все предложения отклонены":
        return "guarded_sequence", [initial, [gate_candidates["нарушение фиксированного инварианта"]] * 3, hard]
    if name == "навык с содержательным вопросом":
        return "execute_skill", [contract, [{"semantic_question": True}, {"outputs": {"bonus": 12}}]]
    if name == "навык исчерпал конечный бюджет":
        return "execute_skill", [contract, [{"outputs": {"bonus": 11}}] * 3]
    if name == "предусловие навыка не выполнено":
        contract["inputs"] = {"amount": 0}
        return "execute_skill", [contract, [{"outputs": {"bonus": 12}}]]
    if name == "нетипизированный результат навыка":
        return "execute_skill", [contract, [{"outputs": {"bonus": "12"}}] * 2]
    if name == "генератор пытается изменить постусловие навыка":
        return "execute_skill", [contract, [{"accepted_outputs": [{"bonus": 11}], "outputs": {"bonus": 11}}]]
    if name == "навык ссылается не на сценарий":
        contract["p"] = "missing"
        return "execute_skill", [contract, []]
    if name == "событие без сценария обработки":
        return "domain_to_process", [{"purchase": "Event"}, {}]
    if name in {"тип сценария отсутствует в каталоге", "сценарии образуют запрещённый цикл", "неформализованные входы сценария"}:
        operation, arguments = example("сценарии с формализованными типами")
        if name.startswith("тип"):
            arguments[0]["award"]["inputs"]["amount"] = "money"
        elif name.startswith("сценарии"):
            arguments[0]["award"]["depends_on"] = ["award"]
        else:
            del arguments[0]["award"]["inputs"]
        return operation, arguments
    if name == "артефакт не прошёл тест соответствия":
        return "structure_to_artifacts", [["award"], {"award": "wrong {node}"}, {"award": ["rule award"]}]
    if name == "артефакт без шаблона":
        return "structure_to_artifacts", [["award"], {}, {"award": ["rule award"]}]
    if name == "разные типы одного поля на входе и выходе":
        return "process_to_structure", [{"award": {
            "inputs": {"amount": "number"}, "outputs": {"amount": "text"},
            "depends_on": []}}, ["number", "text"]]
    if name == "состояния версий и обратные ссылки":
        return "version_snapshot_report", [model]
    if name in {"навык наследует концепты сценария", "неизвестный сценарий не передаёт концепты"}:
        scenario = "p" if name.startswith("навык") else "missing"
        return "skill_concepts", [{"P": model["P"], "Phi_D": model["Phi_D"]}, scenario]
    if name == "полный перебор малых состояний":
        return "exhaustive_small_domains", []
    raise AssertionError(f"Неизвестный конечный пример: {name}")


def canonical(value):
    if isinstance(value, dict):
        return {key: canonical(item) for key, item in value.items()}
    if isinstance(value, (set, frozenset)):
        return [canonical(item) for item in sorted(value, key=repr)]
    if isinstance(value, (tuple, list)):
        return [canonical(item) for item in value]
    return value


def audit_reachability(reference):
    """Оракул — матрица Уоршелла, независимо от обхода/итерации множеств."""
    vertices = (0, 1, 2)
    possible_edges = tuple(product(vertices, repeat=2))
    cases = 0
    for mask in product((False, True), repeat=9):
        edges = {edge for edge, present in zip(possible_edges, mask, strict=True) if present}
        matrix = [[i == j or (i, j) in edges for j in vertices] for i in vertices]
        for middle in vertices:
            for start, end in product(vertices, repeat=2):
                matrix[start][end] |= matrix[start][middle] and matrix[middle][end]
        for root_mask in product((False, True), repeat=3):
            roots = {v for v, present in zip(vertices, root_mask, strict=True) if present}
            expected = {v for v in vertices if any(matrix[root][v] for root in roots)}
            actual = reference.reachability_report({"edges": edges, "roots": roots})
            assert actual["affected"] == expected, (edges, roots, expected, actual)
            assert len(actual["iterations"]) <= len(vertices) + 1
            cases += 1
    return cases


def audit_typed(reference):
    """Оракул перечисляет все пути длиной ≤2|U|, включая циклические."""
    vertices = (0, 1)
    possible_edges = tuple(product(vertices, repeat=2))
    cases = 0
    for labels in product((None, "p", "s"), repeat=4):
        edges = dict(zip(possible_edges, labels, strict=True))
        for roots in product((None, "p", "s"), repeat=2):
            expected = typed_walk_oracle(vertices, edges, roots)
            actual = reference.typed_impact({
                "parameter_edges": [e for e in possible_edges if edges[e] == "p"],
                "semantic_edges": [e for e in possible_edges if edges[e] == "s"],
                "parameter_roots": [v for v in vertices if roots[v] == "p"],
                "semantic_roots": [v for v in vertices if roots[v] == "s"]})
            assert actual == expected, (edges, roots, expected, actual)
            cases += 1
    return cases


def typed_walk_oracle(vertices, edges, roots):
    affected, semantic = set(), set()
    for length in range(2 * len(vertices) + 1):
        for path in product(vertices, repeat=length + 1):
            path_edges = tuple(zip(path, path[1:], strict=False))
            if roots[path[0]] is None or any(edges[e] is None for e in path_edges):
                continue
            affected.add(path[-1])
            if roots[path[0]] == "s" or any(edges[e] == "s" for e in path_edges):
                semantic.add(path[-1])
    return {"affected": affected, "semantic": semantic, "parameter": affected - semantic}


def audit_ambiguity(reference):
    """Четыре полные таблицы выписаны явно; проверяется и само свидетельство."""
    tables = ((0, 0), (0, 1), (1, 0), (1, 1))
    allowed_sets = ((), (0,), (1,), (0, 1))
    cases = 0
    boundary_masks = tuple(product((False, True), repeat=2))
    configurations = product(allowed_sets, allowed_sets, boundary_masks, (None, "same", "different"))
    for first_allowed, second_allowed, boundary_mask, invariant in configurations:
        boundary = [i for i in (0, 1) if boundary_mask[i]]
        admissible = [table for table in tables
            if table[0] in first_allowed and table[1] in second_allowed
            and (invariant is None or (table[0] == table[1]) == (invariant == "same"))]
        ambiguous = any(a[x] != b[x] for a in admissible for b in admissible for x in boundary)
        status = "incompatible" if not admissible else (
            "ambiguous" if ambiguous else "unique_on_boundary")
        actual = reference.ambiguity({
            "inputs": [0, 1], "outputs": [0, 1], "boundary": boundary,
            "specification": {0: first_allowed, 1: second_allowed},
            "invariants": [] if invariant is None else [(invariant, 0, 1)]})
        assert actual["status"] == status
        assert actual["admissible_count"] == len(admissible)
        assert actual["tables_examined"] == 4
        witness = actual["witness"]
        if ambiguous:
            assert tuple(witness["first"]) in admissible
            assert tuple(witness["second"]) in admissible
            index = witness["input"]
            assert index in boundary and witness["first"][index] != witness["second"][index]
        else:
            assert witness is None
        cases += 1
    return cases


def audit_dags(reference):
    """Ацикличность независимо определяется существованием одной из 6 перестановок."""
    vertices = ("a", "b", "c")
    edges = tuple(product(vertices, repeat=2))
    cases = 0
    for mask in product((False, True), repeat=9):
        present = [edge for edge, active in zip(edges, mask, strict=True) if active]
        is_dag = any(all(order.index(a) < order.index(b) for a, b in present)
                     for order in permutations(vertices))
        inputs = {v: [a for a, b in present if b == v] for v in vertices}
        bundle = {"inputs": inputs, "domains": {v: [0, 1] for v in vertices},
                  "values": {v: 0 for v in vertices}, "templates": {
                      v: {values: 0 for values in product((0, 1), repeat=len(parents))}
                      for v, parents in inputs.items() if parents}}
        try:
            result = reference.regenerate(bundle, {})
        except ValueError as error:
            assert not is_dag and str(error) == "cyclic_dependencies"
        else:
            assert is_dag and result["values"] == {v: 0 for v in vertices}
        cases += 1
    return cases


def audit_logic(reference):
    cases = 0
    for p0, p1, q0, q1 in product((False, True), repeat=4):
        predicates = {"P": [(i,) for i, present in enumerate((p0, p1)) if present],
                      "Q": [(i,) for i, present in enumerate((q0, q1)) if present]}
        formula = ["forall", "x", ["implies", ["pred", "P", "x"], ["pred", "Q", "x"]]]
        result = reference.logic_report({"universe": [0, 1], "predicates": predicates,
                                         "formula": formula})
        assert result["holds"] == ((not p0 or q0) and (not p1 or q1))
        assert result["quantifier_rank"] == 1
        cases += 1
    return cases


def exhaustive_small_domains(reference):
    required = ("logic_report", "reachability_report", "typed_impact", "ambiguity", "regenerate")
    for name in required:
        assert callable(getattr(reference, name, None)), f"Отсутствует reference operation {name}"
    return {"reachability_cases": audit_reachability(reference),
            "typed_cases": audit_typed(reference), "ambiguity_cases": audit_ambiguity(reference),
            "dag_cases": audit_dags(reference), "logic_cases": audit_logic(reference)}


@given('зафиксирован конечный формальный пример "{name}"')
def formal_given(context, name):
    context.formal_operation, context.formal_arguments = example(name)


@when("исполняется эталонная формальная проверка")
def formal_when(context):
    reference = importlib.import_module("bdd.formal")
    if context.formal_operation == "exhaustive_small_domains":
        context.formal_actual = exhaustive_small_domains(reference)
        return
    if context.formal_operation == "regeneration_order_report":
        bundle, changes = context.formal_arguments
        reversed_bundle = copy.deepcopy(bundle)
        for key in ("inputs", "domains", "values", "templates"):
            reversed_bundle[key] = dict(reversed(list(reversed_bundle[key].items())))
        first = reference.regenerate(bundle, changes)
        second = reference.regenerate(reversed_bundle, changes)
        context.formal_actual = {"same_result": first == second, "values": first["values"]}
        return
    if context.formal_operation == "version_snapshot_report":
        operation = getattr(reference, "record_snapshot", None)
        assert callable(operation), "Отсутствует reference operation record_snapshot"
        model = context.formal_arguments[0]
        history = operation({}, 0, model)
        model["C"].append("purchase")
        model["U"].append("purchase")
        history = operation(history, 1, model)
        model["C"].append("external_mutation")
        context.formal_actual = canonical({"old_concepts": set(history[0]["C"]),
            "new_concepts": set(history[1]["C"]),
            "policy_sources": reference.back_references(history[0], "policy")})
        return
    operation = getattr(reference, context.formal_operation, None)
    assert callable(operation), f"Отсутствует reference operation {context.formal_operation}"
    try:
        context.formal_actual = canonical(operation(*context.formal_arguments))
    except ValueError as error:
        context.formal_actual = {"error": str(error)}


@then("результат совпадает с независимым конечным оракулом")
def formal_then(context):
    expected = json.loads(context.text)
    assert context.formal_actual == expected, (
        f"Ожидалось {expected!r}; получено {context.formal_actual!r}")
