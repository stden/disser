import pandas as pd
import numpy as np


def solve(accidents, population):
    """
    Рассчитать ДТП на 10 тыс. населения по степеням тяжести за 2023 год.

    Параметры:
    - accidents: DataFrame с колонками region, year, month, category, severity, accidents, ...
    - population: DataFrame с колонками region, year, population

    Возвращает:
    - DataFrame с колонками severity, accidents_per_10k
    """

    # 1. Фильтруем accidents по году 2023
    accidents_2023 = accidents[accidents['year'] == 2023].copy()

    # 2. Получаем регионы в population за 2023 год
    population_2023 = population[population['year'] == 2023].copy()
    regions_with_population = set(population_2023['region'].unique())

    # 3. Фильтруем accidents_2023 - оставляем только регионы, есть в population за 2023
    accidents_filtered = accidents_2023[accidents_2023['region'].isin(regions_with_population)]

    # 4. Агрегируем по severity
    severity_stats = accidents_filtered.groupby('severity')['accidents'].sum().reset_index()
    severity_stats.columns = ['severity', 'accidents_sum']

    # 5. Вычисляем суммарное население за 2023 год
    total_population = population_2023['population'].sum()

    # 6. Рассчитываем метрику
    if total_population > 0:
        severity_stats['accidents_per_10k'] = (severity_stats['accidents_sum'] / total_population) * 10000
    else:
        severity_stats['accidents_per_10k'] = np.nan

    # 7. Округляем до 3 знаков
    severity_stats['accidents_per_10k'] = np.round(severity_stats['accidents_per_10k'], 3)

    # 8. Возвращаем результат с нужными колонками
    result = severity_stats[['severity', 'accidents_per_10k']].reset_index(drop=True)

    return result
