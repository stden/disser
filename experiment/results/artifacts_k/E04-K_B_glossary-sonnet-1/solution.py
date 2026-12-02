import pandas as pd


def _sev(g):
    d, i = g['dead'].sum(), g['injured'].sum()
    return round(d / (d + i) * 100, 1) if d + i > 0 else 0.0


def solve(accidents, population):
    a = accidents[accidents['year'] == 2023]
    regions = sorted(a['region'].unique())
    summer = a[a['month'].isin([6, 7, 8])]
    winter = a[a['month'].isin([1, 2, 12])]
    rows = []
    for r in regions:
        rows.append({
            'region': r,
            'severity_summer': _sev(summer[summer['region'] == r]),
            'severity_winter': _sev(winter[winter['region'] == r]),
        })
    return pd.DataFrame(rows, columns=['region', 'severity_summer', 'severity_winter'])
