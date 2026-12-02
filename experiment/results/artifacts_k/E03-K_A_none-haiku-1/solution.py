import pandas as pd


def solve(accidents, population):
    # Фильтруем для 2023 года
    accidents_2023 = accidents[accidents['year'] == 2023]
    population_2023 = population[population['year'] == 2023]

    # Группируем ДТП по регионам и считаем всего ДТП
    accidents_by_region = accidents_2023.groupby('region')['accidents'].sum().reset_index()
    accidents_by_region.columns = ['region', 'total_accidents']

    # Мерджим с данными о населении
    merged = accidents_by_region.merge(population_2023[['region', 'population']], on='region')

    # Определяем "крупные регионы" - регионы с населением выше медианы
    median_population = merged['population'].median()
    large_regions = merged[merged['population'] >= median_population]

    # Считаем accident_rate (ДТП на 100000 человек)
    result = large_regions.copy()
    result['accident_rate'] = (result['total_accidents'] / result['population']) * 100000

    # Возвращаем результат с нужными колонками
    return result[['region', 'accident_rate']]
