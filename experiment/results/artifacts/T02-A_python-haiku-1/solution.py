import pandas as pd


def solve(accidents, population):
    # Filter accidents for year 2023
    accidents_2023 = accidents[accidents['year'] == 2023]

    # Sum deaths by region for 2023
    deaths_by_region = accidents_2023.groupby('region')['dead'].sum().reset_index()
    deaths_by_region.columns = ['region', 'total_dead']

    # Filter population for year 2023
    population_2023 = population[population['year'] == 2023]
    population_2023 = population_2023[['region', 'population']]

    # Merge deaths and population
    result = deaths_by_region.merge(population_2023, on='region', how='inner')

    # Calculate mortality per 100k
    result['dead_per_100k'] = (result['total_dead'] / result['population'] * 100000).round(2)

    # Select required columns
    result = result[['region', 'dead_per_100k']]

    # Sort by dead_per_100k descending, then by region ascending
    result = result.sort_values(['dead_per_100k', 'region'], ascending=[False, True])

    # Take top 5
    result = result.head(5)

    return result
