== Экспериментальная оценка эффективности
#import "../../../generated/citations.typ": source-cite

#import "../../../generated/metrics.typ": metrics, metric, p-value
#let series1-min-p = calc.min(..metrics.series1.pairs.values().map(pair => pair.p_mcnemar))
#let dsl-task-results = metrics.series2.by_task.values().map(result => result.K_C_dsl.split("/").map(value => int(value)))

Корректность артефакта, затраты на согласование и самостоятельность эксперта требуют разных проверок. Выполненный вычислительный эксперимент измеряет корректность решений агента при разных способах передачи задачи и знания. Объём артефактов служит косвенной характеристикой предстоящего рецензирования. Для прямой оценки трудозатрат ниже предложены программа сравнения проектов и протокол исследования с участием людей; они ещё не реализованы.

=== Вычислительный эксперимент: форма передачи знания агенту

*Замысел и условия.* Эксперимент разделяет два возможных источника ошибки: способ записи решения и недостаток предметного знания. Первая серия сопоставляет артефакты при полной постановке, вторая — способы передачи знания при краткой. Схема приведена на @fig:exp-design[рисунке]. Предметная область — анализ статистики ДТП — и схема данных взяты из пилотного проекта. Задачи, данные, эталоны, языки, стенд и анализ сохранены в каталоге `experiment/` репозитория диссертации. Протокол и гипотезы каждой серии зафиксированы до её прогонов.

Использован Claude Code в неинтерактивном режиме без пользовательских настроек. Инструменты ограничены каталогом прогона, число шагов — не более 30. Для каждого сочетания задачи, условия и модели (Claude Haiku 4.5 или Claude Sonnet 5.5) выполнено по два прогона. В конфигурации запрошены `claude-haiku-4-5-20251001` и `claude-sonnet-5-5`; в журнале записаны соответствующие метки `haiku` и `sonnet`. Серверная ревизия модели в исходном журнале не фиксировалась, что ограничивает точное воспроизведение внешнего сервиса. Агент мог отлаживать решение на образце; итоговая оценка проводилась автоматически на *скрытом* наборе с другими регионами и граничными случаями реальных выгрузок: отсутствием населения или данных за год, регионами без пострадавших и без ДТП. Выразимость задач на экспериментальных языках заранее проверена эталонными программами. Оценивался перенос решения на данные, которых агент не видел; автор не участвовал в присвоении оценок. #source-cite("bib:anthropic-haiku45", "bib:anthropic-sonnet55")

#figure(
  image("../../../generated/figures/dissertation/exp-design.svg", width: 100%),
  kind: image,
  supplement: [Рисунок],
  caption: [Схема вычислительного эксперимента: две серии, три условия в каждой, оценка на скрытых данных],
) <fig:exp-design>

*Серия 1: полная формулировка задачи.* Двенадцать задач содержат формулы, правила исключения и округления. Сопоставляются непосредственная генерация кода на Python; предварительная спецификация в Markdown в нотации EARS с описанием интерфейса и последующая генерация кода; программа на экспериментальном ПОЯ ADSL. ADSL — декларативный язык аналитических конвейеров по образцу языка данных пилотного проекта, с интерпретатором и валидатором имён таблиц, столбцов и типов на каждом шаге. Проверяются корректность, частота обращений к несуществующим элементам данных и объём артефактов.

В #metric("series1.n_runs", digits: 0) прогонах доли правильных решений составили соответственно #metric("series1.by_condition.A_python.rate_pct", digits: 0)~% (#metric("series1.by_condition.A_python.pass", digits: 0) из #metric("series1.by_condition.A_python.n", digits: 0)), #metric("series1.by_condition.B_spec.rate_pct", digits: 0)~% (#metric("series1.by_condition.B_spec.pass", digits: 0) из #metric("series1.by_condition.B_spec.n", digits: 0)) и #metric("series1.by_condition.C_dsl.rate_pct", digits: 0)~% (#metric("series1.by_condition.C_dsl.pass", digits: 0) из #metric("series1.by_condition.C_dsl.n", digits: 0)). Возник *эффект потолка*: все условия дали высокую корректность, парные различия незначимы (точный критерий Мак-Немара, $p >=$ #str(series1-min-p).replace(".", ",")). Ошибок обращения к несуществующим столбцам не было ни в одном условии, поэтому гипотеза об их сокращении средствами ПОЯ не получила проверки. Возможность исполнения на образце позволяла агентам исправлять такие ошибки самостоятельно.

Медиана объёма программы на ПОЯ меньше объёма спецификации вместе с кодом (#metric("series1.by_condition.C_dsl.review_tokens_median", digits: 0) против #metric("series1.by_condition.B_spec.review_tokens_median", digits: 0) лексем), что подтверждает соответствующую гипотезу. Однако один код на Python короче (#metric("series1.by_condition.A_python.review_tokens_median", digits: 0)): синтаксис JSON делает ADSL многословнее эквивалента на pandas. Компактность зависит от точки сравнения. Серия не выявила преимущества формы артефакта по корректности; эффект потолка и малая выборка не позволяют считать это доказательством эквивалентности условий.

*Серия 2: краткая формулировка и предметное знание.* После эффекта потолка предметом проверки стало знание, которое полная постановка содержит, а краткая предполагает известным. Десять задач сформулированы как обращения эксперта к коллеге: «Социальный риск по регионам за 2023 год: пять худших регионов», «Тяжесть последствий летом и зимой 2023 года по регионам». Эталон опирается на реестр определений показателей — социального риска, аварийности, тяжести последствий с правилом нуля, — периодов, порога «крупный регион» и правил расчёта. Последние включают исключение регионов без данных о населении, расчёт «по стране» по суммарным величинам и сравнение по неокруглённым значениям.

Сопоставлены отсутствие знания, текстовый глоссарий из реестра и расширение языка ADSL-K. В последнем определения реализованы как вычисление именованного показателя, предметные множества и пороги, операции изменения и доли, используемые валидатором и интерпретатором. Зарегистрированные гипотезы предполагают преимущество обоих способов передачи знания перед его отсутствием и корректность ПОЯ не ниже текстового условия; превосходство над текстом исследуется дополнительно. Глоссарий и описание языка порождаются из одного реестра, что по замыслу уравнивает содержание определений. Однако последующий анализ выявил незаписанные соглашения, повлиявшие на сравнение. Итоги #metric("series2.n_runs", digits: 0) прогонов приведены в @tab:exp-results[таблице] и на @fig:exp-results[рисунке].

#figure(
  table(
    columns: (1.4fr, 0.7fr, 0.7fr, 1.1fr, 0.8fr, 0.8fr),
    align: (left, center, center, center, center, center),
    inset: 5pt,
    table.header([*Условие*], [*Haiku 4.5*], [*Sonnet 5.5*], [*Всего (#metric("confidence_pct", digits: 0)~% ДИ)*], [*Поправка 1*], [*Обе поправки*]),
    [Знания нет], [#metric("series2.by_condition_model.K_A_none|haiku.pass", digits: 0)/#metric("series2.by_condition_model.K_A_none|haiku.n", digits: 0)], [#metric("series2.by_condition_model.K_A_none|sonnet.pass", digits: 0)/#metric("series2.by_condition_model.K_A_none|sonnet.n", digits: 0)], [#metric("series2.by_condition.K_A_none.rate_pct", digits: 0)~% (#metric("series2.by_condition.K_A_none.ci_pct.0", digits: 0)–#metric("series2.by_condition.K_A_none.ci_pct.1", digits: 0)~%)], [#metric("sensitivity.by_condition.K_A_none.rate_pct", digits: 0)~%], [#metric("sensitivity.both.by_condition.K_A_none.rate_pct", digits: 0)~%],
    [Знание в тексте (глоссарий)], [#metric("series2.by_condition_model.K_B_glossary|haiku.pass", digits: 0)/#metric("series2.by_condition_model.K_B_glossary|haiku.n", digits: 0)], [#metric("series2.by_condition_model.K_B_glossary|sonnet.pass", digits: 0)/#metric("series2.by_condition_model.K_B_glossary|sonnet.n", digits: 0)], [#metric("series2.by_condition.K_B_glossary.rate_pct", digits: 0)~% (#metric("series2.by_condition.K_B_glossary.ci_pct.0", digits: 0)–#metric("series2.by_condition.K_B_glossary.ci_pct.1", digits: 0)~%)], [#metric("sensitivity.by_condition.K_B_glossary.rate_pct", digits: 0)~%], [#metric("sensitivity.both.by_condition.K_B_glossary.rate_pct", digits: 0)~%],
    [Знание в языке (ADSL-K)], [#metric("series2.by_condition_model.K_C_dsl|haiku.pass", digits: 0)/#metric("series2.by_condition_model.K_C_dsl|haiku.n", digits: 0)], [#metric("series2.by_condition_model.K_C_dsl|sonnet.pass", digits: 0)/#metric("series2.by_condition_model.K_C_dsl|sonnet.n", digits: 0)], [#metric("series2.by_condition.K_C_dsl.rate_pct", digits: 0)~% (#metric("series2.by_condition.K_C_dsl.ci_pct.0", digits: 0)–#metric("series2.by_condition.K_C_dsl.ci_pct.1", digits: 0)~%)], [#metric("sensitivity.by_condition.K_C_dsl.rate_pct", digits: 0)~%], [#metric("sensitivity.both.by_condition.K_C_dsl.rate_pct", digits: 0)~%],
  ),
  caption: [Доля правильных решений во второй серии вычислительного эксперимента],
) <tab:exp-results>

#figure(
  image("../../../generated/figures/dissertation/exp-results.svg", width: 100%),
  kind: image,
  supplement: [Рисунок],
  caption: [Итоги вычислительного эксперимента: а) доли основной серии правильных решений с доверительными интервалами Уилсона (#metric("confidence_pct", digits: 0)~%); б) объём сохранённых артефактов, включая последующее перекодирование ADSL-K],
) <fig:exp-results>

Распределение по задачам на @fig:exp-heatmap[рисунке] раскрывает структуру среднего результата: без знания целиком не решаются E02, E04, E05, E06, E09 и E10, тогда как с ADSL-K каждая задача решается не менее чем в #calc.min(..dsl-task-results.map(result => result.first())) прогонах из #dsl-task-results.first().last(). Ошибки связаны не только с отдельными неудачными прогонами, но и с устойчивыми затруднениями на конкретных задачах.

#figure(
  image("../../../generated/figures/dissertation/exp-heatmap.svg", width: 100%),
  kind: image,
  supplement: [Рисунок],
  caption: [Результаты вычислительного эксперимента по задачам: число правильных решений из #dsl-task-results.first().last() прогонов],
) <fig:exp-heatmap>


*Основная оценка.* В зарегистрированной строгой оценке результаты соответствуют обеим гипотезам серии 2. Без знания правильны #metric("series2.by_condition.K_A_none.rate_pct", digits: 0)~% решений: агенты выбирают правдоподобные формулы и соглашения, не совпадающие с определениями эксперта. Одна модель рассчитала тяжесть последствий как число погибших на 100~тыс. населения вместо числа погибших на 100 пострадавших. Другая применила верную формулу, но округлила до двух знаков вместо одного и оставила пропуск там, где правило задаёт нуль. Передача знания повышает корректность: для глоссария по сравнению с отсутствием знания $p =$ #p-value("series2.pairs.K_B_glossary vs K_A_none.p_mcnemar"), для ADSL-K $p =$ #p-value("series2.pairs.K_C_dsl vs K_A_none.p_mcnemar").

В строгом сравнении ADSL-K дал #metric("series2.by_condition.K_C_dsl.rate_pct", digits: 0) против #metric("series2.by_condition.K_B_glossary.rate_pct", digits: 0)~% с глоссарием; во всех #metric("series2.pairs.K_C_dsl vs K_B_glossary.only_first", digits: 0) расходящихся парах из #(metrics.series2.pairs.at("K_C_dsl vs K_B_glossary").only_first + metrics.series2.pairs.at("K_C_dsl vs K_B_glossary").only_second) верным было решение на ПОЯ ($p =$ #p-value("series2.pairs.K_C_dsl vs K_B_glossary.p_mcnemar")). При поправке Холма — Бонферрони на три плановых сравнения второй серии значимость всех трёх пар сохраняется (даже консервативная поправка Бонферрони для ADSL-K против глоссария даёт $3 dot p approx$ #metric("series2_robustness.bonferroni_dsl_vs_glossary_p", digits: 3) $< 0","05$). Однако более строгая кластерная проверка на уровне #metric("series2_robustness.sign_dsl_vs_none.n_tasks", digits: 0) независимых задач (точный двусторонний знаковый критерий по числу успешных прогонов на задачу, исключающий корреляцию повторов) показывает выигрыш и глоссария, и ADSL-K над отсутствием знания на всех #metric("series2_robustness.sign_dsl_vs_none.wins", digits: 0) из #metric("series2_robustness.sign_dsl_vs_none.n_tasks", digits: 0) задач ($p =$ #p-value("series2_robustness.sign_dsl_vs_none.p_sign")), тогда как ADSL-K превосходит глоссарий на #metric("series2_robustness.sign_dsl_vs_glossary.wins", digits: 0) задачах из #metric("series2_robustness.sign_dsl_vs_glossary.n_tasks", digits: 0) при #metric("series2_robustness.sign_dsl_vs_glossary.ties", digits: 0) ничьих ($p =$ #metric("series2_robustness.sign_dsl_vs_glossary.p_sign", digits: 4), не значимо на уровне $0","05$ даже до анализа чувствительности). Sonnet 5.5 с глоссарием уступила Haiku 4.5 (#metric("series2.by_condition_model.K_B_glossary|sonnet.rate_pct", digits: 0) против #metric("series2.by_condition_model.K_B_glossary|haiku.rate_pct", digits: 0)~%), а с языком обе модели дали высокие результаты. Чтобы отнести это различие к форме знания, необходимо проверить полноту закреплённых в ней соглашений.

*Анализ чувствительности.* Для #(metrics.sensitivity.by_condition.K_B_glossary.pass - metrics.series2.by_condition.K_B_glossary.pass) из #metric("series2.by_condition.K_B_glossary.outcomes.wrong_rows", digits: 0) ошибок в числе строк в текстовом условии существенна одна неоднозначность: регион с данными о населении, но без записей о ДТП Sonnet включала в результат с нулём ДТП, тогда как эталон его исключает. Описание данных («сочетания без ДТП в таблице отсутствуют») допускает обе трактовки, а глоссарий не выбирает между ними. Это дефект постановки, выявленный после прогона. При зачёте обеих трактовок доли составляют #metric("sensitivity.by_condition.K_A_none.rate_pct", digits: 0), #metric("sensitivity.by_condition.K_B_glossary.rate_pct", digits: 0) и #metric("sensitivity.by_condition.K_C_dsl.rate_pct", digits: 0)~%; число расходящихся пар языка и текста равно #(metrics.sensitivity.pairs.at("K_C_dsl vs K_B_glossary").only_first + metrics.sensitivity.pairs.at("K_C_dsl vs K_B_glossary").only_second) ($p =$ #p-value("sensitivity.pairs.K_C_dsl vs K_B_glossary.p_mcnemar"), незначимо).

Оставшиеся ошибки в числе строк (#(metrics.sensitivity.both.by_condition.K_B_glossary.pass - metrics.sensitivity.by_condition.K_B_glossary.pass) случая, E05) относятся ко второму незаписанному соглашению: при нулевом показателе в оба года эталон сохраняет регион с неопределённым изменением, а решение исключает. При допустимости и этой трактовки доли составляют #metric("sensitivity.both.by_condition.K_A_none.rate_pct", digits: 0), #metric("sensitivity.both.by_condition.K_B_glossary.rate_pct", digits: 0) и #metric("sensitivity.both.by_condition.K_C_dsl.rate_pct", digits: 0)~%; число расходящихся пар равно #(metrics.sensitivity.both.pairs.at("K_C_dsl vs K_B_glossary").only_first + metrics.sensitivity.both.pairs.at("K_C_dsl vs K_B_glossary").only_second) ($p =$ #p-value("sensitivity.both.pairs.K_C_dsl vs K_B_glossary.p_mcnemar")). Основная оценка сохраняет заранее заданный критерий; анализ чувствительности показывает зависимость вывода от полноты постановки.

Вывод о роли предметного знания устойчив к обеим поправкам. *Превосходство языковой формы над полным текстовым описанием не подтверждено.* Конструкции ADSL-K определяли порядок агрегирования данных о ДТП и соединения с населением, а также сохранение региона при неопределённом изменении. Эти соглашения были заложены автором языка, но не записаны в глоссарии. Наблюдаемое различие включает эффект более полной фиксации знания и не может быть целиком приписано форме.

*Объём артефактов.* Исходный JSON ADSL-K содержит больше лексем, чем код на Python: медианы #metric("compactness.conditions.K_C_dsl.original_median", digits: 1) и #metric("compactness.conditions.K_B_glossary.original_median", digits: 1). На @fig:exp-results[рисунке] следует различать корректность и объём: высокая доля правильных решений не означает меньшего материала для проверки. Следующее измерение отдельно оценивает влияние конкретного синтаксиса.

==== Последующее измерение компактности

После завершения исходных серий реализован текстовый синтаксис `adsl_k_text.py` с двусторонним преобразованием в прежнее дерево ADSL-K. Команды фильтрации, группировки, соединения, вычисления показателей и вывода разбираются собственным анализатором; семантика остаётся в прежнем интерпретаторе. Автотесты проверяют точное восстановление деревьев #metric("compactness.reference_summary.records", digits: 0) эталонов и равенство результатов на образце и скрытом наборе. Неизвестные поля не отбрасываются молча: непредставимый артефакт учитывается отдельно.

Скрипт `experiment/measure_compactness.py` обрабатывает все #metric("series2.n_runs", digits: 0) сохранённых записей второй серии. Все #metric("compactness.conditions.K_C_dsl.records", digits: 0) сохранённых программ ADSL-K, включая решение с ошибочными значениями, детерминированно перекодированы; ошибочные решения не исключались. Лексемы подсчитаны той же функцией `harness.lexical_tokens`, которая применялась ранее. Результаты приведены в @tab:compact-syntax[таблице]; #metric("compactness.reference_summary.records", digits: 0) эталонов рассмотрены отдельно от решений агента.

#figure(
  kind: table,
  table(
    columns: (2.2fr, 0.7fr, 1fr, 1fr),
    align: left,
    table.header([*Представление*], [*Число*], [*Исходник*], [*Текстовый ПОЯ*]),
    [Python без знания], [#metric("compactness.conditions.K_A_none.records", digits: 0)], [#metric("compactness.conditions.K_A_none.original_median", digits: 1)], [—],
    [Python с глоссарием], [#metric("compactness.conditions.K_B_glossary.records", digits: 0)], [#metric("compactness.conditions.K_B_glossary.original_median", digits: 1)], [—],
    [Программы агента на ADSL-K], [#metric("compactness.conditions.K_C_dsl.records", digits: 0)], [#metric("compactness.conditions.K_C_dsl.original_median", digits: 1)], [#metric("compactness.conditions.K_C_dsl.compact_median", digits: 0)],
    [Эталоны ADSL-K], [#metric("compactness.reference_summary.records", digits: 0)], [#metric("compactness.reference_summary.original_median", digits: 0)], [#metric("compactness.reference_summary.compact_median", digits: 0)],
  ),
  caption: [Медианы числа лексем при последующем перекодировании сохранённых программ],
) <tab:compact-syntax>

Медиана для одних и тех же #metric("compactness.conditions.K_C_dsl.records", digits: 0) программ уменьшается с #metric("compactness.conditions.K_C_dsl.original_median", digits: 1) до #metric("compactness.conditions.K_C_dsl.compact_median", digits: 0) лексем. Измерен текст программы; глоссарий, интерпретатор и затраты на создание языка в этот объём не входят. Это последующее перекодирование, а не новые прогоны ИИ: оценки основной серии корректности сохранены, и равенство точности при непосредственной генерации ИИ-агентом программ на текстовом синтаксисе ADSL-K данным измерением не доказывается. Меньшее число лексем само по себе не доказывает меньшей трудоёмкости рецензирования.

==== Явная фиксация краевых соглашений

Разработка исполнимой операции требует выбрать поведение на краевых входах. В исследованном языке соединение таблиц исключает регион без строк ДТП, а неопределённое изменение 0→0 сохраняется пустым значением в строке результата. Эти решения действовали при исполнении, но отсутствовали в исходном глоссарии. Поэтому наблюдаемое различие нельзя целиком отнести к форме передачи одного и того же полностью заданного знания. Проектирование семантики делает выбор поведения проверяемым; соответствие этого выбора замыслу эксперта требует отдельного согласования.

Подготовлен `GLOSSARY_FULL.md`: исходный текст дополнен ровно двумя выявленными соглашениями, без изменения эталонов. Сценарий `full_glossary_run.py` создаёт отдельную копию стенда, заменяет глоссарий только в ней и фиксирует версии и контрольные суммы. Протокол нового контроля сохранён в `experiment/FULL_GLOSSARY_PROTOCOL.md`; по умолчанию сценарий лишь готовит входы, а реальный вызов агента требует явного флага `--execute`. Новые прогоны не выполнены, поэтому превосходство ПОЯ над дополненным глоссарием не заявляется.

*Границы вывода.* Для исследованных задач подтверждённым фактором оказалась доступность предметного знания: строгие доли правильных решений составили #metric("series2.by_condition.K_A_none.rate_pct", digits: 0)~% без знания и #metric("series2.by_condition.K_C_dsl.rate_pct", digits: 0)~% с ADSL-K. Язык обеспечил однозначное применение соглашений, часть которых отсутствовала в тексте. Эксперимент подтверждает работоспособность механизма, но оставляет открытым преимущество перед текстом той же полноты. Для вывода об эффективности взаимодействия людей необходим следующий уровень проверки.

==== Операционные метрики, стоимость и воспроизводимость прогонов

Дополнительно к доле правильных решений из первичных журналов обеих серий (`runs.jsonl` и `runs_k.jsonl`) вычислены воспроизводимые операционные показатели работы агента по каждому условию $u$:

- медианное время выполнения прогона $tilde(t)(u)$ (в секундах) и медианное число шагов агента $tilde(h)(u)$;
- удельная стоимость верного решения $C_("pass")(u) = (sum_(i in u) c_i) / N_("pass")(u)$, где $c_i$ — зафиксированная стоимость $i$-го прогона, $N_("pass")(u)$ — число правильных решений;
- устойчивая воспроизводимость успеха по парам «задача $times$ модель» (оба независимых повтора верны) $R_("pass"^2)(u) = |{(t, m) : "ok"_(t,m,1) and "ok"_(t,m,2)}| / |T times M|$;
- согласованность повторов (совпадение исходов двух повторов) $R_("agree")(u) = |{(t, m) : "ok"_(t,m,1) = "ok"_(t,m,2)}| / |T times M|$.

Сводка вычисленных показателей приведена в @tab:operational-metrics[таблице]. Число выходных токенов `output_tokens` сохранено в журнале только для первой серии; во второй серии оно не журналировалось.

#figure(
  kind: table,
  {
  set text(size: 10pt)
  table(
    columns: (1.55fr, 0.85fr, 0.7fr, 1.35fr, 0.9fr, 0.9fr),
    align: (left, right, right, right, right, right),
    table.header([*Условие*], [*Время, с*], [*Шаги*], [*Цена / верное, долл.*], [*$R_("pass"^2)$, %*], [*$R_("agree")$, %*]),
    [Серия 1: Python],
    [#metric("operational.series1.A_python.median_wall_s", digits: 1)],
    [#metric("operational.series1.A_python.median_turns", digits: 1)],
    [#metric("operational.series1.A_python.cost_per_pass_usd", digits: 3)],
    [#metric("operational.series1.A_python.pass_both_pct", digits: 1)],
    [#metric("operational.series1.A_python.repeat_agreement_pct", digits: 1)],

    [Серия 1: EARS + Python],
    [#metric("operational.series1.B_spec.median_wall_s", digits: 1)],
    [#metric("operational.series1.B_spec.median_turns", digits: 1)],
    [#metric("operational.series1.B_spec.cost_per_pass_usd", digits: 3)],
    [#metric("operational.series1.B_spec.pass_both_pct", digits: 1)],
    [#metric("operational.series1.B_spec.repeat_agreement_pct", digits: 1)],

    [Серия 1: ADSL],
    [#metric("operational.series1.C_dsl.median_wall_s", digits: 1)],
    [#metric("operational.series1.C_dsl.median_turns", digits: 1)],
    [#metric("operational.series1.C_dsl.cost_per_pass_usd", digits: 3)],
    [#metric("operational.series1.C_dsl.pass_both_pct", digits: 1)],
    [#metric("operational.series1.C_dsl.repeat_agreement_pct", digits: 1)],

    [Серия 2: без знания],
    [#metric("operational.series2.K_A_none.median_wall_s", digits: 1)],
    [#metric("operational.series2.K_A_none.median_turns", digits: 1)],
    [#metric("operational.series2.K_A_none.cost_per_pass_usd", digits: 3)],
    [#metric("operational.series2.K_A_none.pass_both_pct", digits: 1)],
    [#metric("operational.series2.K_A_none.repeat_agreement_pct", digits: 1)],

    [Серия 2: глоссарий],
    [#metric("operational.series2.K_B_glossary.median_wall_s", digits: 1)],
    [#metric("operational.series2.K_B_glossary.median_turns", digits: 1)],
    [#metric("operational.series2.K_B_glossary.cost_per_pass_usd", digits: 3)],
    [#metric("operational.series2.K_B_glossary.pass_both_pct", digits: 1)],
    [#metric("operational.series2.K_B_glossary.repeat_agreement_pct", digits: 1)],

    [Серия 2: ADSL-K],
    [#metric("operational.series2.K_C_dsl.median_wall_s", digits: 1)],
    [#metric("operational.series2.K_C_dsl.median_turns", digits: 1)],
    [#metric("operational.series2.K_C_dsl.cost_per_pass_usd", digits: 3)],
    [#metric("operational.series2.K_C_dsl.pass_both_pct", digits: 1)],
    [#metric("operational.series2.K_C_dsl.repeat_agreement_pct", digits: 1)],
  )
  },
  caption: [Операционные метрики, удельная стоимость верного решения и воспроизводимость повторов по данным обеих серий],
) <tab:operational-metrics>

В первой серии добавление промежуточной текстовой спецификации EARS без прироста точности увеличивает медианное время работы в #metric("operational.ratios.s1_spec_vs_python_wall", digits: 1) раза, медианный объём выходных токенов (с #metric("operational.series1.A_python.median_output_tokens", digits: 0) до #metric("operational.series1.B_spec.median_output_tokens", digits: 0)) — в #metric("operational.ratios.s1_spec_vs_python_output_tokens", digits: 1) раза, а удельную стоимость верного решения — в #metric("operational.ratios.s1_spec_vs_python_cost_per_pass", digits: 2) раза относительно Python.

Во второй серии передача предметного знания снижает стоимость одного верного решения без роста времени выполнения и числа шагов: по сравнению с отсутствием знания ADSL-K уменьшает её в #metric("operational.ratios.s2_none_vs_dsl_cost_per_pass", digits: 1) раза (глоссарий — в #metric("operational.ratios.s2_none_vs_glossary_cost_per_pass", digits: 1) раза), а устойчивая воспроизводимость успеха $R_("pass"^2)$ возрастает с #metric("operational.series2.K_A_none.pass_both_pct", digits: 1)~% до #metric("operational.series2.K_C_dsl.pass_both_pct", digits: 1)~% (с глоссарием — #metric("operational.series2.K_B_glossary.pass_both_pct", digits: 1)~%). Как и для доли правильных решений, эти показатели относятся к сохранённым историческим прогонам и не заменяют прямой оценки трудозатрат человека.

По величине эффекта относительно отсутствия предметного знания ADSL-K даёт абсолютный прирост доли верных решений на #metric("effect_sizes.s2_dsl_vs_none.risk_diff_pp", digits: 1) процентного пункта (относительный риск #metric("effect_sizes.s2_dsl_vs_none.relative_risk", digits: 2), мера Коэна $h =$ #metric("effect_sizes.s2_dsl_vs_none.cohens_h", digits: 2)), а текстовый глоссарий — на #metric("effect_sizes.s2_glossary_vs_none.risk_diff_pp", digits: 1) процентного пункта ($h =$ #metric("effect_sizes.s2_glossary_vs_none.cohens_h", digits: 2)). Разрыв между вероятностью хотя бы одного успешного повтора $R_("pass@2")$ и устойчивым прохождением обоих повторов $R_("pass"^2)$ снижается с #metric("operational.series2.K_A_none.consistency_gap_pp", digits: 1) п.п. без знания до #metric("operational.series2.K_C_dsl.consistency_gap_pp", digits: 1) п.п. в ADSL-K (#metric("operational.series2.K_B_glossary.consistency_gap_pp", digits: 1) п.п. с глоссарием). При перекодировании сохранённых AST в текстовый синтаксис ADSL-K коэффициент лексического сжатия достигает #metric("lexical_efficiency.json_to_text_ratio", digits: 2) относительно JSON и #metric("lexical_efficiency.python_to_text_ratio", digits: 2) относительно кода на Python; все показатели пересчитываются автоматически из журналов сценарием `tools/metrics_report.py`.

Стратификация по моделям и таксономия отказов приведены в @tab:effect-and-models[таблице]. Во всех итоговых артефактах обеих серий отсутствовали структурные отказы `ghost_ref`, `invalid`, `crash` и `no_artifact`; все несовпадения с эталоном распределились исключительно между семантическими классами `wrong_rows` и `wrong_values`. В условии `K_C_dsl` модель Sonnet достигла полного успеха на всех задачах, а единственное расхождение Haiku относится к классу `wrong_values`.

#figure(
  kind: table,
  {
  set text(size: 10pt)
  table(
    columns: (1.5fr, 0.75fr, 0.75fr, 0.75fr, 0.75fr, 0.85fr, 0.85fr),
    align: (left + horizon, right + horizon, right + horizon, right + horizon, right + horizon, right + horizon, right + horizon),
    table.header(
      [*Условие*],
      [*Haiku, %*],
      [*Sonnet, %*],
      [*`pass@2`, %*],
      [*`pass^2`, %*],
      [*`wrong_rows`*],
      [*`wrong_values`*],
    ),
    [Серия 1: Python],
    [#metric("operational.series1.A_python.by_model.haiku.rate_pct", digits: 1)],
    [#metric("operational.series1.A_python.by_model.sonnet.rate_pct", digits: 1)],
    [#metric("operational.series1.A_python.pass_at_2_pct", digits: 1)],
    [#metric("operational.series1.A_python.pass_both_pct", digits: 1)],
    [#metric("operational.series1.A_python.wrong_rows", digits: 0)],
    [#metric("operational.series1.A_python.wrong_values", digits: 0)],

    [Серия 1: EARS + Python],
    [#metric("operational.series1.B_spec.by_model.haiku.rate_pct", digits: 1)],
    [#metric("operational.series1.B_spec.by_model.sonnet.rate_pct", digits: 1)],
    [#metric("operational.series1.B_spec.pass_at_2_pct", digits: 1)],
    [#metric("operational.series1.B_spec.pass_both_pct", digits: 1)],
    [#metric("operational.series1.B_spec.wrong_rows", digits: 0)],
    [#metric("operational.series1.B_spec.wrong_values", digits: 0)],

    [Серия 1: ADSL],
    [#metric("operational.series1.C_dsl.by_model.haiku.rate_pct", digits: 1)],
    [#metric("operational.series1.C_dsl.by_model.sonnet.rate_pct", digits: 1)],
    [#metric("operational.series1.C_dsl.pass_at_2_pct", digits: 1)],
    [#metric("operational.series1.C_dsl.pass_both_pct", digits: 1)],
    [#metric("operational.series1.C_dsl.wrong_rows", digits: 0)],
    [#metric("operational.series1.C_dsl.wrong_values", digits: 0)],

    [Серия 2: без знания],
    [#metric("operational.series2.K_A_none.by_model.haiku.rate_pct", digits: 1)],
    [#metric("operational.series2.K_A_none.by_model.sonnet.rate_pct", digits: 1)],
    [#metric("operational.series2.K_A_none.pass_at_2_pct", digits: 1)],
    [#metric("operational.series2.K_A_none.pass_both_pct", digits: 1)],
    [#metric("operational.series2.K_A_none.wrong_rows", digits: 0)],
    [#metric("operational.series2.K_A_none.wrong_values", digits: 0)],

    [Серия 2: глоссарий],
    [#metric("operational.series2.K_B_glossary.by_model.haiku.rate_pct", digits: 1)],
    [#metric("operational.series2.K_B_glossary.by_model.sonnet.rate_pct", digits: 1)],
    [#metric("operational.series2.K_B_glossary.pass_at_2_pct", digits: 1)],
    [#metric("operational.series2.K_B_glossary.pass_both_pct", digits: 1)],
    [#metric("operational.series2.K_B_glossary.wrong_rows", digits: 0)],
    [#metric("operational.series2.K_B_glossary.wrong_values", digits: 0)],

    [Серия 2: ADSL-K],
    [#metric("operational.series2.K_C_dsl.by_model.haiku.rate_pct", digits: 1)],
    [#metric("operational.series2.K_C_dsl.by_model.sonnet.rate_pct", digits: 1)],
    [#metric("operational.series2.K_C_dsl.pass_at_2_pct", digits: 1)],
    [#metric("operational.series2.K_C_dsl.pass_both_pct", digits: 1)],
    [#metric("operational.series2.K_C_dsl.wrong_rows", digits: 0)],
    [#metric("operational.series2.K_C_dsl.wrong_values", digits: 0)],
  )
  },
  caption: [Стратификация доли правильных решений по моделям, согласованность повторов и таксономия отказов],
) <tab:effect-and-models>

=== Дальнейшая проверка эффективности

Следующие программы описывают будущие измерения; их результаты не входят в выполненную оценку, ограниченную вычислительным экспериментом и проверкой реализуемости на пилоте.

==== Оценка на серии проектов

Предлагается сопоставить разработку с ПОЯ и инструментальным контуром по изложенной выше методике с традиционной разработкой, где требования передаются неформализованно. Единица наблюдения — проектная задача от постановки до приёмки. Для сопоставимости необходимо контролировать сложность и объём задач, квалификацию участников, предметную область и состав базового инструментария. Пилотный проект даёт пример наблюдения, но не контрольную группу.

Программа в @tab:experiment-program[таблице] связывает предполагаемые улучшения с метриками и ожидаемыми источниками данных. Время и итерации характеризуют процесс, дефекты и расхождения — результат, освоение и удовлетворённость — работу участников. Их совместный анализ должен выявить возможный перенос затрат с генерации на рецензирование. Сравнительные данные по программе ещё предстоит собрать.

#figure(
  kind: table,
  {
  set text(size: 12pt)
  table(
    columns: (1fr, 1.5fr, 1.3fr),
    align: left + horizon,
    table.header([*Метрика*], [*Способ измерения*], [*Ожидаемый источник данных*]),
    [Время разработки артефакта],
    [$T_("dev") = t_("accept") − t_("assign")$ — хронометраж по журналу задач от постановки до приёмки],
    [системы управления задачами пилотных проектов],

    [Число итераций согласования],
    [$I_("rev")$ — подсчёт циклов «замечание — исправление» по истории изменений и комментариям],
    [история версий и материалы рецензирования; для пилотного проекта (раздел~4.5) — журнал репозитория],

    [Плотность дефектов],
    [$D_("def") = N_("def") / V$ — число подтверждённых дефектов, отнесённое к объёму артефакта $V$],
    [журналы дефектов; для пилотного проекта (раздел~4.5) — замечания нормоконтроля и отчёты автоматических проверок],

    [Доля автоматически порождаемых артефактов],
    [$S_("gen") = V_("gen") / V_("total")$ — отношение объёма сгенерированных фрагментов к общему объёму],
    [репозиторий пилотного проекта (раздел~4.5): блоки, ограниченные маркерами `spec:start`/`spec:end`],

    [Согласованность артефактов],
    [$C_("drift") = N_("drift") / N_("check")$ — доля расхождений при проверках регенератора (режим `--check`)],
    [журналы конвейера непрерывной интеграции пилотного проекта (раздел~4.5)],

    [Время освоения инструментария экспертом],
    [время от начала работы до первого самостоятельно внесённого экспертом изменения спецификации],
    [история версий; опрос участников],

    [Удовлетворённость участников],
    [анкетирование по порядковой шкале и полуструктурированные интервью по завершении проекта],
    [анкеты и протоколы интервью участников пилотных проектов],
  )
  },
  caption: [Программа сравнительного эксперимента],
) <tab:experiment-program>

==== Исследование с участием людей: протокол

Вычислительный эксперимент не измеряет усилия человека, принимающего результат агента. Остаётся открытым возражение: трудоёмкость может переноситься с написания кода на чтение машинно порождённых артефактов. Для прямой проверки предлагается следующий протокол. *На момент представления работы он не выполнен*; уменьшение затрат на рецензирование пока не подтверждено.

- *Участники:* 8–12 пар «эксперт предметной области — программист», не участвовавших в разработке инструментария; эксперты — специалисты по анализу данных о ДТП или студенты профильных направлений после вводного занятия.
- *Задачи:* по четыре сопоставимые задачи второй серии на пару, по две в каждом условии. Задачи и порядок условий уравновешиваются между парами, повторное решение одной задачи той же парой исключается.
- *Условия (внутрисубъектный план с уравновешиванием порядка):* «код Python с текстовым глоссарием» против «текстовая программа ADSL-K»; в обоих условиях пара должна принять или отклонить результат и исправить найденные дефекты.
- *Измерения:* время рецензирования до решения о приёмке; число внедрённых в артефакт дефектов (заранее подготовленных) и доля обнаруженных; доля ошибочно принятых результатов; субъективная нагрузка по шкале NASA-TLX; полуструктурированное интервью по завершении.
- *Гипотеза:* в условии с ПОЯ время рецензирования и доля пропущенных дефектов ниже при не большей субъективной нагрузке; проверка — критерий Уилкоксона для связанных выборок, размер эффекта с доверительным интервалом.
- *Предварительная регистрация:* гипотезы и план анализа фиксируются до набора участников.

Для профильных студентов протокол связывается с матрицей компетенций главы~1: до и после практикума проверяются объяснение предметного правила, нахождение граничного пробела, формулировка вопроса эксперту и обнаружение заранее внесённого дефекта независимым оракулом. Эти учебные результаты рассматриваются отдельно от времени приёмки кода; исходы будущего образовательного пилота в выполненную оценку не включены.

==== Качественная оценка

Планируемые полуструктурированные интервью должны объяснить количественные различия по трём направлениям: достаточность выразительных средств ПОЯ, самостоятельное освоение конструкций и потребность в помощи программиста, организационные, психологические и технические барьеры внедрения. Предполагается тематическое кодирование протоколов и сопоставление категорий с метриками. Так можно различить причины длительного освоения — сложность языка, неясность предметных определений или организационные ограничения — и проверить самостоятельность эксперта.

==== Проверяемые гипотезы дальнейших серий

Выводы выполненного вычислительного эксперимента и теоретические свойства глав~2–3 позволяют сформулировать фальсифицируемые гипотезы последующих проверок (@tab:future-hypotheses[таблица]). Они охватывают изоляцию полноты текстового глоссария (`H6`), прямую генерацию компактного текстового синтаксиса вместо JSON (`H7`), эскалацию контролируемых граничных неоднозначностей `Amb` к эксперту (`H8`), скорость схождения ремонта по точному журналу нарушений (`H9`), межвендорную переносимость эффекта (`H10`), перекрёстное рецензирование с участием людей (`H11`), а также поэтапное выделение ПОЯ в унаследованном коде и учебном практикуме (`H12`). Детальные протоколы предварительно зафиксированы в каталоге `experiment/`; экспериментальные результаты по гипотезам H6–H12 не получены и сохраняют статус плана.

#figure(
  kind: table,
  {
  set text(size: 10pt)
  table(
    columns: (0.45fr, 1.35fr, 1.2fr, 1.2fr),
    align: left + horizon,
    table.header([*Код*], [*Проверяемое предположение*], [*Целевые метрики и механизм*], [*Критерий фальсификации*]),
    [H6],
    [Выравнивание полноты в `GLOSSARY_FULL.md` уравнивает точность `K_B_glossary_full` и `K_C_dsl` при нулевых структурных сбоях ПОЯ],
    [Доля `pass`, число `ghost_ref` и `invalid` (механизмы~1–2; контроль `FULL_GLOSSARY_PROTOCOL.md`)],
    [Значимое отставание `K_C_dsl` по Мак-Немару ($p < alpha$) или `ghost_ref > 0` при валидации ПОЯ],

    [H7],
    [Прямая генерация текстового `ADSL-K` сохраняет точность JSON AST при сокращении токенов и затрат],
    [Доля `pass`, выходные токены модели, `wall_s`, $C_("pass")$ (условие `K_D_dsl_text`)],
    [Падение точности ниже `K_C_dsl` либо отсутствие снижения токенов и $C_("pass")$ по Уилкоксону],

    [H8],
    [Этап `Inspect` в `Generate` распознаёт граничные пробелы `"Amb"_B != nothing` и эскалирует их как `Ask`],
    [Точность и полнота `Ask`, доля молчаливых ложных принятий `Done` (глава~3, лемма~1)],
    [Отсутствие снижения молчаливых ложных принятий относительно генерации без проверки по Мак-Немару],

    [H9],
    [Типизированный журнал нарушений ПОЯ ускоряет ремонт семантических ошибок по сравнению с `Traceback`],
    [Медианное число шагов `turns` и доля схождения за бюджет $N$ (утверждение~2, механизм~5)],
    [Отсутствие преимущества журнала нарушений по числу шагов или доле схождения],

    [H10],
    [Эффект передачи знания и рост $R_("pass"^2)$ воспроизводятся на независимых семействах языковых моделей],
    [Доля `pass`, $R_("pass"^2)$, поправка Холма — Бонферрони на задачах `E01–E10` (`holdout`)],
    [Исчезновение значимого преимущества `K_C_dsl` над `K_A_none` хотя бы на половине семейств],

    [H11],
    [Текстовый ПОЯ снижает время рецензирования и повышает выявление внесённых дефектов человеком],
    [Время $T_("rev")$, доля найденных дефектов, ошибочные приёмки, NASA-TLX (перекрёстный план)],
    [Отсутствие снижения $T_("rev")$ или роста обнаружения дефектов по Уилкоксону],

    [H12],
    [Инкрементальное выделение ПОЯ снижает дрейф в проектах и развивает выявление пробелов в обучении],
    [$D_("def")$, $I_("rev")$, $C_("drift")$; доля выявленных краевых пробелов до запуска кода],
    [Отсутствие значимых различий с контрольной группой по Манну — Уитни],
  )
  },
  caption: [Предварительно регистрируемые гипотезы дальнейших проверок (статус: план)],
) <tab:future-hypotheses>

==== Статистическая обработка будущих измерений

Для ожидаемых малых выборок предусмотрены критерии Манна — Уитни для независимых групп и Уилкоксона для связанных, интервальные оценки каждой метрики и величины эффекта наряду со статистической значимостью. До накопления достаточных данных количественные выводы по программе не формулируются.

=== Угрозы валидности



*Внутренняя валидность.* Задачи, язык, эталоны и реестр знания составлены автором подхода. Предварительная регистрация, эталонные программы и автоматическая оценка на скрытых данных ограничивают его влияние на присвоение оценок, но не устраняют влияние на постановку. Пилот выполнен при участии автора инструментария как программиста-наставника и свидетельствует о реализуемости, не заменяя независимого сравнения.

*Конструктная валидность.* Правильность относительно эталона не измеряет удобство и понятность результата эксперту. Число лексем — косвенная мера трудоёмкости рецензирования. Имена выходных столбцов в постановках задают минимальный интерфейс для автоматической оценки и смягчают различия между условиями.

*Внешняя валидность.* Исследованы одна предметная область, синтетические данные в схеме пилотного проекта, одна агентная среда и две модели одного производителя. Использован небольшой экспериментальный язык; аналитические задачи не охватывают разработку систем. Перенос на другие области, модели и крупные базы унаследованного кода требует отдельной проверки.

*Статистическая валидность.* Малое число прогонов позволяет выявлять лишь крупные эффекты; незначимость различий первой серии не доказывает их отсутствия. Повторы одной задачи одной моделью не независимы; парные сравнения выполнены точным критерием Мак-Немара по совпадающим сочетаниям «задача — модель — повтор» и дополнены для основной второй серии поправкой Холма — Бонферрони на три сравнения и кластерным точным знаковым критерием на уровне #metrics.series2.by_task.len() задач.

Рассматриваемый далее пилот позволяет проверить работу механизмов формализации и согласования по репозиторию. По нему могут пересчитываться согласованность и доля автоматически порождаемых артефактов; сравнительные оценки времени, дефектов и итераций требуют серии проектов с контрольной группой.
