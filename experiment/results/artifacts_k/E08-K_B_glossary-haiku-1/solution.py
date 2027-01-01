import pandas as pd


def solve(accidents, population):
    # Aggregate accidents by year and region (sum all accidents for each region-year)
    accidents_by_region_year = (
        accidents.groupby(['year', 'region'])['accidents']
        .sum()
        .reset_index()
    )

    # Merge with population data
    result = accidents_by_region_year.merge(
        population,
        on=['year', 'region'],
        how='inner'
    )

    # Calculate accident rate: (accidents / population) * 100000
    result['accident_rate'] = (result['accidents'] / result['population'] * 100000).round(2)

    # For each year, get top 3 regions by accident_rate
    # Sort by year, then by accident_rate descending, then by region name ascending (for ties)
    result_sorted = result.sort_values(
        by=['year', 'accident_rate', 'region'],
        ascending=[True, False, True]
    )

    # Keep only top 3 per year
    top3_per_year = result_sorted.groupby('year').head(3)

    # Return only required columns
    return top3_per_year[['year', 'region', 'accident_rate']].reset_index(drop=True)
