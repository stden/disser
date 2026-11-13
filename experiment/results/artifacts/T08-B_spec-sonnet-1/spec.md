# Спецификация

## Интерфейс
- Вход: `accidents` (region, year, month, category, severity, accidents, dead, injured), `population` (не используется).
- Выход: DataFrame со столбцами `region`, `months_with_deaths` (int), RangeIndex, по одной строке на регион.
- Порядок строк: по `region` по возрастанию. Округления нет (целые числа).

## Требования (EARS)
1. WHEN в `accidents` есть строки с year = 2023, THE SYSTEM SHALL вернуть по одной строке для каждого региона, имеющего хотя бы одну такую строку.
2. THE SYSTEM SHALL считать месяц «месяцем с погибшими», если сумма `dead` по всем строкам региона за этот месяц 2023 года (по всем категориям и тяжестям) больше 0.
3. THE SYSTEM SHALL вычислять months_with_deaths как число различных месяцев 2023 года региона с суммой `dead` > 0.
4. IF в регионе в 2023 году ДТП есть, но погибших нет, THEN THE SYSTEM SHALL вернуть months_with_deaths = 0.
5. IF `dead` пропущено или нечисловое, THEN THE SYSTEM SHALL считать его равным 0.
6. IF region пропущен, THEN THE SYSTEM SHALL исключить такую строку.
7. THE SYSTEM SHALL определять погибших только по `dead`, а не по `severity`.
8. IF строк за 2023 год нет, THEN THE SYSTEM SHALL вернуть пустой DataFrame с указанными столбцами.
9. THE SYSTEM SHALL не учитывать другие годы и не изменять входные данные.
