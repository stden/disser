import pandas as pd


def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    accidents_2023 = accidents[accidents['year'] == 2023].copy()
    population_2023 = population[population['year'] == 2023].copy()

    dead_by_region = accidents_2023.groupby('region')['dead'].sum().reset_index()
    dead_by_region.columns = ['region', 'dead']

    population_2023_clean = population_2023[['region', 'population']].copy()

    merged = dead_by_region.merge(population_2023_clean, on='region', how='inner')

    merged['dead_per_100k'] = (merged['dead'] / merged['population']) * 100000
    merged['dead_per_100k'] = merged['dead_per_100k'].round(2)

    result = merged[['region', 'dead_per_100k']].copy()

    result = result.sort_values(by=['dead_per_100k', 'region'], ascending=[False, True])

    result = result.head(5).reset_index(drop=True)

    return result
