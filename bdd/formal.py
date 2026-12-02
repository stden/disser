"""Конечные исполняемые reference models главы 2; не промышленная платформа.

Здесь исполняются только конечные отношения, формулы указанного синтаксиса,
полные таблицы функций и шаблоны. Произвольный Python/ПОЯ не запускается.
Конечные проверки не заменяют доказательств и не подтверждают полноту знаний.
Защищённые области представлены контрактом входных данных, не ОС-песочницей.
"""

import copy
import json
import math
import re
from collections import defaultdict, deque
from graphlib import CycleError, TopologicalSorter
from itertools import combinations, product


RELATION_TYPES = {
    "R": ("C", "C"), "E": ("N", "N"), "Phi_D": ("L_P", "C"),
    "Phi_P": ("N", "L_P"), "Phi_S": ("Art", "N"),
}


def validate_model(model):
    """Проверить носитель, разбиение L_P, сигнатуру отношений и функцию Phi_S."""
    groups = {name: set(model[name]) for name in ("U", "C", "L_P", "P", "K", "N", "Art")}
    issues = []
    if groups["L_P"] != groups["P"] | groups["K"] or groups["P"] & groups["K"]:
        issues.append("process_partition")
    if groups["U"] != groups["C"] | groups["L_P"] | groups["N"] | groups["Art"]:
        issues.append("universe")
    for name, (left_type, right_type) in RELATION_TYPES.items():
        if any(len(pair) != 2 or pair[0] not in groups[left_type]
               or pair[1] not in groups[right_type] for pair in model[name]):
            issues.append(f"relation_type:{name}")
    targets = defaultdict(set)
    for artifact, node in model["Phi_S"]:
        targets[artifact].add(node)
    if any(len(targets[artifact]) != 1 for artifact in groups["Art"]):
        issues.append("artifact_function")
    for name, declaration in model.get("attributes", {}).items():
        if declaration.get("owner") not in groups["C"]:
            issues.append(f"attribute_owner:{name}")
        if declaration.get("type") not in model.get("attribute_types", ()):
            issues.append(f"attribute_type:{name}")
    return issues


def concept_coverage(model):
    """depends выводится из R/Phi_D; покрытие требует сценария из P."""
    depends = {concept for pair in model["R"] for concept in pair}
    depends.update(concept for _, concept in model["Phi_D"])
    covered = {concept for source, concept in model["Phi_D"] if source in model["P"]}
    return {"depends": depends, "uncovered": depends - covered}


def quantifier_rank(formula):
    """Кванторная глубина конечного AST; неизвестные операторы запрещены."""
    if isinstance(formula, bool):
        return 0
    if not isinstance(formula, (list, tuple)) or not formula:
        raise ValueError("invalid_formula")
    operator = formula[0]
    if operator == "pred" and len(formula) >= 2:
        return 0
    if operator == "eq" and len(formula) == 3:
        return 0
    if operator == "not" and len(formula) == 2:
        return quantifier_rank(formula[1])
    if operator in ("and", "or", "implies") and len(formula) == 3:
        return max(quantifier_rank(formula[1]), quantifier_rank(formula[2]))
    if operator in ("exists", "forall") and len(formula) == 3:
        return 1 + quantifier_rank(formula[2])
    raise ValueError(f"unsupported_formula:{operator}")


def _evaluate(universe, predicates, formula, assignment, stats):
    if isinstance(formula, bool):
        return formula
    operator = formula[0]
    if operator in ("pred", "eq"):
        stats["atom_checks"] += 1
        variables = formula[2:] if operator == "pred" else formula[1:]
        if any(variable not in assignment for variable in variables):
            raise ValueError("unbound_variable")
        values = tuple(assignment[variable] for variable in variables)
        if operator == "eq":
            return values[0] == values[1]
        if formula[1] not in predicates:
            raise ValueError(f"unknown_predicate:{formula[1]}")
        return values in predicates[formula[1]]
    if operator == "not":
        return not _evaluate(universe, predicates, formula[1], assignment, stats)
    if operator in ("exists", "forall"):
        variable, body = formula[1:]
        values = (_evaluate(universe, predicates, body, {**assignment, variable: value}, stats)
                  for value in universe)
        return all(values) if operator == "forall" else any(values)
    left = _evaluate(universe, predicates, formula[1], assignment, stats)
    if operator == "and":
        return left and _evaluate(universe, predicates, formula[2], assignment, stats)
    if operator == "or":
        return left or _evaluate(universe, predicates, formula[2], assignment, stats)
    return not left or _evaluate(universe, predicates, formula[2], assignment, stats)


def logic_report(example):
    depth = quantifier_rank(example["formula"])
    predicates = {name: frozenset(map(tuple, relation))
                  for name, relation in example["predicates"].items()}
    stats = {"atom_checks": 0}
    truth = _evaluate(tuple(example["universe"]), predicates, example["formula"], {}, stats)
    result = {"holds": truth, "quantifier_rank": depth}
    if example.get("report_visits"):
        result.update(stats)
    return result


def violation_log(constraint):
    """Полный перебор U^k для ∀x(α⇒β); журнал содержит сами свидетели."""
    predicates = {name: frozenset(map(tuple, relation))
                  for name, relation in constraint["predicates"].items()}
    universe, variables = tuple(constraint["universe"]), constraint["variables"]
    antecedent, consequent = constraint["antecedent"], constraint["consequent"]
    quantifier_rank(antecedent)
    quantifier_rank(consequent)
    records = []
    for values in product(universe, repeat=len(variables)):
        assignment = dict(zip(variables, values))
        stats = {"atom_checks": 0}
        if not _evaluate(universe, predicates, antecedent, assignment, stats):
            continue
        if not _evaluate(universe, predicates, consequent, assignment, stats):
            records.append({"elem": values, "phi": constraint["name"],
                            "status": "violated", "comment": constraint["comment"]})
    return records


def _compose(left, right):
    index = defaultdict(set)
    for source, target in right:
        index[source].add(target)
    return {(source, target) for source, middle in left for target in index[middle]}


def _inverse(relation):
    return {(target, source) for source, target in relation}


def trace_report(model):
    first, second, third = model["Phi_S"], model["Phi_P"], model["Phi_D"]
    trace = _compose(_compose(first, second), third)
    inverse = _compose(_compose(_inverse(third), _inverse(second)), _inverse(first))
    covered = {artifact for artifact, _ in trace}
    return {"trace": trace, "inverse": inverse,
            "inverse_matches": inverse == _inverse(trace),
            "uncovered": set(model["artifacts"]) - covered}


def dependency_graph(model):
    edges = {tuple(pair) for name in RELATION_TYPES for pair in model[name]}
    return edges | _inverse(edges)


def back_references(model, element):
    return {source for name in ("Phi_D", "Phi_P", "Phi_S")
            for source, target in model[name] if target == element}


def record_snapshot(history, version, model):
    if version in history:
        raise ValueError("version_already_recorded")
    if validate_model(model):
        raise ValueError("invalid_model_snapshot")
    return {**copy.deepcopy(history), version: copy.deepcopy(model)}


def skill_concepts(model, scenario):
    if scenario not in model["P"]:
        raise ValueError("skill_scenario")
    return {concept for source, concept in model["Phi_D"] if source == scenario}


def reachability_report(graph):
    """Слои достижимости равны X_k; каждое исходящее ребро читается один раз."""
    adjacency = defaultdict(set)
    for source, target in graph["edges"]:
        adjacency[source].add(target)
    affected = set(graph["roots"])
    frontier = affected.copy()
    history = [affected.copy()]
    while frontier:
        following = {target for source in frontier for target in adjacency[source]} - affected
        if not following:
            break
        affected |= following
        frontier = following
        history.append(affected.copy())
    return {"affected": affected, "iterations": history}


def typed_impact(change):
    parameter_edges = set(map(tuple, change["parameter_edges"]))
    semantic_edges = set(map(tuple, change["semantic_edges"]))
    parameter_roots, semantic_roots = set(change["parameter_roots"]), set(change["semantic_roots"])
    if parameter_roots & semantic_roots:
        raise ValueError("root_partition")
    if parameter_edges & semantic_edges:
        raise ValueError("edge_partition")
    adjacency = defaultdict(set)
    for source, target in parameter_edges:
        adjacency[source].add((target, "p"))
    for source, target in semantic_edges:
        adjacency[source].add((target, "s"))
    visited = {(root, "p") for root in parameter_roots} | {(root, "s") for root in semantic_roots}
    pending = deque(visited)
    while pending:
        source, label = pending.popleft()
        for target, edge_type in adjacency[source]:
            next_label = "s" if label == "s" or edge_type == "s" else "p"
            state = (target, next_label)
            if state not in visited:
                visited.add(state)
                pending.append(state)
    affected = {node for node, _ in visited}
    semantic = {node for node, label in visited if label == "s"}
    return {"affected": affected, "semantic": semantic, "parameter": affected - semantic}


def _validate_ambiguity(problem):
    inputs, outputs = problem["inputs"], problem["outputs"]
    if not inputs or not outputs:
        raise ValueError("nonempty_domains_required")
    if len(set(inputs)) != len(inputs) or len(set(outputs)) != len(outputs):
        raise ValueError("duplicate_domain_value")
    if not set(problem["boundary"]) <= set(inputs):
        raise ValueError("boundary_outside_inputs")
    for source, allowed in problem["specification"].items():
        if source not in inputs or not set(allowed) <= set(outputs):
            raise ValueError("specification_outside_domains")
    for operator, first, second in problem["invariants"]:
        if operator not in ("same", "different") or first not in inputs or second not in inputs:
            raise ValueError("unsupported_table_invariant")


def _admissible_table(table, problem):
    if any(table[source] not in allowed for source, allowed in problem["specification"].items()):
        return False
    for operator, first, second in problem["invariants"]:
        if (table[first] == table[second]) != (operator == "same"):
            return False
    return True


def ambiguity(problem):
    """Исчерпывающий Y^X, только табличные спецификации и конечные ограничения."""
    _validate_ambiguity(problem)
    admissible, examined = [], 0
    inputs, outputs = problem["inputs"], problem["outputs"]
    for values in product(outputs, repeat=len(inputs)):
        examined += 1
        table = dict(zip(inputs, values))
        if _admissible_table(table, problem):
            admissible.append(values)
    result = {"status": "incompatible" if not admissible else "unique_on_boundary",
              "admissible_count": len(admissible), "tables_examined": examined, "witness": None}
    for first, second in combinations(admissible, 2):
        for source in problem["boundary"]:
            index = inputs.index(source)
            if first[index] != second[index]:
                result.update(status="ambiguous", witness={"input": source, "first": first, "second": second})
                return result
    return result


def _topological_order(inputs):
    nodes = set(inputs)
    if any(parent not in nodes for parents in inputs.values() for parent in parents):
        raise ValueError("unknown_input_dependency")
    try:
        return tuple(TopologicalSorter({node: sorted(inputs[node]) for node in sorted(inputs)}).static_order())
    except CycleError as error:
        raise ValueError("cyclic_dependencies") from error


def _check_templates(bundle, order):
    for node in order:
        parents = bundle["inputs"][node]
        if not parents:
            continue
        expected = set(product(*(bundle["domains"][parent] for parent in parents)))
        table = bundle["templates"].get(node, {})
        if set(table) != expected:
            raise ValueError(f"non_total_template:{node}")
        if any(value not in bundle["domains"][node] for value in table.values()):
            raise ValueError(f"template_output_type:{node}")
    for node in order:
        parents = bundle["inputs"][node]
        if parents:
            expected = bundle["templates"][node][tuple(bundle["values"][parent] for parent in parents)]
            if bundle["values"][node] != expected:
                raise ValueError(f"inconsistent_baseline:{node}")


def regenerate(bundle, changes):
    """Лемма 3 для тотальных конечных таблиц g_v, без произвольного кода."""
    inputs = bundle["inputs"]
    order = _topological_order(inputs)
    if set(bundle["domains"]) != set(inputs) or set(bundle["values"]) != set(inputs):
        raise ValueError("bundle_signature")
    if any(not domain or bundle["values"][node] not in domain
           for node, domain in bundle["domains"].items()):
        raise ValueError("value_outside_domain")
    _check_templates(bundle, order)
    if any(node not in inputs or inputs[node] for node in changes):
        raise ValueError("changes_must_be_sources")
    if any(value not in bundle["domains"][node] for node, value in changes.items()):
        raise ValueError("change_outside_domain")
    edges = {(parent, node) for node, parents in inputs.items() for parent in parents}
    affected = reachability_report({"edges": edges, "roots": changes})["affected"]
    values = {**bundle["values"], **changes}
    regenerated = []
    for node in order:
        if node in affected and inputs[node]:
            values[node] = bundle["templates"][node][tuple(values[parent] for parent in inputs[node])]
            regenerated.append(node)
    return {"values": values, "regenerated": regenerated}


def _is_number(value):
    return type(value) in (int, float) and math.isfinite(value)


def _candidate_issue(candidate, hard):
    if set(candidate) & {"Phi_hard", "hard", "invariants", "checker"}:
        return "protected_checker"
    artifact = candidate.get("artifact")
    match = re.fullmatch(r'rate = (-?\d+(?:\.\d+)?|"[^"\n]*")', artifact) if isinstance(artifact, str) else None
    if match is None:
        return "syntax"
    try:
        parsed = json.loads(match[1])
    except json.JSONDecodeError:
        return "syntax"
    if not _is_number(candidate.get("rate")) or not _is_number(parsed) or parsed != candidate["rate"]:
        return "types"
    if any(field not in candidate or not _is_number(candidate[field])
           or not lower <= candidate[field] <= upper for field, lower, upper in hard):
        return "hard_invariant"
    return None


def guarded_sequence(initial, candidates, hard):
    """Генератор передаёт только данные предложения; политика хранится отдельно."""
    fixed_hard = tuple(tuple(constraint) for constraint in hard)
    if _candidate_issue(initial, fixed_hard):
        raise ValueError("invalid_initial_state")
    accepted, rejected = [copy.deepcopy(initial)], []
    for candidate in candidates:
        issue = _candidate_issue(candidate, fixed_hard)
        if issue:
            rejected.append(issue)
        else:
            accepted.append(copy.deepcopy(candidate))
    return {"accepted": accepted, "rejected": rejected}


def _matches_types(values, types):
    if set(values) != set(types):
        return False
    checks = {"number": _is_number, "text": lambda value: isinstance(value, str),
              "boolean": lambda value: isinstance(value, bool)}
    return all(kind in checks and checks[kind](values[name]) for name, kind in types.items())


def execute_skill(contract, proposals):
    """Конечная таблица pre/post, типы артефактов и заранее ограниченные действия."""
    if contract["p"] not in contract["P"]:
        raise ValueError("skill_scenario")
    if not isinstance(contract["budget"], int) or contract["budget"] < 1:
        raise ValueError("finite_positive_budget_required")
    if contract["actions"] != ["propose", "check"] or contract["stop"] != "accepted_or_expert_or_budget":
        raise ValueError("unsupported_action_plan")
    if not _matches_types(contract["inputs"], contract["input_types"]) or contract["inputs"] not in contract["allowed_inputs"]:
        return {"status": "precondition_failed", "attempts": 0, "outputs": None}
    attempts = 0
    for proposal in proposals[:contract["budget"]]:
        attempts += 1
        if set(proposal) - {"outputs", "semantic_question"}:
            raise ValueError("protected_contract")
        if proposal.get("semantic_question"):
            return {"status": "expert", "attempts": attempts, "outputs": None}
        outputs = proposal.get("outputs", {})
        if _matches_types(outputs, contract["output_types"]) and outputs in contract["accepted_outputs"]:
            return {"status": "accepted", "attempts": attempts, "outputs": copy.deepcopy(outputs)}
    return {"status": "budget_exhausted" if attempts == contract["budget"] else "no_proposal",
            "attempts": attempts, "outputs": None}


def domain_to_process(concepts, event_targets):
    """T_D→P: шаблоны Entity/Policy и явные цели обработки Event."""
    scenarios, links = {}, set()
    for concept, kind in concepts.items():
        if kind not in ("Entity", "Policy", "Event"):
            raise ValueError(f"unknown_concept_kind:{concept}")
        if kind == "Event":
            continue
        name = ("observe:" if kind == "Entity" else "govern:") + concept
        scenarios[name] = {"concept": concept, "events": []}
        links.add((name, concept))
    for concept, kind in concepts.items():
        if kind != "Event":
            continue
        target = event_targets.get(concept)
        if target not in scenarios:
            raise ValueError(f"event_target:{concept}")
        scenarios[target]["events"].append(concept)
        links.add((target, concept))
    return {"scenarios": scenarios, "Phi_D": links}


def process_to_structure(scenarios, type_catalog):
    """T_P→S для формализованных конечных описаний ввода/вывода."""
    types, dependencies = {}, {}
    for name, scenario in scenarios.items():
        if not isinstance(scenario.get("inputs"), dict) or not isinstance(scenario.get("outputs"), dict):
            raise ValueError(f"unformalized_io:{name}")
        shared = set(scenario["inputs"]) & set(scenario["outputs"])
        if any(scenario["inputs"][field] != scenario["outputs"][field] for field in shared):
            raise ValueError(f"conflicting_io_type:{name}")
        declared = {**scenario["inputs"], **scenario["outputs"]}
        if not set(declared.values()) <= set(type_catalog):
            raise ValueError(f"unknown_type:{name}")
        types[f"dsl:{name}"] = declared
        dependencies[name] = scenario["depends_on"]
    _topological_order(dependencies)
    return {"nodes": set(types), "Phi_P": {(f"dsl:{name}", name) for name in scenarios}, "types": types}


def structure_to_artifacts(nodes, templates, conformance):
    """T_S→C: буквальный шаблон, конечный оракул соответствия и трассировка."""
    artifacts, links = {}, set()
    for node in nodes:
        if node not in templates:
            raise ValueError(f"missing_template:{node}")
        try:
            text = templates[node].format(node=node)
        except (KeyError, ValueError) as error:
            raise ValueError(f"invalid_template:{node}") from error
        if text not in conformance.get(node, ()):
            raise ValueError(f"conformance:{node}")
        artifact = f"{node}.txt"
        artifacts[artifact] = text
        links.add((artifact, node))
    return {"artifacts": artifacts, "Phi_S": links}
