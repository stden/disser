import numpy as np
import pandas as pd

YEAR = 2023
ORDER = ["лёгкий вред", "тяжёлый вред", "со смертельным исходом"]


def solve(accidents, population):
    cols = ["severity", "accidents_per_10k"]
    a = accidents.copy()
    p = population.copy()
    a["region"] = a["region"].astype(str).str.strip()
    p["region"] = p["region"].astype(str).str.strip()

    p = p[p["year"] == YEAR]
    p = p.assign(population=pd.to_numeric(p["population"], errors="coerce"))
    p = p.dropna(subset=["population"])
    p = p.drop_duplicates("region", keep="first")
    total = p["population"].sum()

    a = a[(a["year"] == YEAR) & a["region"].isin(set(p["region"]))]
    a = a.dropna(subset=["severity"])
    a = a.assign(accidents=pd.to_numeric(a["accidents"], errors="coerce").fillna(0))
    if a.empty:
        return pd.DataFrame(columns=cols)

    s = a.groupby("severity")["accidents"].sum()
    rest = sorted(x for x in s.index if x not in ORDER)
    idx = [x for x in ORDER if x in s.index] + rest
    s = s.loc[idx]
    if total == 0 or p.empty:
        vals = np.full(len(s), np.nan)
    else:
        vals = (s.values / total * 10000).round(3)
    return pd.DataFrame({"severity": list(s.index), "accidents_per_10k": vals})
