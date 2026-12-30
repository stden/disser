import pandas as pd


def solve(accidents, population):
    """
    Calculate severity of consequences of traffic accidents by regions for 2023.

    Severity is calculated as: (total_dead * 10 + total_injured) / population
    This gives a weighted metric normalized by region population.
    """
    # Filter for 2023 data
    accidents_2023 = accidents[accidents['year'] == 2023]

    # Group by region and sum deaths and injuries
    severity_data = accidents_2023.groupby('region').agg({
        'dead': 'sum',
        'injured': 'sum'
    }).reset_index()

    # Merge with population data for 2023
    population_2023 = population[population['year'] == 2023][['region', 'population']]
    severity_data = severity_data.merge(population_2023, on='region', how='left')

    # Calculate severity as (deaths * 10 + injuries) per 100,000 population
    # If population is missing, use raw metric
    severity_data['severity'] = severity_data.apply(
        lambda row: (row['dead'] * 10 + row['injured']) / (row['population'] / 100000)
        if pd.notna(row['population']) and row['population'] > 0
        else (row['dead'] * 10 + row['injured']),
        axis=1
    )

    # Return only region and severity columns
    return severity_data[['region', 'severity']].sort_values('region').reset_index(drop=True)
