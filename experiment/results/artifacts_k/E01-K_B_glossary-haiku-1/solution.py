import pandas as pd


def solve(accidents, population):
    """
    Calculate the 5 worst regions by social risk for 2023.

    Social risk = number of dead per 100,000 population.

    Returns DataFrame with columns: region, social_risk
    """
    accidents_2023 = accidents[accidents['year'] == 2023].copy()
    population_2023 = population[population['year'] == 2023].copy()

    dead_by_region = accidents_2023.groupby('region')['dead'].sum().reset_index()
    dead_by_region.columns = ['region', 'dead']

    result = dead_by_region.merge(
        population_2023[['region', 'population']],
        on='region',
        how='inner'
    )

    result['social_risk'] = (result['dead'] / result['population'] * 100000).round(2)

    result = result.sort_values(
        by=['social_risk', 'region'],
        ascending=[False, True]
    )

    result = result.head(5)[['region', 'social_risk']]

    return result
