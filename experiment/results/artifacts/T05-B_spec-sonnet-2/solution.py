import pandas as pd

COLS = ["region", "category", "share_pct"]


def solve(accidents, population=None):
    df = accidents[accidents["year"] == 2023].copy()
    df = df.dropna(subset=["region", "category"])
    df["accidents"] = pd.to_numeric(df["accidents"], errors="coerce").fillna(0)
    pair = df.groupby(["region", "category"], as_index=False)["accidents"].sum()
    if pair.empty:
        return pd.DataFrame(columns=COLS)
    total = pair.groupby("region")["accidents"].transform("sum")
    keep = total > 0
    pair = pair[keep].copy()
    total = total[keep]
    # round half up to 0.1 with exact integer arithmetic: floor((2000*a + t) / (2t))
    a = pair["accidents"].round().astype("int64")
    t = total.round().astype("int64")
    pair["share_pct"] = ((2000 * a + t) // (2 * t)) / 10.0
    pair = pair.sort_values(["region", "category"]).reset_index(drop=True)
    return pair[COLS]
