import pandas as pd


def solve(accidents, population):
    """
    Calculate accident rate for winter 2023 in large regions.

    Winter 2023 is defined as December 2022 + January-February 2023.
    Large regions are defined as those with population above the median in 2023.
    Accident rate is calculated as accidents per 100,000 population.
    """

    # Filter winter 2023: December 2022 and January-February 2023
    winter_2023 = accidents[
        ((accidents['year'] == 2022) & (accidents['month'] == 12)) |
        ((accidents['year'] == 2023) & (accidents['month'].isin([1, 2])))
    ]

    # Sum accidents by region for winter 2023
    accidents_by_region = winter_2023.groupby('region')['accidents'].sum().reset_index()
    accidents_by_region.columns = ['region', 'total_accidents']

    # Get population for 2023
    population_2023 = population[population['year'] == 2023][['region', 'population']].copy()

    # Determine median population to identify large regions
    median_population = population_2023['population'].median()
    large_regions = population_2023[population_2023['population'] > median_population]['region'].tolist()

    # Merge accidents with population
    result = accidents_by_region.merge(population_2023, on='region', how='inner')

    # Filter only large regions
    result = result[result['region'].isin(large_regions)]

    # Calculate accident rate per 100,000 population
    result['accident_rate'] = (result['total_accidents'] / result['population']) * 100000

    # Return only required columns
    return result[['region', 'accident_rate']].sort_values('accident_rate', ascending=False)


if __name__ == '__main__':
    # Test on sample data
    accidents = pd.read_csv('accidents.csv')
    population = pd.read_csv('population.csv')

    result = solve(accidents, population)
    print(result)
    print("\nShape:", result.shape)
    print("Columns:", result.columns.tolist())
