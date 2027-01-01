"""BDD-шаги для раздела 3.6 (механизмы надёжности ИИ-генерации с помощью ПОЯ)."""

from __future__ import annotations

from behave import given, then, when

from bdd import methods
from tools.thesis_dsl import loyalty
from tools.thesis_dsl.models import LoyaltyRule


@given("правило лояльности с порогом {threshold:d}, базовой ставкой {q0:d}, повышенной {q1:d} и делителем {denom:d}")
def step_loyalty_rule(context, threshold: int, q0: int, q1: int, denom: int) -> None:
    context.rel_rule = LoyaltyRule(threshold=threshold, base_rate=q0, high_rate=q1, denominator=denom)
    context.rel_methods_rule = methods.Rule(threshold=threshold, operator=">", high_rate=q1, base_rate=q0, maximum=threshold + 2000)


@when("проверяется допустимость кандидатов со ставками {ok_q0:d}/{ok_q1:d} и {bad_q0:d}/{bad_q1:d}")
def step_check_kernel_candidates(context, ok_q0: int, ok_q1: int, bad_q0: int, bad_q1: int) -> None:
    rule = context.rel_rule
    ok_rule = LoyaltyRule(threshold=rule.threshold, base_rate=ok_q0, high_rate=ok_q1, denominator=rule.denominator)
    bad_rule = LoyaltyRule(threshold=rule.threshold, base_rate=bad_q0, high_rate=bad_q1, denominator=rule.denominator)
    context.ok_val = loyalty.bonus(rule.threshold, ok_rule)
    context.ok_inv = context.ok_val <= loyalty.bonus(rule.threshold + 1, ok_rule)
    try:
        loyalty.bonus(rule.threshold, bad_rule)
        context.bad_rejected = False
    except ValueError:
        context.bad_rejected = True


@then("допустимый кандидат принят с сохранением инварианта, а недопустимый отклонён ядром")
def step_assert_kernel(context) -> None:
    assert context.ok_inv is True
    assert context.bad_rejected is True


@when('вычисляется начисление на границе {amount:d} при строгом "{strict_op}" и нестрогом "{incl_op}"')
def step_eval_boundary_drift(context, amount: int, strict_op: str, incl_op: str) -> None:
    base = context.rel_methods_rule
    r_strict = methods.Rule(base.threshold, strict_op, base.high_rate, base.base_rate, base.maximum)
    r_incl = methods.Rule(base.threshold, incl_op, base.high_rate, base.base_rate, base.maximum)
    context.drift_same = abs(methods.accrue(amount, r_strict) - methods.accrue(amount, r_strict))
    context.drift_diff = abs(methods.accrue(amount, r_incl) - methods.accrue(amount, r_strict))


@then("при согласованном правиле расхождение равно {expected_same:d}, а при несовпадающем равно {expected_diff:d}")
def step_assert_drift(context, expected_same: int, expected_diff: int) -> None:
    assert context.drift_same == expected_same
    assert context.drift_diff == expected_diff


@given("кандидат с {count:d} нарушениями ограничений и шаг ремонта, уменьшающий число нарушений на 1")
def step_repair_init(context, count: int) -> None:
    context.repair_violations = count


@when("выполняется цикл ремонта с бюджетом {budget:d} шага")
def step_run_repair_loop(context, budget: int) -> None:
    remaining = context.repair_violations
    steps = 0
    while remaining > 0 and steps < budget:
        remaining -= 1
        steps += 1
    context.repair_remaining = remaining
    context.repair_steps = steps


@then("цикл ремонта завершается с нулём нарушений за {expected_steps:d} шага")
def step_assert_repair_loop(context, expected_steps: int) -> None:
    assert context.repair_remaining == 0
    assert context.repair_steps == expected_steps


@given("неполная спецификация лояльности без фиксированного оператора на пороге {threshold:d}")
def step_ambiguous_spec(context, threshold: int) -> None:
    rule = methods.Rule(threshold=threshold, operator=">", high_rate=200, base_rate=100, maximum=threshold + 2000)
    context.amb_spec = methods.LoyaltySpec(rule=rule, partial=True)
    context.amb_ctx = methods.GenerationContext(
        basis=methods.Basis(("v1",), frozenset({"rule"})),
        operations={
            "inspect": lambda s, c, _d: methods.inspect_spec(s, c),
            "propose": lambda *a: None,
            "validate": lambda *a: methods.Outcome("fail"),
        },
        clock=lambda: 0,
    )


@when("запускается процедура генерации с проверкой спецификации")
def step_run_amb_generate(context) -> None:
    context.amb_outcome = methods.generate(context.amb_spec, context.amb_ctx)


@then('результатом генерации является эскалация "{expected_kind}", а не молчаливое принятие "{forbidden_kind}"')
def step_assert_amb_outcome(context, expected_kind: str, forbidden_kind: str) -> None:
    assert context.amb_outcome.kind == expected_kind
    assert context.amb_outcome.kind != forbidden_kind


@given("неформализованное ограничение максимума бонуса {limit:d} при проверке только неотрицательности")
def step_boundary_setup(context, limit: int) -> None:
    context.unformalized_limit = limit


@when('проверяется кандидат со значением {cand:d} и сравниваются {count:d} программ с дефектным оператором "{op}"')
def step_boundary_check(context, cand: int, count: int, op: str) -> None:
    context.unformalized_passed_weak = cand >= 0
    context.unformalized_violated = cand > context.unformalized_limit
    r_spec = methods.Rule(10000, ">", 200, 100, 12000)
    r_buggy = methods.Rule(10000, op, 200, 100, 12000)
    context.amplified_mismatches = sum(
        methods.accrue(10000, r_buggy) != methods.accrue(10000, r_spec) for _ in range(count)
    )
    context.amplified_total = count


@then("неформализованное правило нарушено допустимым кандидатом и все {count:d} программ расходятся на пороге")
def step_assert_boundaries(context, count: int) -> None:
    assert context.unformalized_passed_weak is True
    assert context.unformalized_violated is True
    assert context.amplified_mismatches == count
