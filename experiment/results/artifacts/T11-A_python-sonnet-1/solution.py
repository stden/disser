import pandas as pd


def solve(accidents, population):
    pop = population[population["year"] == 2023].dropna(subset=["population"])
    pop = pop.drop_duplicates("region", keep="last")
    total = pop["population"].sum()
    acc = accidents[accidents["year"] == 2023]
    sev = acc["severity"].dropna().unique()
    acc = acc[acc["region"].isin(pop["region"])]
    s = acc.groupby("severity")["accidents"].sum().reindex(sev, fill_value=0)
    vals = (s / total * 10000).round(3) if total else s * float("nan")
    return pd.DataFrame({"severity": s.index, "accidents_per_10k": vals.values})
