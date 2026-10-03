import pandas as pd


def solve(accidents, population):
    """
    Рассчитать аварийность в крупных регионах в 2023 году.

    Параметры:
    - accidents: DataFrame с ДТП (columns: region, year, month, category, severity, accidents, dead, injured)
    - population: DataFrame с населением (columns: region, year, population)

    Возвращает:
    - DataFrame с столбцами: region, accident_rate
    """

    # Фильтруем данные за 2023 год
    accidents_2023 = accidents[accidents['year'] == 2023]
    population_2023 = population[population['year'] == 2023]

    # Суммируем ДТП по регионам за 2023 год
    accidents_by_region = accidents_2023.groupby('region')['accidents'].sum().reset_index()
    accidents_by_region.columns = ['region', 'total_accidents']

    # Объединяем с данными о населении (внутреннее соединение)
    result = pd.merge(accidents_by_region, population_2023, on='region', how='inner')

    # Оставляем только крупные регионы (население >= 1 млн)
    result = result[result['population'] >= 1000000]

    # Рассчитываем аварийность: число ДТП на 100 тыс. населения
    result['accident_rate'] = (result['total_accidents'] / result['population']) * 100000

    # Округляем до 2 знаков
    result['accident_rate'] = result['accident_rate'].round(2)

    # Возвращаем только требуемые столбцы
    return result[['region', 'accident_rate']]
