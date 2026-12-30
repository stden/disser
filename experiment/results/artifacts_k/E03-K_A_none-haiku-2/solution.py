import pandas as pd


def solve(accidents, population):
    """
    Рассчитать аварийность в крупных регионах в 2023 году.

    Args:
        accidents: DataFrame с данными о ДТП
        population: DataFrame с данными о населении

    Returns:
        DataFrame с столбцами region и accident_rate
    """
    # Фильтруем ДТП на 2023 год
    accidents_2023 = accidents[accidents['year'] == 2023].copy()

    # Агрегируем ДТП по регионам в 2023 году (суммируем все ДТП)
    accidents_by_region = accidents_2023.groupby('region')['accidents'].sum().reset_index()

    # Фильтруем население на 2023 год
    population_2023 = population[population['year'] == 2023].copy()

    # Объединяем данные о ДТП и населении по регионам
    # Берём только регионы, для которых есть данные о населении (крупные регионы)
    merged = accidents_by_region.merge(population_2023, on='region', how='inner')

    # Рассчитываем коэффициент аварийности на 100000 населения
    merged['accident_rate'] = (merged['accidents'] / merged['population']) * 100000

    # Возвращаем результат с требуемыми столбцами
    result = merged[['region', 'accident_rate']].reset_index(drop=True)

    return result
