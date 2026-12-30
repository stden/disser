import pandas as pd


def solve(accidents, population):
    acc = accidents.groupby(['region', 'year'], as_index=False)['accidents'].sum()
    pop = (population.dropna(subset=['population'])
           .groupby(['region', 'year'], as_index=False)['population'].max())
    df = acc.merge(pop, on=['region', 'year'], how='inner')
    df = df[df['population'] > 0].copy()
    df['accident_rate'] = df['accidents'] / df['population'] * 100000
    df = df.sort_values(['year', 'accident_rate', 'region'], ascending=[True, False, True])
    df = df.groupby('year', sort=True).head(3)
    return df[['year', 'region', 'accident_rate']].reset_index(drop=True)
