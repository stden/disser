import pandas as pd


def solve(accidents, population):
    df = accidents.copy()
    df["region"] = df["region"].astype(str).str.strip()
    p = df[df["year"].isin([2022, 2023])].pivot_table(
        index="region", columns="year", values="accidents", aggfunc="sum")
    for y in (2022, 2023):
        if y not in p.columns:
            p[y] = float("nan")
    p = p.dropna(subset=[2022, 2023])
    p = p[p[2022] != 0]
    res = ((p[2023] - p[2022]) / p[2022] * 100).round(1)
    return res.rename("change_pct").reset_index()[["region", "change_pct"]]
