import pandas as pd


def solve(accidents, population):
    """
    Рассчитать тяжесть последствий ДТП по регионам за 2023 год.

    Тяжесть последствий = число погибших на 100 пострадавших
    = (погибшие / (погибшие + раненые)) × 100
    Если пострадавших нет, показатель = 0
    Округление до 1 знака.
    """
    # Фильтруем данные за 2023 год
    df_2023 = accidents[accidents['year'] == 2023].copy()

    # Группируем по регионам и суммируем мертвых и раненых
    grouped = df_2023.groupby('region').agg({
        'dead': 'sum',
        'injured': 'sum'
    }).reset_index()

    # Рассчитываем тяжесть последствий
    grouped['total_casualties'] = grouped['dead'] + grouped['injured']
    grouped['severity'] = grouped.apply(
        lambda row: (row['dead'] / row['total_casualties'] * 100)
                    if row['total_casualties'] > 0 else 0,
        axis=1
    )

    # Округляем до 1 знака
    grouped['severity'] = grouped['severity'].round(1)

    # Возвращаем результат с требуемыми столбцами
    result = grouped[['region', 'severity']].copy()

    return result
