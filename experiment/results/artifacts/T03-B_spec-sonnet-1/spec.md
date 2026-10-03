# Спецификация: индекс тяжести последствий ДТП по регионам

## Интерфейс
- Функция `solve(accidents, population)` -> `pandas.DataFrame`.
- Входы: `accidents` (region, year, month, category, severity, accidents, dead, injured); `population` (region, year, population). `population` для расчёта не используется.
- Выход: столбцы `region`, `severity_index` (именно в таком порядке), по одной строке на регион.
- Порядок строк: по `region` по возрастанию; индекс сброшен (0..n-1).
- Округление: до одного знака (round half up на десятичном представлении), тип float.

## Требования (EARS)
1. WHEN передана таблица ДТП, THE SYSTEM SHALL просуммировать `dead` и `injured` по каждому региону за все годы и месяцы без фильтрации по году, категории и степени тяжести.
2. WHEN для региона посчитаны суммы D (погибшие) и I (раненые) и D+I > 0, THE SYSTEM SHALL вычислить `severity_index = D / (D + I) × 100`, округлённый до одного знака.
3. IF D + I = 0 для региона, THEN THE SYSTEM SHALL исключить регион из результата (деление на ноль не допускается).
4. IF в `dead` или `injured` значение пропущено (NaN) или нечисловое, THEN THE SYSTEM SHALL считать его равным 0.
5. IF значение `region` пропущено, THEN THE SYSTEM SHALL игнорировать такую строку.
6. IF таблица ДТП пуста или все регионы исключены, THEN THE SYSTEM SHALL вернуть пустой DataFrame со столбцами `region`, `severity_index`.
7. WHEN в таблице есть дублирующиеся строки, THE SYSTEM SHALL учитывать их как есть (каждая строка — отдельная запись).
8. THE SYSTEM SHALL не изменять входные DataFrame и не использовать `population`.
9. IF название региона содержит лишние пробелы по краям, THEN THE SYSTEM SHALL использовать его без изменений (нормализация не выполняется).
