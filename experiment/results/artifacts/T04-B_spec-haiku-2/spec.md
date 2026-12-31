# Спецификация: Расчёт изменения ДТП (2023 vs 2022)

## Интерфейс

**Входы:**
- `accidents` — pandas.DataFrame с колонками: region, year, month, category, severity, accidents, dead, injured
- `population` — pandas.DataFrame с колонками: region, year, population (не используется в расчётах)

**Выходы:**
- pandas.DataFrame с колонками: `region`, `change_pct` (в таком порядке)

**Порядок строк:**
- По росту значения `region` (лексикографический порядок)

**Тип данных:**
- `region` — строка (string)
- `change_pct` — float (вещественное число, rounded to 1 decimal place)

---

## Требования EARS

### Основной расчёт

WHEN система получает dataframe accidents,  
THE SYSTEM SHALL сгруппировать строки по (region, year) и суммировать колонку `accidents`.

WHEN для региона есть данные за 2022 И 2023 годы,  
THE SYSTEM SHALL вычислить процентное изменение по формуле:  
`change_pct = (accidents_2023 - accidents_2022) / accidents_2022 * 100`

WHEN вычисления закончены,  
THE SYSTEM SHALL округлить результат `change_pct` до 1 десятичного знака (в сторону ближайшего значения).

### Обработка пропусков и граничных случаев

WHEN для региона отсутствуют данные за 2022 год,  
THE SYSTEM SHALL исключить такой регион из результата.

WHEN для региона отсутствуют данные за 2023 год,  
THE SYSTEM SHALL исключить такой регион из результата.

IF количество ДТП в 2022 году равно нулю (accidents_2022 == 0),  
THEN THE SYSTEM SHALL исключить такой регион из результата (деление на ноль).

WHEN в таблице accidents отсутствуют строки за год 2022 или 2023,  
THE SYSTEM SHALL вернуть пустой DataFrame с колонками region и change_pct.

### Обработка данных

WHEN система обрабатывает таблицу accidents,  
THE SYSTEM SHALL игнорировать популяционные данные (population не требуется для расчётов).

WHEN в таблице accidents для одного (region, year) есть несколько строк (разные месяцы, категории, степени тяжести),  
THE SYSTEM SHALL суммировать все значения `accidents` для этой комбинации.

---

## Пример

**Входные данные (accidents):**
```
region         year  accidents
Регион A       2022  100
Регион A       2023  110
Регион B       2023  50
```

**Обработка:**
- Регион A: (110 - 100) / 100 * 100 = 10.0%
- Регион B: отсутствуют данные за 2022 → исключить

**Выходные данные:**
```
region    change_pct
Регион A  10.0
```
