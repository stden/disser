import pandas as pd


def solve(accidents, population):
    df = accidents[accidents["year"].between(2022, 2023)].copy()
    df["accidents"] = pd.to_numeric(df["accidents"], errors="coerce").fillna(0)
    df["fatal"] = df["accidents"].where(df["severity"].str.strip() == "со смертельным исходом", 0)
    g = df.groupby("region", as_index=False)[["fatal", "accidents"]].sum()
    g = g[g["accidents"] > 0]
    g["fatal_share"] = g["fatal"] / g["accidents"]
    return g[["region", "fatal_share"]].reset_index(drop=True)
