import pandas as pd


def solve(accidents, population):
    df = accidents.copy()
    df["dead"] = pd.to_numeric(df["dead"], errors="coerce").fillna(0)
    df["injured"] = pd.to_numeric(df["injured"], errors="coerce").fillna(0)
    g = df.groupby("region", as_index=False)[["dead", "injured"]].sum()
    g = g[(g["dead"] + g["injured"]) > 0].copy()
    g["severity_index"] = (g["dead"] / (g["dead"] + g["injured"]) * 100).round(1)
    return g[["region", "severity_index"]].reset_index(drop=True)
