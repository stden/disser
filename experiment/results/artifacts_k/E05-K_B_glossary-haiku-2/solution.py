import pandas as pd


def solve(accidents, population):
    """
    Calculate the change in social risk (dead per 100k population) from 2022 to 2023 by region.

    Returns DataFrame with columns: region, change_pct
    """
    # Group accidents by region and year to get total dead per year
    dead_by_region_year = accidents.groupby(['region', 'year'])['dead'].sum().reset_index()

    # Prepare population data for 2022 and 2023
    pop_2022 = population[population['year'] == 2022][['region', 'population']].copy()
    pop_2022.rename(columns={'population': 'population_2022'}, inplace=True)

    pop_2023 = population[population['year'] == 2023][['region', 'population']].copy()
    pop_2023.rename(columns={'population': 'population_2023'}, inplace=True)

    # Get dead counts for 2022 and 2023
    dead_2022 = dead_by_region_year[dead_by_region_year['year'] == 2022][['region', 'dead']].copy()
    dead_2022.rename(columns={'dead': 'dead_2022'}, inplace=True)

    dead_2023 = dead_by_region_year[dead_by_region_year['year'] == 2023][['region', 'dead']].copy()
    dead_2023.rename(columns={'dead': 'dead_2023'}, inplace=True)

    # Merge all data
    result = dead_2022.merge(dead_2023, on='region', how='inner')
    result = result.merge(pop_2022, on='region', how='inner')
    result = result.merge(pop_2023, on='region', how='inner')

    # Calculate social risk (dead per 100,000 population)
    result['social_risk_2022'] = result['dead_2022'] / result['population_2022'] * 100000
    result['social_risk_2023'] = result['dead_2023'] / result['population_2023'] * 100000

    # Calculate change in percentage
    # Formula: (2023_risk - 2022_risk) / 2022_risk * 100, rounded to 1 decimal place
    result['change_pct'] = ((result['social_risk_2023'] - result['social_risk_2022']) /
                             result['social_risk_2022'] * 100).round(1)

    # Return only required columns
    return result[['region', 'change_pct']]
