import pandas as pd


def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    """
    Расчет смертности в ДТП на 100 тыс. населения выше средней по регионам за 2023 год.

    Требования:
    - Обработать только 2023 год
    - Исключить регионы без данных о населении за 2023
    - Вернуть регионы со смертностью выше простого среднего (без взвешивания)
    - Отсортировать по убыванию смертности
    """

    # 1. Фильтруем ДТП по 2023 году
    accidents_2023 = accidents[accidents['year'] == 2023].copy()

    # Если нет данных за 2023, возвращаем пустой DataFrame
    if accidents_2023.empty:
        return pd.DataFrame(columns=['region', 'dead_per_100k'])

    # 2. Агрегируем погибших по регионам за 2023 год
    dead_by_region = accidents_2023.groupby('region')['dead'].sum().reset_index()
    dead_by_region.columns = ['region', 'dead']

    # 3. Получаем данные о населении за 2023 год
    population_2023 = population[population['year'] == 2023].copy()

    # Если нет данных о населении за 2023, возвращаем пустой DataFrame
    if population_2023.empty:
        return pd.DataFrame(columns=['region', 'dead_per_100k'])

    # 4. Объединяем погибших и население по регионам
    # Используем inner join, чтобы исключить регионы без данных о населении
    merged = dead_by_region.merge(
        population_2023[['region', 'population']],
        on='region',
        how='inner'
    )

    # Если после объединения нет данных, возвращаем пустой DataFrame
    if merged.empty:
        return pd.DataFrame(columns=['region', 'dead_per_100k'])

    # 5. Исключаем регионы с нулевым или NULL населением
    merged = merged[(merged['population'].notna()) & (merged['population'] > 0)].copy()

    if merged.empty:
        return pd.DataFrame(columns=['region', 'dead_per_100k'])

    # 6. Рассчитываем смертность на 100k населения
    merged['dead_per_100k'] = (merged['dead'] / merged['population']) * 100000

    # 7. Рассчитываем среднюю смертность (простое среднее по всем регионам)
    avg_mortality = merged['dead_per_100k'].mean()

    # 8. Фильтруем регионы со смертностью выше среднего
    result = merged[merged['dead_per_100k'] > avg_mortality].copy()

    if result.empty:
        return pd.DataFrame(columns=['region', 'dead_per_100k'])

    # 9. Сортируем по убыванию смертности
    result = result.sort_values('dead_per_100k', ascending=False)

    # 10. Возвращаем только необходимые колонки
    return result[['region', 'dead_per_100k']].reset_index(drop=True)
