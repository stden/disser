import pandas as pd


def solve(accidents, population):
    df = accidents.copy()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df[(df["year"] == 2023) & df["region"].notna()].copy()
    df["region"] = df["region"].astype(str).str.strip()
    df["dead"] = pd.to_numeric(df["dead"], errors="coerce").fillna(0)
    acc = pd.to_numeric(df["accidents"], errors="coerce")
    df["month"] = pd.to_numeric(df["month"], errors="coerce")

    cand = df[(acc != 0) | (df["dead"] > 0)]["region"].unique()
    ok = df[df["month"].between(1, 12)]
    monthly = ok.groupby(["region", "month"])["dead"].sum()
    counts = (monthly > 0).groupby(level="region").sum()

    out = pd.DataFrame({"region": sorted(cand)}, dtype=object)
    out["months_with_deaths"] = out["region"].map(counts).fillna(0).astype(int)
    return out.reset_index(drop=True)
