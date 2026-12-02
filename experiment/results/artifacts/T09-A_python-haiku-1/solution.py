import pandas as pd


def solve(accidents, population):
    # Сгруппировать по году и региону, суммировать число ДТП
    accidents_by_year_region = (
        accidents.groupby(['year', 'region'])['accidents']
        .sum()
        .reset_index()
    )

    # Ранжировать регионы в каждом году
    # По убыванию числа ДТП, при равенстве - по возрастанию региона (алфавиту)
    accidents_by_year_region = accidents_by_year_region.sort_values(
        by=['year', 'accidents', 'region'],
        ascending=[True, False, True]
    )

    # Добавить ранг для каждого года
    accidents_by_year_region['rank'] = (
        accidents_by_year_region.groupby('year')
        .cumcount() + 1
    )

    # Оставить только топ 3 (ранги 1, 2, 3)
    result = accidents_by_year_region[accidents_by_year_region['rank'] <= 3]

    # Выбрать только требуемые столбцы и отсортировать
    result = result[['year', 'region', 'rank']].sort_values(
        by=['year', 'rank']
    )

    return result.reset_index(drop=True)
