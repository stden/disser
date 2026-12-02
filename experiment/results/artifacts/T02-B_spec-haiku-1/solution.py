import pandas as pd


def solve(accidents, population):
    """
    Рассчитать смертность в ДТП на 100 тыс. населения по регионам за 2023 год.

    Args:
        accidents: pandas.DataFrame с колонками region, year, ..., dead, ...
        population: pandas.DataFrame с колонками region, year, population

    Returns:
        pandas.DataFrame с колонками [region, dead_per_100k],
        отсортированный по убыванию dead_per_100k, затем по названию региона,
        максимум 5 строк
    """
    # Фильтруем данные за 2023 год
    accidents_2023 = accidents[accidents['year'] == 2023].copy()
    population_2023 = population[population['year'] == 2023].copy()

    # Группируем ДТП по регионам и суммируем число погибших
    dead_by_region = accidents_2023.groupby('region')['dead'].sum().reset_index()
    dead_by_region.columns = ['region', 'dead_total']

    # Выбираем только необходимые колонки из population
    population_2023 = population_2023[['region', 'population']].copy()

    # Объединяем данные о погибших и населении
    merged = dead_by_region.merge(population_2023, on='region', how='inner')

    # Рассчитываем смертность на 100 тыс. населения
    merged['dead_per_100k'] = (merged['dead_total'] / merged['population']) * 100000

    # Округляем до 2 знаков после запятой
    merged['dead_per_100k'] = merged['dead_per_100k'].round(2)

    # Выбираем нужные колонки
    result = merged[['region', 'dead_per_100k']].copy()

    # Сортируем: по убыванию dead_per_100k, затем по названию региона (возрастание)
    result = result.sort_values(
        by=['dead_per_100k', 'region'],
        ascending=[False, True]
    )

    # Берем первые 5 строк
    result = result.head(5)

    # Сбрасываем индекс
    result = result.reset_index(drop=True)

    return result
