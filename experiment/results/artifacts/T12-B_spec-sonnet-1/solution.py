import pandas as pd

COLS = ["category", "injured_per_accident"]


def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    df = accidents.copy()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df[df["year"].between(2022, 2023) & df["category"].notna()].copy()
    for c in ("accidents", "injured"):
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    g = df.groupby("category", as_index=False)[["accidents", "injured"]].sum()
    g = g[g["accidents"] >= 100].copy()
    if g.empty:
        return pd.DataFrame(columns=COLS)
    g["injured_per_accident"] = (g["injured"] / g["accidents"]).round(2)
    g = g.sort_values(["injured_per_accident", "category"], ascending=[False, True])
    return g[COLS].reset_index(drop=True)
