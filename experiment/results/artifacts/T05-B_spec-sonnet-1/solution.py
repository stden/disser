import pandas as pd

COLS = ["region", "category", "share_pct"]


def solve(accidents, population):
    df = accidents[accidents["year"] == 2023].copy()
    df = df.dropna(subset=["region", "category"])
    df["accidents"] = pd.to_numeric(df["accidents"], errors="coerce").fillna(0)
    if df.empty:
        return pd.DataFrame({c: [] for c in COLS})
    g = df.groupby(["region", "category"], as_index=False)["accidents"].sum()
    total = g.groupby("region")["accidents"].transform("sum")
    keep = total > 0
    g, total = g[keep].copy(), total[keep]
    g["share_pct"] = (100.0 * g["accidents"] / total).round(1)
    g = g.sort_values(["region", "category"]).reset_index(drop=True)
    return g[COLS]
