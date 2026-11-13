import pandas as pd


def solve(accidents, population):
    # Filter data for year 2023
    accidents_2023 = accidents[accidents['year'] == 2023]
    population_2023 = population[population['year'] == 2023]

    # Group by region and sum dead and injured
    risk_data = accidents_2023.groupby('region')[['dead', 'injured']].sum().reset_index()
    risk_data['total_victims'] = risk_data['dead'] + risk_data['injured']

    # Merge with population data
    result = risk_data.merge(population_2023[['region', 'population']], on='region', how='left')

    # Calculate social risk (victims per capita, scaled by 100,000)
    result['social_risk'] = (result['total_victims'] / result['population']) * 100000

    # Sort by social_risk in descending order and take top 5
    result = result.sort_values('social_risk', ascending=False).head(5)

    # Select only required columns
    result = result[['region', 'social_risk']].reset_index(drop=True)

    return result
