import pandas as pd


def solve(accidents: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    """
    Рассчитывает число ДТП на 10 тыс. населения по каждой степени тяжести за 2023 год.

    Args:
        accidents: DataFrame с данными о ДТП
        population: DataFrame с данными о населении

    Returns:
        DataFrame с колонками [severity, accidents_per_10k],
        где accidents_per_10k округлена до 3 знаков
    """
    # Фильтруем данные по году 2023
    accidents_2023 = accidents[accidents['year'] == 2023].copy()
    population_2023 = population[population['year'] == 2023].copy()

    # Если нет данных за 2023, возвращаем пустой DataFrame
    if accidents_2023.empty or population_2023.empty:
        return pd.DataFrame(columns=['severity', 'accidents_per_10k'])

    # Получаем набор регионов, для которых есть данные о населении за 2023
    regions_with_population = set(population_2023['region'].unique())

    # Фильтруем ДТП только для регионов с данными о населении
    accidents_filtered = accidents_2023[
        accidents_2023['region'].isin(regions_with_population)
    ].copy()

    # Если нет ДТП в регионах с данными о населении, возвращаем пустой DataFrame
    if accidents_filtered.empty:
        return pd.DataFrame(columns=['severity', 'accidents_per_10k'])

    # Суммируем ДТП по severity
    accidents_by_severity = accidents_filtered.groupby('severity', as_index=False)['accidents'].sum()

    # Получаем уникальные значения severity в порядке появления
    severity_order = accidents_filtered['severity'].unique()

    # Суммируем население всех регионов с данными за 2023
    total_population = population_2023['population'].sum()

    # Обработка случая нулевого населения
    if total_population == 0:
        accidents_by_severity['accidents_per_10k'] = 0.0
    else:
        # Рассчитываем accidents_per_10k
        accidents_by_severity['accidents_per_10k'] = (
            accidents_by_severity['accidents'] / total_population * 10000
        )

    # Округляем до 3 знаков
    accidents_by_severity['accidents_per_10k'] = (
        accidents_by_severity['accidents_per_10k'].round(3)
    )

    # Оставляем только нужные колонки
    result = accidents_by_severity[['severity', 'accidents_per_10k']].copy()

    # Переупорядочиваем по порядку появления в исходных данных
    result['severity'] = pd.Categorical(
        result['severity'],
        categories=severity_order,
        ordered=True
    )
    result = result.sort_values('severity')
    result['severity'] = result['severity'].astype(str)

    return result.reset_index(drop=True)
