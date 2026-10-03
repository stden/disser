# Спецификация

## Интерфейс
- Вход: `accidents` (region, year, month, category, severity, accidents, dead, injured), `population` (не используется).
- Функция `solve(accidents, population) -> DataFrame`.
- Выход: столбцы `region`, `accidents`, `dead` (в этом порядке), индекс 0..n-1.
- Порядок строк: accidents по убыванию, затем region по возрастанию. Округления нет, значения целые.

## Требования
1. WHEN вызвана solve THE SYSTEM SHALL отобрать строки с year == 2023.
2. WHEN строки отобраны THE SYSTEM SHALL сгруппировать их по region и просуммировать accidents и dead.
3. IF в accidents или dead значение пропущено THEN THE SYSTEM SHALL считать его равным 0.
4. IF region пропущен THEN THE SYSTEM SHALL исключить такую строку.
5. IF у региона нет строк за 2023 год THEN THE SYSTEM SHALL не включать его в результат.
6. IF за 2023 год нет ни одной строки THEN THE SYSTEM SHALL вернуть пустой DataFrame с требуемыми столбцами.
7. IF year или числовые поля заданы строками THEN THE SYSTEM SHALL привести их к числам (нечисловые → пропуск).
8. THE SYSTEM SHALL не изменять входные DataFrame и не использовать population.
9. THE SYSTEM SHALL отсортировать результат по accidents убыв., затем region возр.
