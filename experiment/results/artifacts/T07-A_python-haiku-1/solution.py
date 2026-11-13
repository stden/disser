import pandas as pd


def solve(accidents, population):
    # Фильтруем данные по 2023 году
    accidents_2023 = accidents[accidents['year'] == 2023]
    population_2023 = population[population['year'] == 2023]

    # Агрегируем количество смертей по регионам в 2023 году
    dead_by_region = accidents_2023.groupby('region')['dead'].sum().reset_index()
    dead_by_region.columns = ['region', 'dead']

    # Присоединяем данные о населении
    merged = dead_by_region.merge(
        population_2023[['region', 'population']],
        on='region',
        how='inner'  # Берём только регионы с данными о населении
    )

    # Рассчитываем смертность на 100 тыс. населения
    merged['dead_per_100k'] = (merged['dead'] / merged['population']) * 100000

    # Вычисляем среднюю смертность (простое среднее, без взвешивания)
    mean_mortality = merged['dead_per_100k'].mean()

    # Фильтруем регионы с смертностью выше средней
    result = merged[merged['dead_per_100k'] > mean_mortality]

    # Отсортировываем по убыванию смертности
    result = result.sort_values('dead_per_100k', ascending=False)

    # Выбираем требуемые столбцы
    result = result[['region', 'dead_per_100k']]

    # Сбрасываем индекс
    result = result.reset_index(drop=True)

    return result
