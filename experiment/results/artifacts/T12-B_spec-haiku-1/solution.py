import pandas as pd


def solve(accidents, population):
    """
    Вычисляет среднее число раненых на одно ДТП по категориям за 2022–2023 годы.

    Args:
        accidents: DataFrame с данными по ДТП
        population: DataFrame с данными по населению (не используется)

    Returns:
        DataFrame с колонками: category, injured_per_accident
    """
    # Фильтруем данные за 2022–2023 годы
    df = accidents[(accidents['year'] == 2022) | (accidents['year'] == 2023)].copy()

    # Если нет данных за эти годы, возвращаем пустой DataFrame с правильной структурой
    if df.empty:
        return pd.DataFrame(columns=['category', 'injured_per_accident'])

    # Удаляем строки с пропусками в полях accidents или injured
    df = df.dropna(subset=['accidents', 'injured'])

    # Группируем по категории и суммируем accidents и injured
    grouped = df.groupby('category').agg({
        'accidents': 'sum',
        'injured': 'sum'
    }).reset_index()

    # Исключаем категории с нулевым количеством ДТП
    grouped = grouped[grouped['accidents'] > 0]

    # Фильтруем только категории с не менее чем 100 ДТП
    grouped = grouped[grouped['accidents'] >= 100]

    # Вычисляем среднее число раненых на одно ДТП и округляем до 2 знаков
    grouped['injured_per_accident'] = (grouped['injured'] / grouped['accidents']).round(2)

    # Оставляем только нужные колонки
    result = grouped[['category', 'injured_per_accident']]

    # Сортируем по убыванию injured_per_accident, при равенстве по названию category
    result = result.sort_values(
        by=['injured_per_accident', 'category'],
        ascending=[False, True]
    ).reset_index(drop=True)

    return result
