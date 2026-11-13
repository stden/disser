import pandas as pd


def solve(accidents, population):
    """
    Find top 3 regions with highest accident rate for each year.

    accident_rate = number of accidents per 100k population, rounded to 2 decimal places
    """
    # Aggregate accidents by region and year
    accidents_by_region_year = accidents.groupby(['region', 'year'])['accidents'].sum().reset_index()
    accidents_by_region_year.columns = ['region', 'year', 'total_accidents']

    # Merge with population data
    merged = accidents_by_region_year.merge(
        population,
        on=['region', 'year'],
        how='inner'  # Only regions with population data
    )

    # Calculate accident rate per 100k population
    merged['accident_rate'] = (merged['total_accidents'] / merged['population'] * 100000).round(2)

    # Sort by year, accident_rate (descending), and region (ascending for tiebreaker)
    merged = merged.sort_values(['year', 'accident_rate', 'region'], ascending=[True, False, True])

    # Get top 3 for each year
    result = merged.groupby('year').head(3)[['year', 'region', 'accident_rate']]

    return result.reset_index(drop=True)
