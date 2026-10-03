import pandas as pd


def solve(accidents, population):
    """
    Calculate the severity of accident consequences by region for 2023.
    Severity is measured as deaths per 100,000 population.

    Args:
        accidents: DataFrame with columns: region, year, month, category, severity, accidents, dead, injured
        population: DataFrame with columns: region, year, population

    Returns:
        DataFrame with columns: region, severity
    """
    # Filter accidents for 2023 only
    accidents_2023 = accidents[accidents['year'] == 2023].copy()

    # Group by region and sum dead/injured
    regional_stats = accidents_2023.groupby('region').agg({
        'dead': 'sum',
        'injured': 'sum',
        'accidents': 'sum'
    }).reset_index()

    # Get population for 2023
    population_2023 = population[population['year'] == 2023].copy()

    # Merge population with regional statistics
    result = regional_stats.merge(population_2023[['region', 'population']], on='region', how='left')

    # Calculate severity: deaths per 100,000 population
    # For regions without population data, severity is set to 0 or NaN (we'll handle this)
    result['severity'] = result.apply(
        lambda row: (row['dead'] / row['population'] * 100000) if pd.notna(row['population']) and row['population'] > 0 else 0,
        axis=1
    )

    # Return only region and severity columns, sorted by region
    result = result[['region', 'severity']].sort_values('region').reset_index(drop=True)

    return result
