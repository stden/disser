import pandas as pd


def solve(accidents, population):
    a = accidents[accidents["year"].between(2022, 2023)]
    total = a.groupby("region")["accidents"].sum()
    fatal = (a[a["severity"] == "со смертельным исходом"]
             .groupby("region")["accidents"].sum().reindex(total.index, fill_value=0))
    share = fatal / total * 100
    share = share[total > 0]
    res = share.rename("fatal_share").reset_index()
    res = res.sort_values(["fatal_share", "region"], ascending=[False, True])
    res["fatal_share"] = res["fatal_share"].round(1)
    return res.reset_index(drop=True)[["region", "fatal_share"]]
