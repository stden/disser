#!/usr/bin/env python3
"""Синтетические данные ДТП в схеме пилотного проекта (data_catalog: ACCIDENTS_COLUMNS, POPULATION_COLUMNS).

Два независимых набора:
- ``data/sample``  — выдаётся агенту для отладки решения;
- ``data/holdout`` — скрыт от агента, на нём проверяется результат.

Наборы различаются зерном генератора и составом регионов; в holdout намеренно
включены граничные случаи, которые встречаются в реальных выгрузках:
регион-год без данных о населении, регион с населением, но без ДТП,
регион без пострадавших (погибших и раненых — ноль), регион без данных за 2022 год.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).parent / "data"
CATEGORIES = ["наезд на пешехода", "наезд на препятствие", "опрокидывание", "столкновение", "съезд с дороги"]
SEVERITIES = ["лёгкий вред", "тяжёлый вред", "со смертельным исходом"]
SEASON = np.array([0.75, 0.7, 0.8, 0.9, 1.05, 1.15, 1.25, 1.25, 1.1, 1.05, 0.95, 0.9])

SAMPLE_REGIONS = ["Алтайский край", "Белгородская область", "Владимирская область", "Республика Карелия",
                  "Краснодарский край", "Курская область", "Новгородская область", "Омская область",
                  "Пермский край", "Ростовская область", "Тульская область", "Ярославская область"]
HOLDOUT_REGIONS = ["Амурская область", "Брянская область", "Вологодская область", "Республика Коми",
                   "Красноярский край", "Липецкая область", "Мурманская область", "Орловская область",
                   "Псковская область", "Самарская область", "Тверская область", "Удмуртская Республика",
                   "Чувашская Республика", "Ненецкий автономный округ", "Магаданская область"]


def generate(regions: list[str], years: range, seed: int, edge_cases: bool) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    size = {r: rng.uniform(0.3, 3.0) for r in regions}
    rows, pop_rows = [], []
    for r in regions:
        base_pop = int(size[r] * 1_000_000)
        for y in years:
            pop_rows.append((r, y, int(base_pop * (1 - 0.004 * (y - years.start)))))
            for m in range(1, 13):
                for cat in CATEGORIES:
                    for sev_i, sev in enumerate(SEVERITIES):
                        if rng.random() < 0.35:
                            continue  # разреженность: не все сочетания встречаются в каждом месяце
                        lam = size[r] * SEASON[m - 1] * [9, 3, 0.8][sev_i]
                        acc = int(rng.poisson(lam))
                        if acc == 0:
                            continue
                        dead = int(rng.integers(acc, 2 * acc)) if sev_i == 2 else 0
                        injured = int(rng.poisson(acc * [1.3, 1.6, 0.9][sev_i]))
                        rows.append((r, y, m, cat, sev, acc, dead, injured))
    acc = pd.DataFrame(rows, columns=["region", "year", "month", "category", "severity", "accidents", "dead", "injured"])
    pop = pd.DataFrame(pop_rows, columns=["region", "year", "population"])
    if edge_cases:
        # регион-год без данных о населении
        pop = pop[~((pop.region == regions[0]) & (pop.year == 2023))]
        # регион без данных за 2022 год (для сравнения год к году)
        acc = acc[~((acc.region == regions[1]) & (acc.year == 2022))]
        # регион без пострадавших: только ДТП с материальным ущербом
        small = regions[-2]
        acc.loc[acc.region == small, ["dead", "injured"]] = 0
        acc = acc[~((acc.region == small) & (acc.severity == "со смертельным исходом"))]
        # регион с населением, но без ДТП
        acc = acc[acc.region != regions[-1]]
    return acc.reset_index(drop=True), pop.reset_index(drop=True)


def main() -> None:
    for name, regions, years, seed, edge in (
        ("sample", SAMPLE_REGIONS, range(2019, 2024), 11, False),
        ("holdout", HOLDOUT_REGIONS, range(2019, 2025), 2026, True),
    ):
        acc, pop = generate(regions, years, seed, edge)
        out = ROOT / name
        out.mkdir(parents=True, exist_ok=True)
        acc.to_csv(out / "accidents.csv", index=False)
        pop.to_csv(out / "population.csv", index=False)
        print(f"{name}: {len(acc)} строк ДТП, {len(pop)} строк населения")


if __name__ == "__main__":
    main()
