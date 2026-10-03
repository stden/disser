# Спецификация: тройка регионов-лидеров по числу ДТП в каждом году

## Интерфейс
- Вход: `accidents` (region, year, month, category, severity, accidents, dead, injured), `population` (не используется).
- Выход: DataFrame со столбцами `year`, `region`, `rank` (в таком порядке), целые year и rank, индекс 0..n-1.
- Порядок строк: по возрастанию year, затем rank. Округления нет.

## Требования
1. WHEN вызывается solve, THE SYSTEM SHALL суммировать `accidents` по паре (year, region) — общее число ДТП.
2. IF значение `accidents` пропущено (NaN) или нечисловое, THEN THE SYSTEM SHALL считать его равным 0.
3. IF region или year пропущены, THEN THE SYSTEM SHALL исключить такие строки.
4. WHEN ранжируется год, THE SYSTEM SHALL упорядочить регионы по убыванию суммы ДТП, при равенстве — по возрастанию названия региона; ранг = позиция в порядке, начиная с 1 (без одинаковых рангов).
5. THE SYSTEM SHALL оставить только регионы с рангом ≤ 3.
6. IF в году менее трёх регионов, THEN THE SYSTEM SHALL вернуть все имеющиеся.
7. IF регион в году имеет сумму 0 (строки есть), THEN THE SYSTEM SHALL учитывать его как обычный регион с 0 ДТП.
8. IF входные данные пусты, THEN THE SYSTEM SHALL вернуть пустой DataFrame с требуемыми столбцами.
