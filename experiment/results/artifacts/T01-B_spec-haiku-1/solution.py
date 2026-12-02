import pandas as pd


def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    """
    Вычисляет количество ДТП и погибших по регионам в 2023 году.

    Args:
        accidents: DataFrame с колонками region, year, month, category, severity, accidents, dead, injured
        population: DataFrame с колонками region, year, population (не используется)

    Returns:
        DataFrame с колонками [region, accidents, dead], отсортированный по accidents (убыв.),
        затем по region (возрастание). Типы: region=object, accidents=int64, dead=int64
    """
    # Фильтруем данные за 2023 год
    df_2023 = accidents[accidents['year'] == 2023].copy()

    # Обработка пропусков: заменяем NaN на 0
    df_2023['accidents'] = df_2023['accidents'].fillna(0)
    df_2023['dead'] = df_2023['dead'].fillna(0)

    # Агрегируем по регионам: сумма ДТП и погибших
    result = df_2023.groupby('region', as_index=False).agg({
        'accidents': 'sum',
        'dead': 'sum'
    })

    # Сортируем: по ДТП убывающие, потом по названию региона возрастающие
    result = result.sort_values(['accidents', 'region'], ascending=[False, True])

    # Убеждаемся в правильных типах данных
    result['accidents'] = result['accidents'].astype('int64')
    result['dead'] = result['dead'].astype('int64')

    # Сбрасываем индекс для чистоты результата
    result = result.reset_index(drop=True)

    return result
