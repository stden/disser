# Спецификация

## Интерфейс
- Вход: `accidents` (region, year, month, category, severity, accidents, dead, injured), `population` (не используется).
- Выход: DataFrame со столбцами `region`, `accidents`, `dead`; одна строка на регион; целые числа, без округления.
- Порядок: accidents по убыванию, затем region по возрастанию; индекс сброшен.

## Требования
- WHEN заданы данные, THE SYSTEM SHALL отобрать строки с year == 2023.
- WHEN строки отобраны, THE SYSTEM SHALL сгруппировать их по region и просуммировать accidents и dead.
- IF в accidents или dead пропуск (NaN), THEN THE SYSTEM SHALL считать его нулём.
- IF region пропущен, THEN THE SYSTEM SHALL исключить такую строку.
- IF за 2023 год нет строк, THEN THE SYSTEM SHALL вернуть пустой DataFrame с требуемыми столбцами.
- IF числовые поля заданы строками, THEN THE SYSTEM SHALL привести их к числам (нечисловое — к нулю).
- WHEN регион имеет строки за 2023 с нулевыми суммами, THE SYSTEM SHALL включить его в результат.
- THE SYSTEM SHALL не изменять входные данные.
