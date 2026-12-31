import pandas as pd


def solve(accidents, population):
    """
    Найти регионы в 2023 году с смертностью в ДТП на 100 тыс. населения
    выше средней по регионам (простое среднее).

    Args:
        accidents: DataFrame с колонками (region, year, month, category, severity, accidents, dead, injured)
        population: DataFrame с колонками (region, year, population)

    Returns:
        DataFrame с колонками (region, dead_per_100k), отсортированный по убыванию dead_per_100k
    """

    # Фильтруем accidents по 2023 году
    accidents_2023 = accidents[accidents['year'] == 2023].copy()

    # Если нет данных за 2023 год, возвращаем пустой DataFrame
    if accidents_2023.empty:
        return pd.DataFrame(columns=['region', 'dead_per_100k'])

    # Агрегируем смерти по регионам (заполняем NaN нулями при суммировании)
    dead_by_region = accidents_2023.groupby('region')['dead'].sum().reset_index()
    dead_by_region.columns = ['region', 'total_dead']

    # Фильтруем population по 2023 году
    population_2023 = population[population['year'] == 2023].copy()

    # Если нет данных о населении за 2023 год, возвращаем пустой DataFrame
    if population_2023.empty:
        return pd.DataFrame(columns=['region', 'dead_per_100k'])

    # Берём только нужные колонки
    population_2023 = population_2023[['region', 'population']]

    # Inner join: оставляем только регионы с данными о населении
    merged = dead_by_region.merge(population_2023, on='region', how='inner')

    # Если после join нет данных, возвращаем пустой DataFrame
    if merged.empty:
        return pd.DataFrame(columns=['region', 'dead_per_100k'])

    # Вычисляем смертность на 100 тыс. населения
    merged['dead_per_100k'] = (merged['total_dead'] / merged['population']) * 100000

    # Вычисляем среднюю смертность (простое среднеарифметическое)
    average_dead_per_100k = merged['dead_per_100k'].mean()

    # Фильтруем регионы, превышающие среднюю смертность
    result = merged[merged['dead_per_100k'] > average_dead_per_100k].copy()

    # Выбираем нужные колонки и сортируем по убыванию dead_per_100k
    result = result[['region', 'dead_per_100k']].sort_values(
        by='dead_per_100k',
        ascending=False
    ).reset_index(drop=True)

    return result
