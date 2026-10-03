import pandas as pd

def solve(accidents, population):
    # Filter for 2023 year
    accidents_2023 = accidents[accidents['year'] == 2023]
    population_2023 = population[population['year'] == 2023]

    # Filter for large regions (population >= 1 million)
    large_regions = population_2023[population_2023['population'] >= 1_000_000]

    # Aggregate accidents by region in 2023
    accidents_by_region = accidents_2023.groupby('region')['accidents'].sum().reset_index()

    # Merge with large regions population data
    result = accidents_by_region.merge(
        large_regions[['region', 'population']],
        on='region',
        how='inner'
    )

    # Calculate accident rate (per 100,000 population)
    result['accident_rate'] = (result['accidents'] / result['population'] * 100_000).round(2)

    # Sort by accident_rate descending, then by region name ascending
    result = result.sort_values(
        by=['accident_rate', 'region'],
        ascending=[False, True]
    )

    # Return only required columns
    return result[['region', 'accident_rate']].reset_index(drop=True)
