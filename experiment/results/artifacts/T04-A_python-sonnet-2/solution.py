import pandas as pd


def solve(accidents, population):
    df = accidents.copy()
    df["accidents"] = pd.to_numeric(df["accidents"], errors="coerce")
    df = df.dropna(subset=["region", "year", "accidents"])
    p = df[df["year"].isin([2022, 2023])].pivot_table(
        index="region", columns="year", values="accidents", aggfunc="sum")
    if 2022 not in p.columns or 2023 not in p.columns:
        return pd.DataFrame(columns=["region", "change_pct"])
    p = p.dropna(subset=[2022, 2023])
    p = p[p[2022] != 0]
    res = ((p[2023] - p[2022]) / p[2022] * 100).round(1)
    return res.rename("change_pct").reset_index()[["region", "change_pct"]]
