import pandas as pd


def solve(accidents, population):
    # Фильтруем ДТП за 2023 год и суммируем погибших по регионам
    accidents_2023 = accidents[accidents['year'] == 2023].copy()
    dead_by_region = accidents_2023.groupby('region')['dead'].sum().reset_index()
    dead_by_region.columns = ['region', 'dead']

    # Фильтруем население за 2023 год
    population_2023 = population[population['year'] == 2023].copy()
    population_2023 = population_2023[['region', 'population']]

    # Объединяем данные по регионам
    result = dead_by_region.merge(population_2023, on='region', how='inner')

    # Вычисляем смертность на 100 тыс. населения
    result['dead_per_100k'] = (result['dead'] / result['population'] * 100000).round(2)

    # Выбираем нужные столбцы
    result = result[['region', 'dead_per_100k']]

    # Сортируем по dead_per_100k (убывание), затем по region (возрастание)
    result = result.sort_values(['dead_per_100k', 'region'], ascending=[False, True])

    # Берем топ 5
    result = result.head(5)

    return result.reset_index(drop=True)
