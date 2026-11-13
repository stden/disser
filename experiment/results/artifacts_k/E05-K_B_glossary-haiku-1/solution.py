import pandas as pd

def solve(accidents, population):
    """
    Calculate the change in social risk from 2022 to 2023 by region.

    Social risk = number of deaths per 100,000 population
    Change = ((risk_2023 - risk_2022) / risk_2022) * 100
    """

    # Sum deaths by region and year
    deaths_by_year = accidents.groupby(['region', 'year'])['dead'].sum().reset_index()

    # Prepare data for 2022 and 2023
    deaths_2022 = deaths_by_year[deaths_by_year['year'] == 2022][['region', 'dead']].rename(columns={'dead': 'dead_2022'})
    deaths_2023 = deaths_by_year[deaths_by_year['year'] == 2023][['region', 'dead']].rename(columns={'dead': 'dead_2023'})

    pop_2022 = population[population['year'] == 2022][['region', 'population']].rename(columns={'population': 'pop_2022'})
    pop_2023 = population[population['year'] == 2023][['region', 'population']].rename(columns={'population': 'pop_2023'})

    # Merge all data
    merged = deaths_2022.merge(deaths_2023, on='region', how='inner')
    merged = merged.merge(pop_2022, on='region', how='inner')
    merged = merged.merge(pop_2023, on='region', how='inner')

    # Calculate social risk (deaths per 100,000 population)
    merged['social_risk_2022'] = (merged['dead_2022'] / merged['pop_2022']) * 100000
    merged['social_risk_2023'] = (merged['dead_2023'] / merged['pop_2023']) * 100000

    # Calculate percentage change
    # change_pct = ((risk_2023 - risk_2022) / risk_2022) * 100
    merged['change_pct'] = ((merged['social_risk_2023'] - merged['social_risk_2022']) / merged['social_risk_2022']) * 100

    # Round to 1 decimal place as per expert definition
    merged['change_pct'] = merged['change_pct'].round(1)

    # Return only required columns
    result = merged[['region', 'change_pct']].copy()

    return result
