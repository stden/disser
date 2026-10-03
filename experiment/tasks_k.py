"""Вторая серия: краткие формулировки эксперта, опирающиеся на предметное знание.

Формулировки не содержат формул и правил: так эксперт ставит задачу коллеге,
разделяющему с ним понятийный аппарат. Правильный ответ определяется реестром
знания ``adsl_k.KNOWLEDGE``; эталоны ниже реализуют именно эти определения.
"""

from __future__ import annotations

import pandas as pd

from adsl_k import FATAL
from tasks import Task

SUMMER, WINTER = [6, 7, 8], [1, 2, 12]


def _per_pop(acc, pop, year, num, months=None):
    a = acc[acc.year == year]
    if months:
        a = a[a.month.isin(months)]
    g = a.groupby("region", as_index=False)[num].sum()
    p = pop[(pop.year == year) & (pop.population > 0)][["region", "population"]]
    m = g.merge(p, on="region", how="inner")
    m["value"] = m[num] / m.population * 100_000
    return m


def _severity(df, by):
    g = df.groupby(by, as_index=False)[["dead", "injured"]].sum()
    tot = g.dead + g.injured
    g["severity"] = (g.dead / tot.where(tot > 0) * 100).fillna(0)
    return g


def _e01(acc, pop):
    m = _per_pop(acc, pop, 2023, "dead").rename(columns={"value": "social_risk"})
    m["social_risk"] = m.social_risk.round(2)
    return m.sort_values(["social_risk", "region"], ascending=[False, True]).head(5)


def _e02(acc, pop):
    g = _severity(acc[acc.year == 2023], ["region"])
    g["severity"] = g.severity.round(1)
    return g


def _e03(acc, pop):
    m = _per_pop(acc, pop, 2023, "accidents")
    m = m[m.population >= 1_000_000].rename(columns={"value": "accident_rate"})
    m["accident_rate"] = m.accident_rate.round(2)
    return m


def _e04(acc, pop):
    a = acc[acc.year == 2023]
    s = _severity(a[a.month.isin(SUMMER)], ["region"])[["region", "severity"]].rename(columns={"severity": "severity_summer"})
    w = _severity(a[a.month.isin(WINTER)], ["region"])[["region", "severity"]].rename(columns={"severity": "severity_winter"})
    m = s.merge(w, on="region", how="inner")
    return m.assign(severity_summer=m.severity_summer.round(1), severity_winter=m.severity_winter.round(1))


def _e05(acc, pop):
    a = _per_pop(acc, pop, 2022, "dead")[["region", "value"]].rename(columns={"value": "r22"})
    b = _per_pop(acc, pop, 2023, "dead")[["region", "value"]].rename(columns={"value": "r23"})
    m = a.merge(b, on="region", how="inner")
    m["change_pct"] = ((m.r23 - m.r22) / m.r22.where(m.r22 != 0) * 100).round(1)
    return m


def _e06(acc, pop):
    a = acc[acc.year.isin([2022, 2023])]
    tot = a.groupby("region", as_index=False)["accidents"].sum()
    fat = a[a.severity == FATAL].groupby("region", as_index=False)["accidents"].sum().rename(columns={"accidents": "fatal"})
    m = tot.merge(fat, on="region", how="left").fillna({"fatal": 0})
    m["fatal_share"] = (m.fatal / m.accidents * 100).round(1)
    return m


def _e07(acc, pop):
    g = _severity(acc[acc.month.isin(SUMMER)], ["category"])
    g["severity"] = g.severity.round(1)
    return g


def _e08(acc, pop):
    parts = []
    for y in sorted(acc.year.unique()):
        m = _per_pop(acc, pop, y, "accidents").rename(columns={"value": "accident_rate"})
        m["year"] = y
        parts.append(m.sort_values(["accident_rate", "region"], ascending=[False, True]).head(3))
    out = pd.concat(parts)
    out["accident_rate"] = out.accident_rate.round(2)
    return out


def _e09(acc, pop):
    m = _per_pop(acc, pop, 2023, "dead")
    country = m.dead.sum() / m.population.sum() * 100_000
    m = m[m.value > country].rename(columns={"value": "social_risk"})
    m = m.sort_values(["social_risk", "region"], ascending=[False, True])
    m["social_risk"] = m.social_risk.round(2)
    return m


def _e10(acc, pop):
    m = _per_pop(acc, pop, 2023, "accidents", months=WINTER)
    m = m[m.population >= 1_000_000].rename(columns={"value": "accident_rate"})
    m["accident_rate"] = m.accident_rate.round(2)
    return m


TASKS_K = (
    Task("E01", "Социальный риск по регионам за 2023 год: пять худших регионов.", ("region", "social_risk"), _e01, decimals=2),
    Task("E02", "Тяжесть последствий ДТП по регионам за 2023 год.", ("region", "severity"), _e02, decimals=1),
    Task("E03", "Аварийность в крупных регионах в 2023 году.", ("region", "accident_rate"), _e03, decimals=2),
    Task("E04", "Тяжесть последствий летом и зимой 2023 года по регионам.", ("region", "severity_summer", "severity_winter"), _e04, decimals=1),
    Task("E05", "Как изменился социальный риск в 2023 году по сравнению с 2022 годом по регионам.", ("region", "change_pct"), _e05, decimals=1),
    Task("E06", "Доля смертельных ДТП по регионам за 2022–2023 годы.", ("region", "fatal_share"), _e06, decimals=1),
    Task("E07", "Тяжесть последствий по категориям ДТП в летний период за все годы наблюдений.", ("category", "severity"), _e07, decimals=1),
    Task("E08", "Три региона с наибольшей аварийностью в каждом году.", ("year", "region", "accident_rate"), _e08, decimals=2),
    Task("E09", "В каких регионах социальный риск в 2023 году был выше, чем в среднем по стране?", ("region", "social_risk"), _e09, decimals=2),
    Task("E10", "Аварийность зимой 2023 года в крупных регионах.", ("region", "accident_rate"), _e10, decimals=2),
)
