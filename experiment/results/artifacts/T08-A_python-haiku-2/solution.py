import pandas as pd


def solve(accidents, population):
    # Фильтруем данные по 2023 году
    accidents_2023 = accidents[accidents['year'] == 2023]

    # Сгруппировываем по регионам и месяцам, суммируем погибших
    monthly_deaths = accidents_2023.groupby(['region', 'month'])['dead'].sum().reset_index()

    # Фильтруем только месяцы с погибшими (dead > 0)
    months_with_deaths = monthly_deaths[monthly_deaths['dead'] > 0]

    # Считаем количество таких месяцев для каждого региона
    result = months_with_deaths.groupby('region').size().reset_index(name='months_with_deaths')

    # Получаем все регионы, которые были в 2023 году (из population)
    regions_2023 = population[population['year'] == 2023]['region'].unique()
    all_regions_df = pd.DataFrame({'region': regions_2023})

    # Делаем left join, чтобы включить регионы без погибших с нулевым значением
    result = all_regions_df.merge(result, on='region', how='left')
    result['months_with_deaths'] = result['months_with_deaths'].fillna(0).astype(int)

    return result.sort_values('region').reset_index(drop=True)
