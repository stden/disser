# Спецификация

## Интерфейс
- Вход: accidents (region, year, month, category, severity, accidents, dead, injured), population (не используется).
- Выход: DataFrame со столбцами month, dead_cumulative; 12 строк, month = 1..12, по возрастанию. Целые числа, округление не требуется.

## Требования (EARS)
1. WHEN вызывается solve THE SYSTEM SHALL учитывать только строки с year = 2023 по всем регионам.
2. WHEN считается месяц m THE SYSTEM SHALL вернуть dead_cumulative = сумма dead по всем строкам 2023 года с месяцем ≤ m.
3. IF значение dead пропущено или нечисловое THEN THE SYSTEM SHALL считать его 0.
4. IF в месяце нет строк THEN THE SYSTEM SHALL вывести этот месяц с накопленным итогом предыдущего месяца (0 для января).
5. IF данных за 2023 год нет THEN THE SYSTEM SHALL вернуть 12 строк с нулями.
6. IF month или year пропущены THEN THE SYSTEM SHALL игнорировать такую строку.
7. THE SYSTEM SHALL не зависеть от population и не изменять входные данные.
