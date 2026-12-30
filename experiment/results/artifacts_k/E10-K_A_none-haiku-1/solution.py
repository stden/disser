import pandas as pd


def solve(accidents, population):
    """
    Calculate accident rate for winter 2023 in large regions.

    Winter is defined as December 2022 + January-February 2023.
    Large regions are those with population above the median.
    Accident rate is per 100,000 population.
    """
    # Filter winter 2023: Dec 2022 + Jan-Feb 2023
    winter = accidents[
        ((accidents['year'] == 2022) & (accidents['month'] == 12)) |
        ((accidents['year'] == 2023) & (accidents['month'].isin([1, 2])))
    ]

    # Aggregate accidents by region
    winter_accidents = winter.groupby('region')['accidents'].sum().reset_index()
    winter_accidents.columns = ['region', 'accidents_count']

    # Get population for 2023
    pop_2023 = population[population['year'] == 2023].copy()
    pop_2023.columns = ['region', 'year', 'pop_2023']

    # Merge data
    result = winter_accidents.merge(pop_2023[['region', 'pop_2023']], on='region', how='inner')

    # Filter for large regions (above median population)
    median_pop = pop_2023['pop_2023'].median()
    result = result[result['pop_2023'] > median_pop]

    # Calculate accident rate per 100,000 population
    result['accident_rate'] = (result['accidents_count'] / result['pop_2023']) * 100000

    # Return required columns
    return result[['region', 'accident_rate']].sort_values('region').reset_index(drop=True)


if __name__ == '__main__':
    accidents = pd.read_csv('accidents.csv')
    population = pd.read_csv('population.csv')

    result = solve(accidents, population)
    print(result)
    print("\nResult shape:", result.shape)
    print("Columns:", result.columns.tolist())
