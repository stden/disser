import pandas as pd


def solve(accidents, population):
    """
    Рассчитать тяжесть последствий летом и зимой 2023 года по регионам.

    Тяжесть последствий = число погибших / (погибшие + раненые) * 100
    Летний период: июнь, июль, август (месяцы 6, 7, 8)
    Зимний период: январь, февраль, декабрь (месяцы 1, 2, 12)
    """
    # Фильтруем данные по 2023 году
    df = accidents[accidents['year'] == 2023].copy()

    # Если нет данных за 2023 год, возвращаем пустой DataFrame
    if df.empty:
        return pd.DataFrame(columns=['region', 'severity_summer', 'severity_winter'])

    results = []

    for region in df['region'].unique():
        region_data = df[df['region'] == region]

        # Летние месяцы (6, 7, 8)
        summer_data = region_data[region_data['month'].isin([6, 7, 8])]
        summer_dead = summer_data['dead'].sum()
        summer_injured = summer_data['injured'].sum()
        summer_total_victims = summer_dead + summer_injured

        if summer_total_victims > 0:
            severity_summer = round(summer_dead / summer_total_victims * 100, 1)
        else:
            severity_summer = 0.0

        # Зимние месяцы (1, 2, 12)
        winter_data = region_data[region_data['month'].isin([1, 2, 12])]
        winter_dead = winter_data['dead'].sum()
        winter_injured = winter_data['injured'].sum()
        winter_total_victims = winter_dead + winter_injured

        if winter_total_victims > 0:
            severity_winter = round(winter_dead / winter_total_victims * 100, 1)
        else:
            severity_winter = 0.0

        results.append({
            'region': region,
            'severity_summer': severity_summer,
            'severity_winter': severity_winter
        })

    result_df = pd.DataFrame(results)
    return result_df.sort_values('region').reset_index(drop=True)
