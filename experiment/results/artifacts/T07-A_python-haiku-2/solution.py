import pandas as pd


def solve(accidents, population):
    """
    Найти регионы в 2023 году со смертностью в ДТП выше средней.

    Параметры:
    - accidents: DataFrame с данными о ДТП
    - population: DataFrame с данными о населении

    Возвращает:
    - DataFrame с регионами и смертностью на 100k населения, отсортированный по убыванию
    """
    # Фильтруем ДТП за 2023 год
    accidents_2023 = accidents[accidents['year'] == 2023]

    # Суммируем погибших по регионам в 2023 году
    dead_by_region = accidents_2023.groupby('region')['dead'].sum().reset_index()
    dead_by_region.columns = ['region', 'total_dead']

    # Фильтруем население за 2023 год
    population_2023 = population[population['year'] == 2023].copy()
    population_2023.columns = ['region', 'year', 'population']

    # Объединяем данные о погибших и населении
    merged = dead_by_region.merge(population_2023[['region', 'population']], on='region', how='inner')

    # Вычисляем смертность на 100k населения
    merged['dead_per_100k'] = (merged['total_dead'] * 100000) / merged['population']

    # Вычисляем среднюю смертность по всем регионам
    average_mortality = merged['dead_per_100k'].mean()

    # Отфильтровываем регионы со смертностью выше средней
    result = merged[merged['dead_per_100k'] > average_mortality].copy()

    # Отсортировываем по убыванию смертности
    result = result.sort_values('dead_per_100k', ascending=False)

    # Выбираем только требуемые колонки
    result = result[['region', 'dead_per_100k']]

    # Сбрасываем индекс
    result = result.reset_index(drop=True)

    return result
