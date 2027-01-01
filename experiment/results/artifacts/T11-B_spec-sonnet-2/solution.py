import numpy as np
import pandas as pd

YEAR = 2023
ORDER = ["лёгкий вред", "тяжёлый вред", "со смертельным исходом"]
COLS = ["severity", "accidents_per_10k"]


def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    a = accidents.copy()
    p = population.copy()
    a["region"] = a["region"].astype(str).str.strip()
    p["region"] = p["region"].astype(str).str.strip()
    a = a[(a["year"] == YEAR) & a["severity"].notna()].copy()
    p = p[(p["year"] == YEAR) & p["population"].notna()]
    p = p.drop_duplicates("region", keep="last")
    if a.empty:
        return pd.DataFrame({c: [] for c in COLS})

    a["accidents"] = pd.to_numeric(a["accidents"], errors="coerce").fillna(0)
    total_pop = float(pd.to_numeric(p["population"]).sum())
    sev = sorted(a["severity"].unique(),
                 key=lambda s: (ORDER.index(s) if s in ORDER else len(ORDER), s))
    ok = a[a["region"].isin(set(p["region"]))]
    sums = ok.groupby("severity")["accidents"].sum()
    rows = []
    for s in sev:
        n = float(sums.get(s, 0.0))
        v = round(n / total_pop * 10000, 3) if total_pop > 0 else np.nan
        rows.append((s, v))
    return pd.DataFrame(rows, columns=COLS)
