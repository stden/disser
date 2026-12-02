import pandas as pd


def solve(accidents, population):
    cols = ["category", "injured_per_accident"]
    df = accidents.copy()
    for c in ("year", "accidents", "injured"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["category", "year"])
    df = df[(df["year"] >= 2022) & (df["year"] <= 2023)]
    df[["accidents", "injured"]] = df[["accidents", "injured"]].fillna(0)
    g = df.groupby("category", as_index=False)[["accidents", "injured"]].sum()
    g = g[g["accidents"] >= 100]
    if g.empty:
        return pd.DataFrame(columns=cols)
    g["injured_per_accident"] = (g["injured"] / g["accidents"]).round(2)
    g = g.sort_values(["injured_per_accident", "category"], ascending=[False, True])
    return g[cols].reset_index(drop=True)
