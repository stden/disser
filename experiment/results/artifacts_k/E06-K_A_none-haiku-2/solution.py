import pandas as pd


def solve(accidents, population):
    # Фильтруем данные за 2022–2023 годы
    df = accidents[(accidents['year'] >= 2022) & (accidents['year'] <= 2023)].copy()

    # Группируем по регионам и суммируем количество ДТП
    # Считаем всего ДТП по регионам
    total_accidents = df.groupby('region')['accidents'].sum()

    # Считаем ДТП со смертельным исходом по регионам
    fatal_accidents = df[df['severity'] == 'со смертельным исходом'].groupby('region')['accidents'].sum()

    # Создаём DataFrame с результатами
    result = pd.DataFrame({
        'region': total_accidents.index,
        'fatal_share': fatal_accidents / total_accidents
    }).reset_index(drop=True)

    # Заполняем NaN нулями для регионов без смертельных ДТП
    result['fatal_share'] = result['fatal_share'].fillna(0)

    return result
