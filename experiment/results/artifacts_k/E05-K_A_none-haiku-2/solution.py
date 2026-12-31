import pandas as pd


def solve(accidents, population):
    """
    Рассчитать изменение социального риска (коэффициента смертности в ДТП)
    между 2023 и 2022 годами по регионам.

    Социальный риск = число погибших на 100,000 населения.
    change_pct = ((risk_2023 - risk_2022) / risk_2022) * 100
    """

    # Сгруппировать ДТП по регион-год, суммировав число погибших
    accidents_by_region_year = (
        accidents
        .groupby(['region', 'year'])['dead']
        .sum()
        .reset_index()
    )

    # Объединить с населением
    data = accidents_by_region_year.merge(
        population,
        on=['region', 'year'],
        how='left'
    )

    # Рассчитать социальный риск (погибших на 100,000 населения)
    data['risk'] = (data['dead'] / data['population']) * 100000

    # Отфильтровать данные за 2022 и 2023 годы
    risk_2022 = data[data['year'] == 2022][['region', 'risk']].rename(columns={'risk': 'risk_2022'})
    risk_2023 = data[data['year'] == 2023][['region', 'risk']].rename(columns={'risk': 'risk_2023'})

    # Объединить данные за два года
    result = risk_2022.merge(risk_2023, on='region', how='outer')

    # Рассчитать процентное изменение
    # change_pct = ((risk_2023 - risk_2022) / risk_2022) * 100
    result['change_pct'] = ((result['risk_2023'] - result['risk_2022']) / result['risk_2022']) * 100

    # Вернуть только нужные столбцы
    return result[['region', 'change_pct']]


if __name__ == '__main__':
    # Загрузить образец данных
    accidents = pd.read_csv('accidents.csv')
    population = pd.read_csv('population.csv')

    # Выполнить расчёт
    result = solve(accidents, population)

    # Вывести результат
    print(result)
    print("\nДелись информацией:")
    print(result.to_string())
