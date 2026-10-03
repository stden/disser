import pandas as pd


def solve(accidents, population):
    """
    Рассчитывает число ДТП на 10 тыс. населения по степени тяжести за 2023 год.

    Учитываются только ДТП в регионах, по которым есть данные о населении за 2023 год.

    Args:
        accidents: pandas.DataFrame с данными о ДТП
        population: pandas.DataFrame с данными о населении

    Returns:
        pandas.DataFrame с колонками: severity, accidents_per_10k
    """
    # Фильтруем данные за 2023 год
    accidents_2023 = accidents[accidents['year'] == 2023].copy()
    population_2023 = population[population['year'] == 2023].copy()

    # Получаем список регионов, по которым есть данные о населении за 2023 год
    regions_with_population = set(population_2023['region'].unique())

    # Оставляем только ДТП в регионах с данными о населении
    accidents_filtered = accidents_2023[
        accidents_2023['region'].isin(regions_with_population)
    ].copy()

    # Суммируем ДТП по степени тяжести
    accidents_by_severity = accidents_filtered.groupby('severity')['accidents'].sum()

    # Суммируем население всех регионов
    total_population = population_2023['population'].sum()

    # Рассчитываем число ДТП на 10 тыс. населения
    accidents_per_10k = (accidents_by_severity / total_population * 10000).round(3)

    # Создаём результирующий DataFrame
    result = pd.DataFrame({
        'severity': accidents_per_10k.index,
        'accidents_per_10k': accidents_per_10k.values
    })

    # Сортируем по severity для консистентности
    result = result.sort_values('severity').reset_index(drop=True)

    return result
