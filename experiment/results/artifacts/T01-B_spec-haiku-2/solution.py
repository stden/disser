import pandas as pd


def solve(accidents, population):
    """
    Анализ ДТП по регионам на 2023 год.

    Args:
        accidents (pd.DataFrame): таблица ДТП
        population (pd.DataFrame): таблица населения (не используется)

    Returns:
        pd.DataFrame: результат с колонками region, accidents, dead
    """
    # Фильтруем данные за 2023 год
    accidents_2023 = accidents[accidents['year'] == 2023].copy()

    # Если нет данных за 2023, возвращаем пустой DataFrame с правильной схемой
    if accidents_2023.empty:
        return pd.DataFrame(columns=['region', 'accidents', 'dead']).astype({
            'region': 'object',
            'accidents': 'int64',
            'dead': 'int64'
        })

    # Заменяем NaN на 0 в колонках accidents и dead
    accidents_2023['accidents'] = accidents_2023['accidents'].fillna(0).astype('int64')
    accidents_2023['dead'] = accidents_2023['dead'].fillna(0).astype('int64')

    # Группируем по region и суммируем accidents и dead
    result = accidents_2023.groupby('region', as_index=False).agg({
        'accidents': 'sum',
        'dead': 'sum'
    })

    # Исключаем строки, где оба значения 0
    result = result[(result['accidents'] > 0) | (result['dead'] > 0)]

    # Сортируем: по accidents убывающе, потом по region возрастающе (алфавитно)
    result = result.sort_values(
        by=['accidents', 'region'],
        ascending=[False, True]
    )

    # Сбрасываем индекс
    result = result.reset_index(drop=True)

    # Убеждаемся в правильных типах данных
    result['accidents'] = result['accidents'].astype('int64')
    result['dead'] = result['dead'].astype('int64')
    result['region'] = result['region'].astype('object')

    return result
