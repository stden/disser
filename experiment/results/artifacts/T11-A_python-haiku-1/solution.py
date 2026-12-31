import pandas as pd


def solve(accidents, population):
    """
    Calculate accidents per 10k population by severity for 2023.

    Args:
        accidents: DataFrame with columns [region, year, month, category, severity, accidents, dead, injured]
        population: DataFrame with columns [region, year, population]

    Returns:
        DataFrame with columns [severity, accidents_per_10k]
    """
    # Filter accidents for 2023
    accidents_2023 = accidents[accidents['year'] == 2023].copy()

    # Filter population for 2023
    population_2023 = population[population['year'] == 2023].copy()

    # Get regions that have both accidents and population data for 2023
    regions_with_population = set(population_2023['region'].unique())
    accidents_2023 = accidents_2023[accidents_2023['region'].isin(regions_with_population)]

    # Group accidents by severity and sum
    accidents_by_severity = accidents_2023.groupby('severity')['accidents'].sum().reset_index()

    # Calculate total population for regions with 2023 data
    total_population = population_2023['population'].sum()

    # Calculate accidents per 10k population
    accidents_by_severity['accidents_per_10k'] = (
        (accidents_by_severity['accidents'] / total_population) * 10000
    ).round(3)

    # Return only required columns
    result = accidents_by_severity[['severity', 'accidents_per_10k']].copy()

    return result
