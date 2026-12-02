"""Конечные эталонные модели главы 3, не промышленная реализация.

Кандидат здесь — правило ограниченного языка, а не произвольный Python-код.
Операции Generate исполняются внешним доверенным исполнителем, который обязан
прерывать работу по переданному deadline. BDD использует детерминированную
модель такого исполнителя; проверки между вызовами сами по себе не прерывают
блокирующую операцию и не обеспечивают изоляции реального генератора.
"""

from dataclasses import dataclass, replace
from math import isfinite
import re
from types import MappingProxyType


BASIS_POINTS = 10000
RULE_TEXT = re.compile(
    r"начислять\s+если\s+сумма\s+(>=|>)\s+([0-9]+)"
    r"\s+ставка\s+([0-9]+)\s+иначе\s+([0-9]+)\s*;"
)


@dataclass(frozen=True)
class Rule:
    threshold: int
    operator: str
    high_rate: int
    base_rate: int
    maximum: int


def loyalty_domain():
    """Предметный снимок ограниченного иллюстративного сценария p_a."""
    concepts = {"c": "Entity", "a": "Entity", "e": "Event", "pi": "Policy"}
    return {
        "concepts": concepts,
        "relations": {("e", "c"), ("c", "a"), ("e", "pi"), ("pi", "a")},
        "scenario_concepts": set(concepts),
        "scenario": ("начисление", "подтверждённая покупка", {"клиент", "исполнитель"}, {"phi1", "phi2", "phi3", "phi4"}),
    }


def accrue(amount, rule):
    """Точная семантика Rule: ставка в базисных пунктах, округление вниз."""
    if type(amount) is not int or not 0 <= amount <= rule.maximum:
        raise ValueError("сумма вне конечного S")
    validate_rule(rule)
    higher = amount > rule.threshold
    if rule.operator == ">=":
        higher = amount >= rule.threshold
    rate = rule.high_rate if higher else rule.base_rate
    return amount * rate // BASIS_POINTS


def validate_rule(rule):
    parameters = (rule.threshold, rule.high_rate, rule.base_rate, rule.maximum)
    if any(type(value) is not int for value in parameters):
        raise ValueError("параметры должны быть целыми")
    if not 1 <= rule.threshold < rule.maximum:
        raise ValueError("порог вне принятой области")
    if not 0 <= rule.base_rate < rule.high_rate <= BASIS_POINTS:
        raise ValueError("недопустимые ставки")
    if rule.operator not in {">", ">="}:
        raise ValueError("недопустимый оператор")


def parse_rule(text, maximum):
    match = RULE_TEXT.fullmatch(text)
    if match is None:
        raise SyntaxError("запись не соответствует РБНФ")
    operator, threshold, high_rate, base_rate = match.groups()
    rule = Rule(int(threshold), operator, int(high_rate), int(base_rate), maximum)
    validate_rule(rule)
    return rule


def invariant_report(maximum, relation):
    """Проверяет φ1–φ4 на конечном типизированном отношении Acc ⊆ S×S."""
    if type(maximum) is not int or maximum < 0:
        raise ValueError("S должно быть непустым конечным целочисленным сортом")
    outputs = {amount: set() for amount in range(maximum + 1)}
    for amount, bonus in relation:
        if type(amount) is not int or amount not in outputs or type(bonus) is not int or not 0 <= bonus <= maximum:
            raise ValueError("Acc должно быть подмножеством S×S")
        outputs[amount].add(bonus)
    monotonic = True
    largest_previous = 0
    for bonuses in outputs.values():
        if not bonuses:
            continue
        if largest_previous > min(bonuses) or min(bonuses) != max(bonuses):
            monotonic = False
        largest_previous = max(largest_previous, max(bonuses))
    return {
        "phi1": all(outputs.values()),
        "phi2": all(len(bonuses) <= 1 for bonuses in outputs.values()),
        "phi3": all(bonus <= amount for amount, bonuses in outputs.items() for bonus in bonuses),
        "phi4": monotonic,
    }


@dataclass(frozen=True)
class LoyaltySpec:
    rule: Rule
    partial: bool = False
    boundary_bonus: int | None = None
    missing: str | None = None
    search_complete: bool = True


@dataclass(frozen=True)
class Basis:
    versions: tuple
    allowed_writes: frozenset
    oracles: tuple = ()


@dataclass(frozen=True)
class Candidate:
    rule: Rule
    basis_versions: tuple
    writes: frozenset
    traces: frozenset


@dataclass(frozen=True)
class Outcome:
    kind: str
    reason: str = ""
    evidence: object = None
    candidate: object = None


@dataclass(frozen=True)
class RejectedProposal:
    candidate: str
    reason: str
    evidence: object


def _diagnostic_snapshot(value):
    """Неизменяемый снимок конечных диагностических данных валидатора."""
    if isinstance(value, dict):
        return MappingProxyType({key: _diagnostic_snapshot(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_diagnostic_snapshot(item) for item in value)
    if isinstance(value, (set, frozenset)):
        return frozenset(_diagnostic_snapshot(item) for item in value)
    if value is None or type(value) in (str, int, float, bool):
        return value
    raise ValueError("диагностика должна состоять из конечных данных")


@dataclass(frozen=True)
class GenerationContext:
    basis: Basis
    operations: dict
    clock: object
    attempts: int = 3
    time_budget: float = 10

    def __post_init__(self):
        object.__setattr__(self, "operations", MappingProxyType(dict(self.operations)))


def inspect_spec(spec, context):
    """Inspect ограниченного примера: ветви фиксированы, открыта только s=T.

    Для sigma0 допустимы все целые b(T) между соседними значениями,
    ограниченные также 0≤b(T)≤T. Строгая и нестрогая функции дают удобное
    свидетельство неоднозначности, но не исчерпывают возможные решения.
    """
    try:
        validate_rule(spec.rule)
    except ValueError as error:
        return Outcome("conflict", str(error))
    if spec.missing:
        return Outcome("missing", f"Уточните исходное условие: {spec.missing}", spec.missing)
    rule = spec.rule
    lower = accrue(rule.threshold - 1, replace(rule, operator=">"))
    upper = min(rule.threshold, accrue(rule.threshold + 1, replace(rule, operator=">")))
    if spec.partial and spec.boundary_bonus is not None:
        if type(spec.boundary_bonus) is not int or not lower <= spec.boundary_bonus <= upper:
            return Outcome("conflict", "нет допустимых интерпретаций: граница несовместима с H")
    if spec.partial and spec.boundary_bonus is None and lower != upper:
        strict = accrue(rule.threshold, replace(rule, operator=">"))
        inclusive = accrue(rule.threshold, replace(rule, operator=">="))
        first, second = (strict, inclusive) if strict != inclusive else (lower, upper)
        question = (
            f"Как рассчитывать бонус при покупке ровно на {rule.threshold}: "
            f"{first}, {second} или по иному явно заданному правилу?"
        )
        return Outcome("ambiguous", question, {"amount": rule.threshold, "strict": first, "inclusive": second})
    if not spec.search_complete:
        return Outcome("unknown", "неполная проверка допустимых интерпретаций")
    return Outcome("ready")


def specified_bonus(amount, spec):
    """Оракул спецификации; намеренно не вызывает интерпретатор кандидата."""
    if spec.partial and amount == spec.rule.threshold:
        if spec.boundary_bonus is not None:
            return spec.boundary_bonus
        amount -= 1
    rule = spec.rule
    higher = amount > rule.threshold or (rule.operator == ">=" and amount == rule.threshold)
    rate = rule.high_rate if higher else rule.base_rate
    return divmod(amount * rate, BASIS_POINTS)[0]


def validate_candidate(candidate, spec, context):
    """Независимая проверка кандидата во всей явно конечной области X=S."""
    if not isinstance(candidate, Candidate) or not isinstance(candidate.rule, Rule):
        return Outcome("fail", "нет синтаксически допустимой конструкции Rule")
    if not candidate.writes <= context.basis.allowed_writes:
        return Outcome("fail", "изменение вне разрешённой области записи")
    if candidate.basis_versions != context.basis.versions:
        return Outcome("fail", "устаревшее или изменённое основание")
    if not candidate.traces:
        return Outcome("fail", "нет трассировки требование — конструкция — код — тест")
    try:
        validate_rule(candidate.rule)
    except ValueError as error:
        return Outcome("fail", str(error))
    if candidate.rule.maximum != spec.rule.maximum:
        return Outcome("fail", "изменена область X")
    for amount, expected in context.basis.oracles:
        if not 0 <= amount <= spec.rule.maximum:
            return Outcome("unknown", "оракул вне объявленной области X")
        actual = accrue(amount, candidate.rule)
        if actual != expected:
            return Outcome("fail", "несоответствие независимому оракулу", {"amount": amount, "expected": expected, "actual": actual})
    relation = set()
    for amount in range(spec.rule.maximum + 1):
        actual = accrue(amount, candidate.rule)
        expected = specified_bonus(amount, spec)
        if actual != expected:
            return Outcome("fail", "несоответствие спецификации", {"amount": amount, "expected": expected, "actual": actual})
        relation.add((amount, actual))
    invariants = invariant_report(spec.rule.maximum, relation)
    if not all(invariants.values()):
        return Outcome("fail", "нарушены фиксированные инварианты", invariants)
    record = {
        "checked_inputs": spec.rule.maximum + 1,
        "invariants": invariants,
        "basis_versions": context.basis.versions,
    }
    return Outcome("pass", evidence=record)


def valid_launch(context):
    return (
        type(context.attempts) is int and context.attempts >= 0
        and type(context.time_budget) in {int, float}
        and isfinite(context.time_budget) and context.time_budget >= 0
        and bool(context.basis.versions)
    )


def generate(spec, context):
    """Generate из главы 3 с единым сроком и конечным числом попыток.

    Внешние callbacks должны соблюдать deadline; BDD проверяет это на
    прерывающем FakeExecutor. Принятое основание состоит из frozen-объектов.
    """
    if not isinstance(spec, LoyaltySpec) or not isinstance(spec.rule, Rule) or not valid_launch(context):
        return Outcome("Reject", "нарушено предусловие запуска")
    deadline = context.clock() + context.time_budget
    try:
        state = context.operations["inspect"](spec, context, deadline)
    except TimeoutError:
        return Outcome("Unknown", "budget" if context.clock() >= deadline else "inspection")
    if context.clock() >= deadline:
        return Outcome("Unknown", "budget")
    if state.kind == "unknown":
        return Outcome("Unknown", state.reason, state.evidence)
    if state.kind == "conflict":
        return Outcome("Reject", state.reason, state.evidence)
    if state.kind in {"missing", "ambiguous"}:
        return Outcome("Ask", state.reason, state.evidence)
    history = ()
    for _ in range(context.attempts):
        if context.clock() >= deadline:
            return Outcome("Unknown", "budget")
        try:
            code = context.operations["propose"](spec, context, history, deadline)
        except TimeoutError:
            return Outcome("Unknown", "budget" if context.clock() >= deadline else "generation")
        if context.clock() >= deadline:
            return Outcome("Unknown", "budget")
        try:
            result = context.operations["validate"](code, spec, context, deadline)
        except TimeoutError:
            return Outcome("Unknown", "budget" if context.clock() >= deadline else "validation")
        if context.clock() >= deadline:
            return Outcome("Unknown", "budget")
        if result.kind == "unknown":
            return Outcome("Unknown", result.reason, result.evidence)
        if result.kind == "semantic_gap":
            return Outcome("Ask", result.reason, result.evidence)
        if result.kind == "pass":
            return Outcome("Done", evidence=result.evidence, candidate=code)
        history += (RejectedProposal(repr(code), result.reason, _diagnostic_snapshot(result.evidence)),)
    return Outcome("Unknown", "attempt budget")


@dataclass(frozen=True)
class CheckRecord:
    snapshot: str
    passed: bool | None


def accept_snapshot(record, current_snapshot):
    return record.passed is True and record.snapshot == current_snapshot


def suite_failures(rule, cases):
    return [(amount, expected, accrue(amount, rule)) for amount, expected in cases if accrue(amount, rule) != expected]


def mutation_check(original, mutant, cases):
    """Изолированная неизменяемая копия; учитываются поведенческие отказы."""
    baseline = not suite_failures(original, cases)
    restored = not suite_failures(original, cases)
    if not baseline:
        return {"status": "ошибка базового прогона", "baseline": False, "restored": restored, "failures": []}
    try:
        validate_rule(mutant)
    except ValueError:
        return {"status": "неверная мутация", "baseline": True, "restored": restored, "failures": []}
    equivalent = original.maximum == mutant.maximum and all(
        accrue(amount, original) == accrue(amount, mutant) for amount in range(original.maximum + 1)
    )
    failures = suite_failures(mutant, cases)
    status = "не обнаружена"
    if equivalent:
        status = "эквивалентна"
    elif failures:
        status = "обнаружена"
    return {"status": status, "baseline": True, "restored": restored, "failures": failures}


def merge_sources(base, current, proposed, review):
    """Сливаются источники; содержательное рассмотрение не заменяется diff."""
    missing = object()
    merged = dict(current)
    for key in base.keys() | current.keys() | proposed.keys():
        before = base.get(key, missing)
        accepted = current.get(key, missing)
        suggested = proposed.get(key, missing)
        if suggested == before:
            continue
        if accepted != before and accepted != suggested:
            return Outcome("Ask", f"разные изменения условия {key}", {"base": before, "current": accepted, "proposed": suggested})
        if suggested is missing:
            merged.pop(key, None)
        else:
            merged[key] = suggested
    decision = review(merged)
    if decision.kind != "pass":
        return decision
    return Outcome("Done", "источники согласованы; производные требуют регенерации и проверки", candidate=merged)


def regenerate_bundle(rule, version):
    """Иллюстративные производные из одного источника, ещё без принятия."""
    validate_rule(rule)
    amounts = (rule.threshold - 1, rule.threshold, rule.threshold + 1)
    return {
        "source_version": version,
        "code": rule,
        "cases": [(amount, accrue(amount, rule)) for amount in amounts],
        "documentation": f"Повышенная ставка при сумме {rule.operator} {rule.threshold}; округление вниз.",
        "traces": (f"{version}:p_m:Rule:code:test:documentation",),
        "checked": False,
    }
