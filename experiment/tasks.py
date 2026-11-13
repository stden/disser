"""Задачи эксперта-аналитика ДТП: формулировка на естественном языке + эталон на pandas.

Формулировки написаны так, как их ставит эксперт предметной области, и одинаковы
во всех условиях эксперимента. Каждая задача фиксирует имена выходных столбцов —
это минимальный интерфейс, без которого автоматическая проверка невозможна.

Поля ``Task``:
- ``sort`` — порядок строк значим (сравнение построчно); иначе строки сравниваются
  после сортировки по всем столбцам;
- ``decimals`` — точность округления, заданная в формулировке (допуск сравнения —
  одна единица последнего знака, чтобы не штрафовать различия правил округления).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import pandas as pd


@dataclass(frozen=True)
class Task:
    id: str
    text: str
    columns: tuple[str, ...]
    reference: Callable[[pd.DataFrame, pd.DataFrame], pd.DataFrame]
    sort: bool = False
    decimals: int | None = None


def _t01(acc, pop):
    g = acc[acc.year == 2023].groupby("region", as_index=False)[["accidents", "dead"]].sum()
    return g.sort_values(["accidents", "region"], ascending=[False, True])


def _rate_2023(acc, pop):
    d = acc[acc.year == 2023].groupby("region", as_index=False)["dead"].sum()
    p = pop[pop.year == 2023][["region", "population"]]
    m = d.merge(p, on="region", how="inner")
    m["dead_per_100k"] = m.dead / m.population * 100_000
    return m


def _t02(acc, pop):
    m = _rate_2023(acc, pop)
    m["dead_per_100k"] = m.dead_per_100k.round(2)
    return m.sort_values(["dead_per_100k", "region"], ascending=[False, True]).head(5)


def _t03(acc, pop):
    g = acc.groupby("region", as_index=False)[["dead", "injured"]].sum()
    g = g[(g.dead + g.injured) > 0]
    g["severity_index"] = (g.dead / (g.dead + g.injured) * 100).round(1)
    return g


def _t04(acc, pop):
    g = acc[acc.year.isin([2022, 2023])].groupby(["region", "year"])["accidents"].sum().unstack()
    g = g.dropna(subset=[2022, 2023])
    g = g[g[2022] > 0]
    out = ((g[2023] - g[2022]) / g[2022] * 100).round(1).rename("change_pct").reset_index()
    return out


def _t05(acc, pop):
    a = acc[acc.year == 2023]
    g = a.groupby(["region", "category"], as_index=False)["accidents"].sum()
    g["share_pct"] = (g.accidents / g.groupby("region").accidents.transform("sum") * 100).round(1)
    return g


def _t06(acc, pop):
    ym = acc.groupby(["year", "month"], as_index=False)["accidents"].sum()
    mm = ym.groupby("month", as_index=False)["accidents"].mean()
    mm["seasonal_index"] = (mm.accidents / mm.accidents.mean()).round(3)
    return mm


def _t07(acc, pop):
    m = _rate_2023(acc, pop)
    return m[m.dead_per_100k > m.dead_per_100k.mean()].sort_values(["dead_per_100k", "region"], ascending=[False, True])


def _t08(acc, pop):
    a = acc[acc.year == 2023].groupby(["region", "month"], as_index=False)["dead"].sum()
    a["has"] = (a.dead > 0).astype(int)
    return a.groupby("region", as_index=False)["has"].sum().rename(columns={"has": "months_with_deaths"})


def _t09(acc, pop):
    g = acc.groupby(["year", "region"], as_index=False)["accidents"].sum()
    g = g.sort_values(["year", "accidents", "region"], ascending=[True, False, True])
    g["rank"] = g.groupby("year").cumcount() + 1
    return g[g["rank"] <= 3].sort_values(["year", "rank"])


def _t10(acc, pop):
    m = acc[acc.year == 2023].groupby("month", as_index=False)["dead"].sum().sort_values("month")
    m["dead_cumulative"] = m.dead.cumsum()
    return m


def _t11(acc, pop):
    p = pop[pop.year == 2023]
    a = acc[(acc.year == 2023) & acc.region.isin(p.region)]
    g = a.groupby("severity", as_index=False)["accidents"].sum()
    g["accidents_per_10k"] = (g.accidents / p.population.sum() * 10_000).round(3)
    return g


def _t12(acc, pop):
    a = acc[acc.year.isin([2022, 2023])]
    g = a.groupby("category", as_index=False)[["injured", "accidents"]].sum()
    g = g[g.accidents >= 100]
    g["injured_per_accident"] = (g.injured / g.accidents).round(2)
    return g.sort_values(["injured_per_accident", "category"], ascending=[False, True])


TASKS = (
    Task("T01", "Сколько ДТП и погибших было в каждом регионе в 2023 году? Отсортируй по числу ДТП по убыванию, "
                "при равенстве — по названию региона.",
         ("region", "accidents", "dead"), _t01, sort=True),
    Task("T02", "Смертность в ДТП на 100 тыс. населения по регионам за 2023 год: число погибших, делённое на "
                "население региона и умноженное на 100 000, округлить до двух знаков. Регионы, по которым нет данных "
                "о населении за 2023 год, не включать. Покажи пять регионов с наибольшей смертностью "
                "(при равенстве — по названию региона).",
         ("region", "dead_per_100k"), _t02, sort=True, decimals=2),
    Task("T03", "Тяжесть последствий ДТП по каждому региону за весь период наблюдений: погибшие / (погибшие + раненые) "
                "× 100, округлить до одного знака. Регионы, где не было ни погибших, ни раненых, исключить.",
         ("region", "severity_index"), _t03, decimals=1),
    Task("T04", "Как изменилось число ДТП в 2023 году по сравнению с 2022 годом в каждом регионе, в процентах: "
                "(ДТП 2023 − ДТП 2022) / ДТП 2022 × 100, округлить до одного знака. Учитывать только регионы, "
                "по которым есть данные за оба года.",
         ("region", "change_pct"), _t04, decimals=1),
    Task("T05", "Доля каждой категории ДТП в общем числе ДТП региона за 2023 год, в процентах, округлить до одного "
                "знака. Для каждой пары «регион — категория», встречающейся в данных.",
         ("region", "category", "share_pct"), _t05, decimals=1),
    Task("T06", "Сезонный индекс аварийности по стране в целом: для каждого месяца возьми суммарное по всем регионам "
                "число ДТП в этом месяце каждого года и усредни по годам; индекс месяца — это среднее значение месяца, "
                "делённое на среднее этих двенадцати значений. Округлить до трёх знаков.",
         ("month", "seasonal_index"), _t06, decimals=3),
    Task("T07", "Какие регионы в 2023 году имели смертность в ДТП на 100 тыс. населения выше средней по регионам "
                "(простое среднее значений смертности регионов, без взвешивания по населению)? Регионы без данных о "
                "населении за 2023 год в расчёт не брать. Округлять не нужно; отсортируй по убыванию смертности.",
         ("region", "dead_per_100k"), _t07, sort=True),
    Task("T08", "Сколько месяцев 2023 года в каждом регионе были «месяцами с погибшими», то есть месяцами, когда в ДТП "
                "погиб хотя бы один человек? Регионы, в которых в 2023 году были ДТП, но не было погибших, тоже "
                "показать — с нулём.",
         ("region", "months_with_deaths"), _t08),
    Task("T09", "Ранжируй регионы по общему числу ДТП внутри каждого года: ранг 1 — регион с наибольшим числом ДТП, "
                "при равенстве числа ДТП меньший ранг получает регион, идущий раньше по алфавиту. Покажи только "
                "тройку лидеров каждого года, по возрастанию года и ранга.",
         ("year", "region", "rank"), _t09, sort=True),
    Task("T10", "Число погибших в ДТП по стране нарастающим итогом по месяцам 2023 года.",
         ("month", "dead_cumulative"), _t10),
    Task("T11", "Число ДТП на 10 тыс. населения по каждой степени тяжести (поле severity) в целом по стране за 2023 год: "
                "сумма ДТП этой степени тяжести, делённая на суммарное население всех регионов, по которым есть данные "
                "о населении за 2023 год, и умноженная на 10 000. ДТП в регионах без данных о населении за 2023 год "
                "не учитывать. Округлить до трёх знаков.",
         ("severity", "accidents_per_10k"), _t11, decimals=3),
    Task("T12", "Среднее число раненых на одно ДТП по категориям ДТП за 2022–2023 годы, округлить до двух знаков. "
                "Показать только категории, по которым за эти два года было не меньше 100 ДТП; отсортировать по "
                "убыванию показателя, при равенстве — по названию категории.",
         ("category", "injured_per_accident"), _t12, sort=True, decimals=2),
)
