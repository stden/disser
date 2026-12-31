import pandas as pd


def solve(accidents, population):
    df = accidents.copy()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["accidents"] = pd.to_numeric(df["accidents"], errors="coerce").fillna(0)
    df = df[df["year"].between(2022, 2023)].copy()
    df["severity"] = df["severity"].astype(str).str.strip().str.lower()
    df["fatal"] = df["accidents"].where(df["severity"] == "со смертельным исходом", 0)
    g = df.groupby("region", as_index=False).agg(total=("accidents", "sum"), fatal=("fatal", "sum"))
    g = g[g["total"] > 0].copy()
    g["fatal_share"] = g["fatal"] / g["total"]
    return g[["region", "fatal_share"]].sort_values("region").reset_index(drop=True)
