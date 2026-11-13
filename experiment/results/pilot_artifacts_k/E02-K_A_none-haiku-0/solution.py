import pandas as pd


def solve(accidents, population):
    """
    Рассчитать тяжесть последствий ДТП по регионам за 2023 год.

    Тяжесть вычисляется как коэффициент смертности:
    число погибших на одно ДТП.
    """
    # Фильтруем данные по 2023 году
    acc_2023 = accidents[accidents['year'] == 2023].copy()

    # Группируем по регион, суммируем ДТП и погибших
    grouped = acc_2023.groupby('region').agg({
        'accidents': 'sum',
        'dead': 'sum'
    }).reset_index()

    # Вычисляем индекс тяжести как коэффициент смертности
    grouped['severity'] = grouped['dead'] / grouped['accidents']

    # Возвращаем результат с требуемыми колонками
    result = grouped[['region', 'severity']].copy()

    return result.sort_values('region').reset_index(drop=True)


if __name__ == '__main__':
    # Тест на образце данных
    accidents = pd.read_csv('accidents.csv')
    population = pd.read_csv('population.csv')

    result = solve(accidents, population)
    print(result)
    print(f"\nShape: {result.shape}")
    print(f"Columns: {result.columns.tolist()}")
