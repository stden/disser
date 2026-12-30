import pandas as pd


def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    """
    Вычисляет средний показатель раненых на одно ДТП по категориям за 2022-2023 годы.

    Args:
        accidents: DataFrame с данными ДТП
        population: DataFrame с данными о населении (не используется)

    Returns:
        DataFrame с колонками [category, injured_per_accident]
    """
    # R1: Фильтрация по периоду 2022-2023
    df = accidents[accidents['year'].isin([2022, 2023])].copy()

    # Проверка на пустоту после фильтрации
    if df.empty:
        return pd.DataFrame(columns=['category', 'injured_per_accident'])

    # R2: Агрегация по категориям
    # Сумма ДТП и раненых по каждой категории
    agg_data = df.groupby('category', as_index=False).agg({
        'accidents': 'sum',
        'injured': 'sum'
    })

    # R3: Фильтрация по минимальному числу ДТП (≥ 100)
    agg_data = agg_data[agg_data['accidents'] >= 100]

    # Проверка на пустоту после фильтрации
    if agg_data.empty:
        return pd.DataFrame(columns=['category', 'injured_per_accident'])

    # R4: Расчет среднего показателя
    agg_data['injured_per_accident'] = agg_data['injured'] / agg_data['accidents']

    # R5: Округление до 2 знаков
    agg_data['injured_per_accident'] = agg_data['injured_per_accident'].round(2)

    # R6: Сортировка: по убыванию injured_per_accident, затем по названию category
    result = agg_data.sort_values(
        by=['injured_per_accident', 'category'],
        ascending=[False, True]
    )

    # Выбор требуемых колонок
    result = result[['category', 'injured_per_accident']].reset_index(drop=True)

    return result


if __name__ == '__main__':
    # Загрузка образца данных
    accidents = pd.read_csv('/tmp/adsl-exp-uzt39mxl/accidents.csv')
    population = pd.read_csv('/tmp/adsl-exp-uzt39mxl/population.csv')

    # Вызов функции решения
    result = solve(accidents, population)

    # Вывод результата
    print("Результат:")
    print(result)
    print("\nИнформация:")
    print(f"Количество строк: {len(result)}")
    if len(result) > 0:
        print(f"Диапазон injured_per_accident: {result['injured_per_accident'].min():.2f} - {result['injured_per_accident'].max():.2f}")
