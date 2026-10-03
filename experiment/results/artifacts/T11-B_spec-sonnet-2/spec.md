# Спецификация: ДТП на 10 тыс. населения по степени тяжести, 2023 год

## Интерфейс
- Вход: `solve(accidents, population)` — два pandas.DataFrame.
  - accidents: region, year, month, category, severity, accidents, dead, injured.
  - population: region, year, population.
- Выход: pandas.DataFrame со столбцами `severity`, `accidents_per_10k` (индекс 0..n-1).
- Порядок строк: «лёгкий вред», «тяжёлый вред», «со смертельным исходом», затем прочие значения severity по алфавиту.
- Округление: `accidents_per_10k` округляется до 3 знаков (round) только в конце.
- Входные таблицы не изменяются.

## Требования (EARS)
1. WHEN выполняется расчёт THE SYSTEM SHALL использовать только строки accidents и population с year = 2023.
2. WHEN в population для региона за 2023 год есть значение, не равное пропуску THE SYSTEM SHALL считать, что данные о населении региона есть.
3. IF для региона нет строки population за 2023 год или population пропущено THEN THE SYSTEM SHALL исключить ДТП этого региона из числителя и не включать регион в знаменатель.
4. WHEN есть данные о населении THE SYSTEM SHALL вычислить знаменатель как сумму population за 2023 год по всем регионам с данными о населении (включая регионы без ДТП).
5. WHEN считается числитель THE SYSTEM SHALL суммировать accidents по каждому severity по регионам с данными о населении; пропуски accidents считаются 0.
6. WHEN числитель и знаменатель определены THE SYSTEM SHALL вернуть сумма_ДТП / знаменатель * 10000, округлённое до 3 знаков.
7. IF в population есть несколько строк для одного региона и года THEN THE SYSTEM SHALL использовать последнюю из них.
8. IF в названиях регионов есть пробелы по краям THEN THE SYSTEM SHALL их игнорировать при сопоставлении.
9. THE SYSTEM SHALL выводить каждую степень тяжести, встречающуюся в ДТП за 2023 год; IF у неё нет ДТП в регионах с населением THEN THE SYSTEM SHALL вывести 0.0.
10. IF строк за 2023 год нет в accidents THEN THE SYSTEM SHALL вернуть пустой DataFrame с двумя столбцами.
11. IF знаменатель равен 0 или население отсутствует у всех регионов THEN THE SYSTEM SHALL вернуть accidents_per_10k = NaN для каждой степени тяжести.
12. IF severity пропущен THEN THE SYSTEM SHALL игнорировать такую строку.
