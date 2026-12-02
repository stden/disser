import pandas as pd


def solve(accidents, population):
    """
    Find regions where social risk in 2023 was higher than the national average.
    Social risk = (dead + injured) / population
    """
    # Filter for 2023 data
    accidents_2023 = accidents[accidents['year'] == 2023]
    population_2023 = population[population['year'] == 2023]

    # Aggregate accidents by region: sum all dead and injured
    accidents_by_region = accidents_2023.groupby('region')[['dead', 'injured']].sum().reset_index()
    accidents_by_region['total_losses'] = accidents_by_region['dead'] + accidents_by_region['injured']

    # Merge with population data
    merged = accidents_by_region.merge(population_2023[['region', 'population']], on='region')

    # Calculate social risk per capita
    merged['social_risk'] = merged['total_losses'] / merged['population']

    # Calculate national average social risk
    national_avg_risk = merged['social_risk'].mean()

    # Filter regions with higher than average risk
    result = merged[merged['social_risk'] > national_avg_risk][['region', 'social_risk']].copy()

    # Sort by social_risk descending for better readability
    result = result.sort_values('social_risk', ascending=False).reset_index(drop=True)

    return result
