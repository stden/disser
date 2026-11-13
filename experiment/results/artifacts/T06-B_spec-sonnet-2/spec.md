# Спецификация: сезонный индекс аварийности по стране

## Интерфейс
- Вход: `accidents` (region, year, month, category, severity, accidents, dead, injured), `population` (не используется).
- Функция `solve(accidents, population) -> pandas.DataFrame`.
- Выход: столбцы `month` (int, 1–12), `seasonal_index` (float, округление до 3 знаков). Всегда 12 строк, по возрастанию month. Страна в целом, без разбивки по регионам.

## Требования (EARS)
1. WHEN заданы данные, THE SYSTEM SHALL для каждой пары (year, month) просуммировать `accidents` по всем регионам, категориям и степеням тяжести.
2. WHEN для года из данных у месяца нет строк, THE SYSTEM SHALL считать сумму равной 0 (отсутствие строки = нет ДТП), а год учитывать в усреднении.
3. WHEN вычислены суммы, THE SYSTEM SHALL усреднить их по всем годам, присутствующим в данных, для каждого месяца 1–12.
4. THE SYSTEM SHALL вычислить seasonal_index = среднее месяца / среднее двенадцати месячных средних и округлить до 3 знаков.
5. IF значение `accidents` пропущено (NaN), THEN THE SYSTEM SHALL считать его 0.
6. IF месяц вне 1–12 или пропущен, или год пропущен, THEN THE SYSTEM SHALL игнорировать такую строку.
7. IF данных нет или общее среднее равно 0, THEN THE SYSTEM SHALL вернуть 12 строк с seasonal_index = NaN.
8. THE SYSTEM SHALL не использовать population и не зависеть от конкретных регионов и лет.
