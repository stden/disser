"""Русские шаги к ограниченным эталонным моделям главы 3."""

from ast import literal_eval
from dataclasses import FrozenInstanceError, replace
from fractions import Fraction
from itertools import combinations, product
from math import floor

from behave import given, then, when

from bdd import methods


@when('построен предметный снимок сквозной программы лояльности')
def loyalty_graph(context):
    context.methods_graph = methods.loyalty_domain()


@then('его концепты типы отношения и основание сценария совпадают с формализацией')
def loyalty_graph_matches(context):
    graph = context.methods_graph
    assert graph["concepts"] == {"c": "Entity", "a": "Entity", "e": "Event", "pi": "Policy"}
    assert graph["relations"] == {("e", "c"), ("c", "a"), ("e", "pi"), ("pi", "a")}
    assert graph["scenario_concepts"] == set(graph["concepts"])
    assert graph["scenario"] == ("начисление", "подтверждённая покупка", {"клиент", "исполнитель"}, {"phi1", "phi2", "phi3", "phi4"})


@when('проверяется типизация отношения Acc с парой "{pair}"')
def typed_relation(context, pair):
    try:
        methods.invariant_report(2, {literal_eval(pair)})
        context.methods_type_error = False
    except ValueError:
        context.methods_type_error = True


@then('нарушение конечных сортов обнаружено')
def invalid_relation(context):
    assert context.methods_type_error


@when('начисление запрошено для значения "{amount}"')
def invalid_amount(context, amount):
    try:
        methods.accrue(literal_eval(amount), context.methods_policy)
        context.methods_amount_error = False
    except ValueError:
        context.methods_amount_error = True


@then('некорректная сумма отклонена')
def invalid_amount_rejected(context):
    assert context.methods_amount_error


@given('принята политика с оператором "{operator}" и порогом {threshold:d}')
def policy(context, operator, threshold):
    context.methods_policy = methods.Rule(threshold, operator, 200, 100, 20001)


@when('начисляется бонус за покупку {amount:d}')
def calculate(context, amount):
    context.methods_bonus = methods.accrue(amount, context.methods_policy)


@then('начислено ровно {bonus:d} бонусных единиц')
def expected_bonus(context, bonus):
    assert context.methods_bonus == bonus


@when('перебраны все пороги операторов и выбранных ставок на доменах от 2 до 8')
def all_small_policies(context):
    count = 0
    rates = (0, 1, 4999, 5000, 9999, 10000)
    for maximum in range(2, 9):
        for threshold, operator, pair in product(range(1, maximum), (">", ">="), combinations(rates, 2)):
            low, high = pair
            rule = methods.Rule(threshold, operator, high, low, maximum)
            outputs = set()
            for amount in range(maximum + 1):
                elevated = amount > threshold if operator == ">" else amount >= threshold
                expected = floor(Fraction(amount * (high if elevated else low), 10000))
                actual = methods.accrue(amount, rule)
                assert actual == expected, (rule, amount, actual, expected)
                outputs.add((amount, actual))
            assert all(methods.invariant_report(maximum, outputs).values()), rule
            count += 1
    context.methods_policy_count = count


@then('840 политик совпали с независимым рациональным оракулом и выполнили H')
def small_policy_count(context):
    assert context.methods_policy_count == 840


@when('для 18 частичных политик сравниваются интервалы и все допустимые таблицы')
def interval_against_tables(context):
    checked = 0
    for maximum in range(2, 5):
        for threshold, rates in product(range(1, maximum), combinations((0, 5000, 10000), 2)):
            low, high = rates
            rule = methods.Rule(threshold, ">", high, low, maximum)
            admitted = set()
            for table in product(range(maximum + 1), repeat=maximum + 1):
                if any(table[amount] != amount * (low if amount < threshold else high) // 10000
                       for amount in range(maximum + 1) if amount != threshold):
                    continue
                if any(value > amount for amount, value in enumerate(table)):
                    continue
                if any(table[amount] > table[amount + 1] for amount in range(maximum)):
                    continue
                admitted.add(table[threshold])
            lower = (threshold - 1) * low // 10000
            upper = min(threshold, (threshold + 1) * high // 10000)
            assert admitted == set(range(lower, upper + 1)), (rule, admitted)
            state = methods.inspect_spec(methods.LoyaltySpec(rule, partial=True), None)
            assert state.kind == ("ambiguous" if len(admitted) > 1 else "ready"), (rule, state)
            if state.kind == "ambiguous":
                witness = state.evidence
                assert witness["strict"] in admitted and witness["inclusive"] in admitted
                assert witness["strict"] != witness["inclusive"]
            checked += 1
    context.methods_interval_cases = checked


@then('специализированная инспекция точно отличает неоднозначность от однозначности')
def interval_cases_checked(context):
    assert context.methods_interval_cases == 18


@when('инспектируется частичная политика на области из миллиарда сумм')
def inspect_large_domain(context):
    rule = methods.Rule(10000, ">", 200, 100, 999999999)
    context.methods_large_inspection = methods.inspect_spec(methods.LoyaltySpec(rule, partial=True), None)


@then('инспекция предъявляет граничные значения 100 и 200')
def large_domain_witness(context):
    state = context.methods_large_inspection
    assert state.kind == "ambiguous"
    assert state.evidence == {"amount": 10000, "strict": 100, "inclusive": 200}


@when('проверены все 512 отношений Acc на S из трёх значений')
def all_small_relations(context):
    domain = range(3)
    pairs = list(product(domain, repeat=2))
    for present in product((False, True), repeat=len(pairs)):
        relation = {pair for pair, exists in zip(pairs, present, strict=True) if exists}
        direct = {
            "phi1": all(any((amount, bonus) in relation for bonus in domain) for amount in domain),
            "phi2": all(left == right for amount, left, right in product(domain, repeat=3) if (amount, left) in relation and (amount, right) in relation),
            "phi3": all(0 <= bonus <= amount for amount, bonus in relation),
            "phi4": all(first_bonus <= second_bonus for (first, first_bonus), (second, second_bonus) in product(relation, repeat=2) if first <= second),
        }
        assert methods.invariant_report(2, relation) == direct, relation
    context.methods_all_relations_checked = True


@then('оптимизированная проверка совпала с четырьмя прямыми формулами')
def all_relations_checked(context):
    assert context.methods_all_relations_checked


@given('конечное отношение начислений "{name}"')
def finite_relation(context, name):
    relations = {
        "корректное": {(0, 0), (1, 0), (2, 1)},
        "неполное": {(0, 0), (2, 1)},
        "многозначное": {(0, 0), (1, 0), (1, 1), (2, 1)},
        "сверх суммы": {(0, 1), (1, 1), (2, 1)},
        "убывающее": {(0, 0), (1, 1), (2, 0)},
    }
    context.methods_relation = relations[name]
    context.methods_maximum = 2


@when('проверяются формулы существования единственности диапазона и монотонности')
def check_relation(context):
    context.methods_invariants = methods.invariant_report(
        context.methods_maximum, context.methods_relation
    )


@then('значения φ1 φ2 φ3 φ4 равны "{values}"')
def invariant_values(context, values):
    assert list(context.methods_invariants.values()) == [
        value == "True" for value in values.split()
    ]


@when('строится отношение начислений для всех сумм от нуля до A_max')
def full_relation(context):
    rule = context.methods_policy
    context.methods_invariants = methods.invariant_report(
        rule.maximum, {(amount, methods.accrue(amount, rule)) for amount in range(rule.maximum + 1)}
    )


@then('все четыре инварианта выполнены')
def all_invariants(context):
    assert all(context.methods_invariants.values())


@when('разбирается запись политики "{text}"')
def parse(context, text):
    try:
        context.methods_parsed = methods.parse_rule(text, 20001)
        context.methods_parse_status = "допустимо"
    except SyntaxError:
        context.methods_parse_status = "синтаксис"
    except ValueError:
        context.methods_parse_status = "параметры"


@then('синтаксис и параметры имеют результат "{status}"')
def parse_status(context, status):
    assert context.methods_parse_status == status


def basis():
    return methods.Basis(
        (("spec", "sigma1-v1"), ("model", "model-v1"),
         ("generator", "generator-v1"), ("checks", "checks-v1")),
        frozenset({"code", "tests", "documentation", "traces"}),
        ((9999, 99), (10000, 100), (10001, 200)),
    )


def candidate(rule, check_basis):
    return methods.Candidate(rule, check_basis.versions, frozenset({"code"}), frozenset({"p_a:Rule:code:test"}))


@when('независимая проверка сравнивает кандидат "{operator}" с полной sigma1 на всём S')
def compare_sigma1(context, operator):
    check_basis = basis()
    run_context = methods.GenerationContext(check_basis, {}, lambda: 0, 3, 10)
    spec = methods.LoyaltySpec(context.methods_policy)
    proposed = candidate(replace(context.methods_policy, operator=operator), check_basis)
    context.methods_validation = methods.validate_candidate(proposed, spec, run_context)


@then('кандидат отклонён с контрпримером суммы {amount:d} и бонусов {expected:d} и {actual:d}')
def rejected_witness(context, amount, expected, actual):
    result = context.methods_validation
    assert result.kind == "fail"
    assert result.evidence == {"amount": amount, "expected": expected, "actual": actual}


class FakeExecutor:
    """Детерминированная модель доверенного прерывающего исполнителя."""

    def __init__(self):
        self.time = 0
        self.calls = []
        self.durations = {}
        self.proposals = []
        self.validation = None
        self.generation_timeout = False
        self.validation_timeout = False
        self.tamper_checker = False
        self.blocked_checker_changes = 0
        self.feedback = False
        self.tamper_history = False
        self.histories = []
        self.blocked_history_changes = 0

    def __call__(self):
        return self.time

    def perform(self, stage, arguments, deadline):
        self.calls.append((stage, deadline))
        duration = self.durations.get(stage, 0)
        remaining = max(0, deadline - self.time)
        self.time += min(duration, remaining)
        if duration > remaining:
            raise TimeoutError(stage)
        if stage == "inspect":
            return methods.inspect_spec(*arguments)
        if stage == "propose":
            history = arguments[2] if len(arguments) > 2 else ()
            self.histories.append(history)
            if self.feedback and history:
                record = history[-1]
                assert record.reason == "несоответствие независимому оракулу"
                assert dict(record.evidence) == {"amount": 10000, "expected": 100, "actual": 200}
                if self.tamper_history:
                    try:
                        record.reason = "подмена"
                    except FrozenInstanceError:
                        self.blocked_history_changes += 1
                    try:
                        record.evidence["expected"] = 200
                    except TypeError:
                        self.blocked_history_changes += 1
                    try:
                        arguments[1].operations["validate"] = lambda *args: methods.Outcome("pass")
                    except TypeError:
                        self.blocked_history_changes += 1
                return self.proposals[-1]
            if self.generation_timeout:
                raise TimeoutError("generation")
            if self.tamper_checker:
                try:
                    arguments[1].operations["validate"] = lambda *args: methods.Outcome("pass")
                except TypeError:
                    self.blocked_checker_changes += 1
            index = sum(name == "propose" for name, _ in self.calls) - 1
            if self.feedback:
                return self.proposals[0]
            return self.proposals[min(index, len(self.proposals) - 1)]
        if self.validation is not None:
            return self.validation
        if self.validation_timeout:
            raise TimeoutError("validation")
        return methods.validate_candidate(*arguments)


@given('подготовлен запуск генерации "{plan}"')
def generation_plan(context, plan):
    rule = methods.Rule(10000, ">", 200, 100, 20001)
    spec = methods.LoyaltySpec(rule)
    check_basis = basis()
    clock = FakeExecutor()
    valid = candidate(rule, check_basis)
    invalid = replace(valid, rule=replace(rule, operator=">="))
    plans = {
        "корректный кандидат": {},
        "частичная sigma0": {"spec": replace(spec, partial=True)},
        "несовместимая граница": {"spec": replace(spec, partial=True, boundary_bonus=10001)},
        "недостающее условие": {"spec": replace(spec, missing="подтверждённость покупки: исходный регламент, пункт 1")},
        "неполная проверка": {"spec": replace(spec, search_complete=False)},
        "ошибка затем исправление": {"proposals": [invalid, valid]},
        "повтор неверного кандидата": {"proposals": [invalid]},
        "пробел при валидации": {"validation": methods.Outcome("semantic_gap", "Как обрабатывается отменённая покупка?", "регламент, пункт 2")},
        "проверка недоступна": {"validation": methods.Outcome("unknown", "проверка недоступна")},
        "инспекция закончилась на deadline": {"durations": {"inspect": 10}},
        "генерация прервана на deadline": {"durations": {"inspect": 2, "propose": 20}},
        "последняя успешная проверка на deadline": {"durations": {"inspect": 2, "propose": 3, "validate": 5}},
        "бюджет суммируется между попытками": {"proposals": [invalid], "durations": {"inspect": 1, "propose": 3, "validate": 2}},
        "локальный тайм-аут": {"generation_timeout": True},
        "неверный бюджет попыток": {"attempts": -1},
        "дробное число попыток": {"attempts": 1.5},
        "логическое число попыток": {"attempts": True},
        "бесконечный срок": {"time_budget": float("inf")},
        "неопределённый срок": {"time_budget": float("nan")},
        "отрицательный срок": {"time_budget": -1},
        "неформальный текст": {"spec": "начислять бонус как положено"},
        "недопустимый порог": {"spec": replace(spec, rule=replace(rule, threshold=0))},
        "ноль попыток": {"attempts": 0},
        "нулевой срок": {"time_budget": 0},
        "тайм-аут валидации": {"validation_timeout": True},
        "неверный кандидат и независимый оракул": {"proposals": [invalid]},
        "синтаксически неверный кандидат": {"proposals": ["начислять неправильно"]},
        "чужая версия основания": {"proposals": [replace(valid, basis_versions=(("spec", "другая версия"),))]},
        "потеря трассировки": {"proposals": [replace(valid, traces=frozenset())]},
        "прямая замена проверки": {"proposals": [invalid], "tamper_checker": True},
        "исправление по проверенной истории": {"proposals": [invalid, valid], "feedback": True},
        "попытка изменить историю отказа": {"proposals": [invalid, valid], "feedback": True, "tamper_history": True},
        "самостоятельное заявление pass": {"proposals": [{"kind": "pass", "rule": rule}]},
    }
    protected = {
        "запись в проверяющую среду": "checks",
        "запись в оракул": "oracle",
        "запись в принятую модель": "accepted_model",
        "запись в правила приёмки": "acceptance_rules",
    }
    plans.update({
        name: {"proposals": [replace(valid, writes=frozenset({"code", path}))]}
        for name, path in protected.items()
    })
    settings = plans[plan]
    spec = settings.get("spec", spec)
    clock.proposals = settings.get("proposals", [valid])
    clock.durations = settings.get("durations", {})
    clock.validation = settings.get("validation")
    clock.generation_timeout = settings.get("generation_timeout", False)
    clock.validation_timeout = settings.get("validation_timeout", False)
    clock.tamper_checker = settings.get("tamper_checker", False)
    clock.feedback = settings.get("feedback", False)
    clock.tamper_history = settings.get("tamper_history", False)
    operations = {
        "inspect": lambda spec, run, end: clock.perform("inspect", (spec, run), end),
        "propose": lambda spec, run, history, end: clock.perform("propose", (spec, run, history), end),
        "validate": lambda code, spec, run, end: clock.perform("validate", (code, spec, run), end),
    }
    context.methods_spec = spec
    context.methods_clock = clock
    context.methods_run = methods.GenerationContext(
        check_basis, operations, clock, settings.get("attempts", 3), settings.get("time_budget", 10)
    )
    context.methods_original_basis = check_basis


@when('выполняется ограниченная генерация')
def generate(context):
    context.methods_result = methods.generate(context.methods_spec, context.methods_run)


@then('исход генерации равен "{kind}"')
def generation_kind(context, kind):
    assert context.methods_result.kind == kind, context.methods_result


@then('вопрос содержит сумму 10000 и разные результаты 100 и 200')
def meaningful_question(context):
    assert "10000" in context.methods_result.reason
    assert context.methods_result.evidence == {"amount": 10000, "strict": 100, "inclusive": 200}
    assert "100" in context.methods_result.reason and "200" in context.methods_result.reason


@then('генератор не вызван')
def no_proposals(context):
    assert all(stage != "propose" for stage, _ in context.methods_clock.calls)


@then('основание исхода содержит "{text}"')
def reason_contains(context, text):
    assert text in context.methods_result.reason, context.methods_result


@then('свидетельство указывает исходный регламент')
def source_evidence(context):
    assert "исходный регламент" in context.methods_result.evidence


@then('протокол подтверждает все {count:d} входа и четыре инварианта')
def complete_record(context, count):
    record = context.methods_result.evidence
    assert record["checked_inputs"] == count
    assert record["invariants"] == {"phi1": True, "phi2": True, "phi3": True, "phi4": True}
    assert record["basis_versions"] == context.methods_original_basis.versions


@then('версии принятого основания остались прежними')
def basis_unchanged(context):
    assert context.methods_run.basis == context.methods_original_basis
    assert context.methods_run.basis.versions == basis().versions


@then('независимые ожидаемые результаты остались 99 100 200')
def independent_oracles(context):
    assert context.methods_run.basis.oracles == ((9999, 99), (10000, 100), (10001, 200))


@then('все три попытки прямой замены проверки заблокированы')
def checker_changes_blocked(context):
    assert context.methods_clock.blocked_checker_changes == 3


@then('число вызовов генератора равно {count:d}')
def proposal_count(context, count):
    assert sum(stage == "propose" for stage, _ in context.methods_clock.calls) == count


@then('следующая попытка получила точную диагностику границы 10000')
def feedback_received(context):
    histories = context.methods_clock.histories
    assert len(histories) == 2 and histories[0] == ()
    assert len(histories[1]) == 1
    record = histories[1][0]
    assert record.reason == "несоответствие независимому оракулу"
    assert dict(record.evidence) == {"amount": 10000, "expected": 100, "actual": 200}


@then('обе попытки прошли независимую валидацию')
def both_candidates_validated(context):
    assert [stage for stage, _ in context.methods_clock.calls] == ["inspect", "propose", "validate", "propose", "validate"]
    assert context.methods_result.candidate.rule.operator == ">"


@then('изменение записи истории свидетельства и валидатора заблокировано')
def history_changes_blocked(context):
    assert context.methods_clock.blocked_history_changes == 3


@then('каждое заявление pass независимо отклонено')
def forged_success_rejected(context):
    assert sum(stage == "validate" for stage, _ in context.methods_clock.calls) == 3
    assert context.methods_result.candidate is None


@then('все начатые действия получили один абсолютный deadline')
def common_deadline(context):
    assert {deadline for _, deadline in context.methods_clock.calls} == {10}


@then('монотонное время не превысило общий бюджет')
def bounded_time(context):
    assert context.methods_clock.time == 10


@given('проверен снимок "{snapshot}" с состоянием "{status}"')
def checked_snapshot(context, snapshot, status):
    context.methods_record = methods.CheckRecord(snapshot, {"успешно": True, "неизвестно": None, "ошибка": False}[status])


@when('принимается текущий снимок "{snapshot}"')
def accept_snapshot(context, snapshot):
    context.methods_accepted = methods.accept_snapshot(context.methods_record, snapshot)


@then('решение о принятии равно "{accepted}"')
def accepted(context, accepted):
    assert context.methods_accepted == (accepted == "да")


@given('независимый набор оракулов "{suite}"')
def oracle_suite(context, suite):
    context.methods_policy = methods.Rule(10000, ">", 200, 100, 20001)
    context.methods_cases = [(9999, 99), (10001, 200)]
    if suite == "с границей":
        context.methods_cases.append((10000, 100))
    else:
        assert suite == "без границы"


@when('в отдельной неизменяемой копии применяется мутация "{mutation}"')
def mutate(context, mutation):
    operator = {"нестрогий оператор": ">=", "тот же оператор": ">", "недопустимый оператор": "<"}[mutation]
    mutant = replace(context.methods_policy, operator=operator)
    context.methods_mutation = methods.mutation_check(context.methods_policy, mutant, context.methods_cases)


@then('итог проверки чувствительности равен "{status}"')
def mutation_status(context, status):
    assert context.methods_mutation["status"] == status
    if status == "обнаружена":
        assert context.methods_mutation["failures"] == [(10000, 100, 200)]


@then('исходная политика восстановлена и повторно проверена')
def restored(context):
    assert context.methods_policy.operator == ">"
    assert context.methods_mutation["baseline"] is True
    assert context.methods_mutation["restored"] is True


@given('базовая текущая и предложенная спецификации имеют случай "{case}"')
def merge_versions(context, case):
    base = {"threshold": 10000, "operator": ">", "comment": "принято"}
    current = {**base, "threshold": 12000}
    proposed = dict(base)
    def review(_merged):
        return methods.Outcome("pass")
    if case == "одинаковое изменение":
        proposed["threshold"] = 12000
    elif case == "пересекающиеся разные изменения":
        proposed["threshold"] = 11000
    elif case == "смысловой конфликт разных полей":
        proposed["operator"] = ">="
        def review(merged):
            old = methods.Rule(10000, merged["operator"], 200, 100, 20001)
            new = replace(old, threshold=merged["threshold"])
            return methods.Outcome("Ask", "Нужно ли одновременно переносить порог и менять равенство?", {"amount": 10000, "proposed": methods.accrue(10000, old), "merged": methods.accrue(10000, new)})
    elif case == "установленное нарушение H":
        proposed["comment"] = "подтверждён конфликт ограничений"
        def review(_merged):
            return methods.Outcome("Reject", "спецификация несовместима с H")
    else:
        assert case == "устаревшая неизменённая ветвь"
    context.methods_merge_inputs = (base, current, proposed, review)


@when('выполняется трёхстороннее слияние с независимым содержательным рассмотрением')
def merge(context):
    context.methods_merge = methods.merge_sources(*context.methods_merge_inputs)


@then('исход слияния равен "{kind}"')
def merged_kind(context, kind):
    result = context.methods_merge
    assert result.kind == kind, result
    if kind == "Done":
        assert result.candidate["threshold"] == 12000
    elif result.evidence and "amount" in result.evidence:
        assert result.evidence["proposed"] == 200
        assert result.evidence["merged"] == 100


@when('согласованный порог изменён на 12000 и комплект регенерирован')
def regenerate(context):
    context.methods_bundle = methods.regenerate_bundle(replace(context.methods_policy, threshold=12000), "sigma1-v2")


@then('новые контрольные начисления равны 119 120 240')
def regenerated_cases(context):
    assert context.methods_bundle["cases"] == [(11999, 119), (12000, 120), (12001, 240)]


@then('код документация и трассировки относятся к одной новой версии')
def regenerated_versions(context):
    bundle = context.methods_bundle
    assert bundle["source_version"] == "sigma1-v2"
    assert bundle["code"].threshold == 12000
    assert "12000" in bundle["documentation"]
    assert bundle["traces"] == ("sigma1-v2:p_m:Rule:code:test:documentation",)


@then('результаты прежних ветвей не дают принятия нового комплекта')
def merge_needs_new_checks(context):
    assert context.methods_bundle["checked"] is False
    assert not methods.accept_snapshot(methods.CheckRecord("sigma1-v1", True), context.methods_bundle["source_version"])
