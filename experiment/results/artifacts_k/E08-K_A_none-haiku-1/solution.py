import pandas as pd


def solve(accidents, population):
    # Агрегировать количество ДТП по регионам и годам
    accidents_by_region_year = accidents.groupby(['region', 'year'])['accidents'].sum().reset_index()

    # Присоединить данные о населении
    merged = accidents_by_region_year.merge(population, on=['region', 'year'], how='left')

    # Рассчитать аварийность на 100,000 человек населения
    merged['accident_rate'] = (merged['accidents'] / merged['population']) * 100000

    # Найти топ-3 региона по аварийности в каждом году
    top_3 = merged.sort_values(['year', 'accident_rate'], ascending=[True, False]).groupby('year').head(3)

    # Вернуть результат с требуемыми колонками
    result = top_3[['year', 'region', 'accident_rate']].reset_index(drop=True)

    return result
