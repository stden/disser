"""Декларативные параметры сквозной программы лояльности."""

from .models import BoundaryRow, LoyaltyRule

BASE_RULE = LoyaltyRule(threshold=10000)
UPDATED_RULE = LoyaltyRule(threshold=12000)


def bonus(amount: int, rule: LoyaltyRule = BASE_RULE) -> int:
    """Бонус в минимальных денежных единицах; высокая ставка строго выше T."""
    if type(amount) is not int or amount < 0:
        raise ValueError("Сумма должна быть неотрицательным целым числом")
    if any(type(value) is not int for value in (
        rule.threshold, rule.base_rate, rule.high_rate, rule.denominator
    )):
        raise ValueError("Параметры правила должны быть целыми числами")
    if rule.threshold <= 0 or rule.denominator <= 0:
        raise ValueError("Порог и знаменатель должны быть положительными целыми числами")
    if not (0 <= rule.base_rate < rule.high_rate <= rule.denominator):
        raise ValueError("Ставки должны удовлетворять условию 0 <= base_rate < high_rate <= denominator")
    rate = rule.high_rate if amount > rule.threshold else rule.base_rate
    return amount * rate // rule.denominator


def boundary_rows(rule: LoyaltyRule = BASE_RULE) -> tuple[BoundaryRow, ...]:
    return tuple(BoundaryRow(amount, bonus(amount, rule))
                 for amount in (rule.threshold - 1, rule.threshold, rule.threshold + 1))
