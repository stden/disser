import pandas as pd


def solve(accidents, population):
    """
    Ранжирует регионы по общему числу ДТП в каждом году.
    Возвращает только тройку лидеров (ранги 1-3) каждого года.

    Args:
        accidents: DataFrame с колонками region, year, accidents (и другие)
        population: DataFrame (не используется)

    Returns:
        DataFrame с колонками year, region, rank, отсортированный по году и рангу
    """
    # Обработка пустого входа
    if accidents.empty:
        return pd.DataFrame(columns=['year', 'region', 'rank']).astype({
            'year': 'int64',
            'region': 'object',
            'rank': 'int64'
        })

    # Агрегировать общее число ДТП по (регион, год)
    agg = accidents.groupby(['region', 'year'])['accidents'].sum().reset_index()
    agg.columns = ['region', 'year', 'total_accidents']

    # Ранжировать регионы в каждом году:
    # сортируем по убыванию accidents, затем по возрастанию region (для тай-брейка)
    def rank_regions(year_val, group):
        group = group.sort_values(['total_accidents', 'region'], ascending=[False, True]).copy()
        group['rank'] = range(1, len(group) + 1)
        group['year'] = year_val
        return group

    ranked_list = []
    for year_val, group in agg.groupby('year'):
        ranked_list.append(rank_regions(year_val, group))

    ranked = pd.concat(ranked_list, ignore_index=True)

    # Оставить только ранги 1, 2, 3
    top3 = ranked[ranked['rank'] <= 3].copy()

    # Выбрать нужные колонки и типы данных
    result = top3[['year', 'region', 'rank']].astype({
        'year': 'int64',
        'region': 'object',
        'rank': 'int64'
    })

    # Отсортировать по году, затем по рангу
    result = result.sort_values(['year', 'rank']).reset_index(drop=True)

    return result
