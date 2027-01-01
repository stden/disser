# Спецификация

## Интерфейс
- Вход: `accidents` (region, year, month, category, severity, accidents, dead, injured), `population` (не используется).
- Функция `solve(accidents, population) -> DataFrame` со столбцами `region`, `category`, `share_pct`.
- Порядок строк: сортировка по region, затем category (по возрастанию); индекс сброшен.
- `share_pct` — float, округление до 1 знака (`round(x, 1)`).

## Требования (EARS)
1. WHEN вызывается solve, THE SYSTEM SHALL отобрать строки с year == 2023.
2. WHEN строки отобраны, THE SYSTEM SHALL просуммировать `accidents` по (region, category) и по region (знаменатель — общее число ДТП региона за 2023, все категории).
3. THE SYSTEM SHALL вычислять share_pct = 100 * сумма(region, category) / сумма(region), округлив до 1 знака.
4. IF значение `accidents` пропущено (NaN) THEN THE SYSTEM SHALL считать его 0.
5. IF region или category пропущены THEN THE SYSTEM SHALL исключить такие строки.
6. IF у пары «регион — категория» в 2023 нет строк THEN THE SYSTEM SHALL не включать пару в результат.
7. IF сумма ДТП региона за 2023 равна 0 THEN THE SYSTEM SHALL исключить регион из результата (деление на ноль недопустимо).
8. IF в 2023 нет данных вообще THEN THE SYSTEM SHALL вернуть пустой DataFrame с требуемыми столбцами.
9. THE SYSTEM SHALL игнорировать population и не изменять входные данные.
10. IF пара присутствует в данных 2023, но её сумма равна 0 при ненулевой сумме региона THEN THE SYSTEM SHALL оставить её со share_pct = 0.0.
