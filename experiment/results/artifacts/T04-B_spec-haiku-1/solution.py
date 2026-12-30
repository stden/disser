import pandas as pd


def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    """
    Рассчитывает процентное изменение ДТП по регионам (2023 vs 2022).

    Args:
        accidents: DataFrame с данными о ДТП
        population: DataFrame с данными о населении (не используется)

    Returns:
        DataFrame с колонками: region, change_pct (округлено до 1 знака)
    """
    # Фильтруем данные за 2022 и 2023 годы
    df = accidents[accidents['year'].isin([2022, 2023])].copy()

    # Агрегируем по регионам и годам (суммируем все ДТП по всем месяцам, категориям и степеням тяжести)
    agg_by_year = df.groupby(['region', 'year'])['accidents'].sum().reset_index()

    # Сводная таблица: регионы как индекс, годы как столбцы
    pivot = agg_by_year.pivot(index='region', columns='year', values='accidents')

    # Оставляем только регионы с данными за оба года
    pivot = pivot.dropna(subset=[2022, 2023])

    # Проверяем, что в 2022 году число ДТП > 0 (чтобы не было деления на ноль)
    pivot = pivot[pivot[2022] > 0]

    # Рассчитываем процентное изменение
    pivot['change_pct'] = ((pivot[2023] - pivot[2022]) / pivot[2022] * 100).round(1)

    # Формируем результат
    result = pivot[['change_pct']].reset_index()
    result = result[['region', 'change_pct']].sort_values('region').reset_index(drop=True)

    return result


if __name__ == '__main__':
    # Тест на образце данных
    accidents = pd.read_csv('accidents.csv')
    population = pd.read_csv('population.csv')

    result = solve(accidents, population)
    print(result)
    print("\nТип change_pct:", result['change_pct'].dtype)
    print("Количество регионов в результате:", len(result))
