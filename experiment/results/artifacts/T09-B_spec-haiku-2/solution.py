import pandas as pd


def solve(accidents, population):
    """
    Ранжирует регионы по общему числу ДТП внутри каждого года.

    Параметры:
    -----------
    accidents : pandas.DataFrame
        Таблица с полями: region, year, month, category, severity, accidents, dead, injured
    population : pandas.DataFrame
        Таблица с полями: region, year, population (не используется)

    Возвращает:
    -----------
    pandas.DataFrame
        Таблица с колонками: year, region, rank
        Отсортирована по году и рангу
    """

    if accidents.empty:
        return pd.DataFrame(columns=['year', 'region', 'rank']).astype({
            'year': 'int64',
            'region': 'str',
            'rank': 'int64'
        })

    # Обработка пропусков в столбце accidents
    accidents = accidents.copy()
    accidents['accidents'] = accidents['accidents'].fillna(0)

    # Агрегируем количество ДТП по (year, region)
    agg_by_year_region = (
        accidents.groupby(['year', 'region'])['accidents']
        .sum()
        .reset_index()
        .rename(columns={'accidents': 'total_accidents'})
    )

    # Ранжируем регионы внутри каждого года
    # Сортируем по убыванию total_accidents, потом по возрастанию region (для тай-брейка)
    # и присваиваем ранг с методом 'first' (при равенстве ранга берет первый)
    agg_by_year_region = agg_by_year_region.sort_values(
        by=['year', 'total_accidents', 'region'],
        ascending=[True, False, True]
    )

    agg_by_year_region['rank'] = agg_by_year_region.groupby('year').cumcount() + 1

    # Фильтруем только топ-3 (ранг <= 3)
    result = agg_by_year_region[agg_by_year_region['rank'] <= 3].copy()

    # Выбираем нужные колонки и сортируем по году и рангу
    result = result[['year', 'region', 'rank']].sort_values(
        by=['year', 'rank'],
        ascending=[True, True]
    ).reset_index(drop=True)

    # Приводим типы данных
    result['year'] = result['year'].astype('int64')
    result['region'] = result['region'].astype('str')
    result['rank'] = result['rank'].astype('int64')

    return result
