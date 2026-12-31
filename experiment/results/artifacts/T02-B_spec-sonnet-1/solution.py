import pandas as pd


def solve(accidents, population):
    cols = ["region", "dead_per_100k"]
    a = accidents[["region", "year", "dead"]].copy()
    p = population[["region", "year", "population"]].copy()
    a["year"] = pd.to_numeric(a["year"], errors="coerce")
    p["year"] = pd.to_numeric(p["year"], errors="coerce")
    a = a[(a["year"] == 2023) & a["region"].notna()].copy()
    p = p[(p["year"] == 2023) & p["region"].notna()].copy()
    a["region"] = a["region"].astype(str).str.strip()
    p["region"] = p["region"].astype(str).str.strip()
    a["dead"] = pd.to_numeric(a["dead"], errors="coerce").fillna(0)
    p["population"] = pd.to_numeric(p["population"], errors="coerce")
    p = p[p["population"] > 0].drop_duplicates("region", keep="last")

    dead = a.groupby("region", as_index=False)["dead"].sum()
    m = dead.merge(p[["region", "population"]], on="region", how="inner")
    if m.empty:
        return pd.DataFrame(columns=cols)
    m["dead_per_100k"] = (m["dead"] / m["population"] * 100000).round(2)
    m = m.sort_values(["dead_per_100k", "region"], ascending=[False, True])
    return m[cols].head(5).reset_index(drop=True)
