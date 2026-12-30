# Спецификация: ДТП на 10 тыс. населения по степени тяжести, 2023 год

## Интерфейс
- Функция `solve(accidents, population)` (pandas.DataFrame ×2) → pandas.DataFrame.
- Вход accidents: region, year, month, category, severity, accidents, dead, injured. Вход population: region, year, population.
- Выход: столбцы `severity`, `accidents_per_10k` (float, округление до 3 знаков, как pandas `round(3)`).
- Одна строка на степень тяжести. Порядок строк: «лёгкий вред», «тяжёлый вред», «со смертельным исходом», затем прочие значения по алфавиту. Индекс 0..n-1.
- Год расчёта — константа 2023.

## Требования (EARS)
1. WHEN вычисляется показатель, THE SYSTEM SHALL использовать только строки accidents и population с year = 2023.
2. WHEN в population за 2023 год у региона есть непустое значение population, THE SYSTEM SHALL считать регион «имеющим данные о населении».
3. IF у региона нет строки населения за 2023 год ИЛИ population пусто (NaN) THEN THE SYSTEM SHALL исключить его ДТП из числителя и не учитывать его в знаменателе.
4. WHEN знаменатель считается, THE SYSTEM SHALL суммировать население по всем регионам, имеющим данные за 2023 (каждый регион один раз).
5. IF в population за 2023 есть несколько строк одного региона THEN THE SYSTEM SHALL взять первую непустую (регион учитывается один раз).
6. WHEN числитель считается, THE SYSTEM SHALL суммировать accidents по каждой severity по регионам из п.2 (по всем месяцам и категориям); пустые accidents считать 0.
7. THE SYSTEM SHALL вычислять accidents_per_10k = сумма_ДТП / суммарное_население × 10000 и округлять до 3 знаков.
8. WHEN названия регионов отличаются только пробелами по краям, THE SYSTEM SHALL считать их одним регионом (strip).
9. IF severity пуста (NaN) THEN THE SYSTEM SHALL пропустить такую строку.
10. IF суммарное население равно 0 или нет регионов с данными THEN THE SYSTEM SHALL вернуть для каждой степени тяжести NaN (при отсутствии подходящих ДТП — пустой DataFrame с нужными столбцами).
11. THE SYSTEM SHALL не изменять входные DataFrame.
