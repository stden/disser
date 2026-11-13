import pandas as pd


def solve(accidents, population):
    a = accidents[accidents["year"] == 2023]
    g = a.groupby("region", as_index=False)[["dead", "injured"]].sum()
    total = g["dead"] + g["injured"]
    # тяжесть последствий: погибшие на 100 пострадавших (погибшие + раненые)
    g["severity"] = (g["dead"] / total.where(total > 0) * 100).round(2)
    return g[["region", "severity"]].reset_index(drop=True)
