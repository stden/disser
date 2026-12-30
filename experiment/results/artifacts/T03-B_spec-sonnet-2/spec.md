# Спецификация: индекс тяжести последствий ДТП по регионам

## Интерфейс
- Функция `solve(accidents, population)` → `pandas.DataFrame`.
- Входы: `accidents` (region, year, month, category, severity, accidents, dead, injured), `population` (region, year, population). Таблица `population` не используется: индекс не зависит от населения.
- Выход: столбцы `region`, `severity_index` (в этом порядке), индекс 0..n-1.
- Порядок строк: по `region` по возрастанию (алфавитно).
- Округление: до одного знака (round half up через Decimal, без артефактов двоичной арифметики); тип float.

## Требования (EARS)
1. WHEN вызывается solve, THE SYSTEM SHALL суммировать `dead` и `injured` по каждому региону за все годы и месяцы (без фильтра по году).
2. WHEN сумма погибших + раненых региона > 0, THE SYSTEM SHALL вычислить severity_index = dead / (dead + injured) × 100, округлив до одного знака.
3. IF сумма погибших + раненых региона равна 0, THEN THE SYSTEM SHALL исключить регион из результата.
4. IF `dead` или `injured` содержит пропуск (NaN) или нечисловое значение, THEN THE SYSTEM SHALL считать его равным 0.
5. IF `region` пропущен, THEN THE SYSTEM SHALL игнорировать такую строку.
6. IF `accidents` пуст, THEN THE SYSTEM SHALL вернуть пустой DataFrame со столбцами region, severity_index.
7. WHEN регион присутствует в нескольких строках, THE SYSTEM SHALL агрегировать их суммой; `severity` и `category` на фильтрацию не влияют.
8. THE SYSTEM SHALL не изменять входные DataFrame.
