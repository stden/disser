import pandas as pd

YEAR = 2023
COLS = ["region", "dead_per_100k"]


def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    pop = population[population["year"] == YEAR].copy()
    pop["population"] = pd.to_numeric(pop["population"], errors="coerce")
    pop = pop[pop["population"] > 0].dropna(subset=["region"])
    pop = pop.drop_duplicates("region", keep="first")[["region", "population"]]
    if pop.empty:
        return pd.DataFrame(columns=COLS)

    acc = accidents[accidents["year"] == YEAR].copy()
    acc["dead"] = pd.to_numeric(acc["dead"], errors="coerce").fillna(0)
    dead = acc.groupby("region")["dead"].sum().rename("dead").reset_index()

    df = pop.merge(dead, on="region", how="left")
    df["dead"] = df["dead"].fillna(0)
    df["dead_per_100k"] = df["dead"] / df["population"] * 100000
    mean = df["dead_per_100k"].mean()
    res = df[df["dead_per_100k"] > mean][COLS]
    res = res.sort_values(["dead_per_100k", "region"], ascending=[False, True])
    return res.reset_index(drop=True)


if __name__ == "__main__":
    print(solve(pd.read_csv("accidents.csv"), pd.read_csv("population.csv")))
