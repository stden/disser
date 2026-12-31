import pandas as pd


def solve(accidents, population):
    """
    Вычислить среднее число раненых на одно ДТП по категориям за 2022-2023 годы.
    Показать только категории с ≥100 ДТП, отсортировать по убыванию показателя,
    затем по названию категории.

    Args:
        accidents: DataFrame с данными о ДТП
        population: DataFrame с данными о населении (не требуется для этого расчёта)

    Returns:
        DataFrame с столбцами: category, injured_per_accident
    """
    # Фильтруем данные за 2022-2023 годы
    data_2022_2023 = accidents[accidents['year'].isin([2022, 2023])]

    # Группируем по категориям и вычисляем сумму ДТП и раненых
    grouped = data_2022_2023.groupby('category').agg({
        'accidents': 'sum',
        'injured': 'sum'
    }).reset_index()

    # Вычисляем среднее число раненых на одно ДТП
    grouped['injured_per_accident'] = (grouped['injured'] / grouped['accidents']).round(2)

    # Фильтруем только категории с ≥100 ДТП
    result = grouped[grouped['accidents'] >= 100]

    # Отсортировываем по убыванию injured_per_accident, затем по названию категории
    result = result.sort_values(
        by=['injured_per_accident', 'category'],
        ascending=[False, True]
    )

    # Оставляем только требуемые столбцы
    result = result[['category', 'injured_per_accident']]

    # Сбрасываем индекс для чистого вывода
    result = result.reset_index(drop=True)

    return result


if __name__ == '__main__':
    accidents = pd.read_csv('accidents.csv')
    population = pd.read_csv('population.csv')

    result = solve(accidents, population)
    print(result)
    print("\n" + "="*60)
    print("Результат сохранён в таблице выше")
