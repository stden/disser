import pandas as pd


def solve(accidents, population):
    """
    Рассчитать смертность в ДТП на 100 тыс. населения по регионам за 2023 год.

    Аргументы:
        accidents: DataFrame с колонками [region, year, month, category, severity, accidents, dead, injured]
        population: DataFrame с колонками [region, year, population]

    Возвращает:
        DataFrame с колонками [region, dead_per_100k] — топ-5 регионов по смертности
    """

    # Фильтрация по году 2023
    accidents_2023 = accidents[accidents['year'] == 2023].copy()

    # Агрегация: сумма погибших по регионам
    dead_by_region = accidents_2023.groupby('region')['dead'].sum().reset_index()
    dead_by_region.columns = ['region', 'dead']

    # Получить данные о населении за 2023
    population_2023 = population[population['year'] == 2023].copy()
    population_2023 = population_2023[['region', 'population']]

    # INNER JOIN: оставить только регионы, есть в обоих датасетах
    result = dead_by_region.merge(population_2023, on='region', how='inner')

    # Исключить регионы с нулевым или пустым населением
    result = result[(result['population'] > 0) & (result['population'].notna())]

    # Расчет смертности на 100 тыс.
    result['dead_per_100k'] = (result['dead'] / result['population'] * 100000).round(2)

    # Выбрать только нужные столбцы
    result = result[['region', 'dead_per_100k']]

    # Сортировка: по смертности (убывание), затем по названию региона (возрастание)
    result = result.sort_values(
        by=['dead_per_100k', 'region'],
        ascending=[False, True]
    )

    # Отобрать топ-5
    result = result.head(5)

    # Сбросить индекс
    result = result.reset_index(drop=True)

    return result
