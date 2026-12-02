import pandas as pd


def solve(accidents, population):
    """
    Рассчитывает процентное изменение социального риска (ДТП на 100000 населения)
    между 2022 и 2023 годами по регионам.

    Args:
        accidents: DataFrame с колонками region, year, month, category, severity, accidents, dead, injured
        population: DataFrame с колонками region, year, population

    Returns:
        DataFrame с колонками region, change_pct
    """

    # Агрегируем ДТП по регионам и годам
    accidents_by_region_year = accidents.groupby(['region', 'year'])['accidents'].sum().reset_index()

    # Фильтруем данные для 2022 и 2023 годов
    accidents_2022 = accidents_by_region_year[accidents_by_region_year['year'] == 2022].copy()
    accidents_2023 = accidents_by_region_year[accidents_by_region_year['year'] == 2023].copy()

    # Переименовываем столбец для удобства
    accidents_2022 = accidents_2022.rename(columns={'accidents': 'accidents_2022'}).drop('year', axis=1)
    accidents_2023 = accidents_2023.rename(columns={'accidents': 'accidents_2023'}).drop('year', axis=1)

    # Фильтруем население для 2022 и 2023 годов
    population_2022 = population[population['year'] == 2022].copy()
    population_2023 = population[population['year'] == 2023].copy()

    population_2022 = population_2022.rename(columns={'population': 'population_2022'}).drop('year', axis=1)
    population_2023 = population_2023.rename(columns={'population': 'population_2023'}).drop('year', axis=1)

    # Объединяем данные
    result = accidents_2022.merge(accidents_2023, on='region', how='inner')
    result = result.merge(population_2022, on='region', how='inner')
    result = result.merge(population_2023, on='region', how='inner')

    # Рассчитываем социальный риск (ДТП на 100000 населения)
    result['risk_2022'] = (result['accidents_2022'] / result['population_2022']) * 100000
    result['risk_2023'] = (result['accidents_2023'] / result['population_2023']) * 100000

    # Рассчитываем процентное изменение
    result['change_pct'] = ((result['risk_2023'] - result['risk_2022']) / result['risk_2022']) * 100

    # Возвращаем только необходимые столбцы
    return result[['region', 'change_pct']]
