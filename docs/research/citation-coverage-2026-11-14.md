# Номерные ссылки и полнота библиографии — 14.11.2026

В основной рукописи введены 223 номерных библиографических ссылки с устойчивыми ID. Их отображают 101 вызов `source-cite` с 235 проверенными привязками. Полный исходный список из 254 записей сохранён в [машинном журнале](citation-bindings.json); 35 неиспользуемых позиций исключены из активного списка по отдельному редакционному решению. Добавлены четыре проверенных первичных источника: две модели Anthropic, JSON Schema и Gherkin. Все шесть отечественных публикаций и обе новые образовательные работы сохранены.

## Проверяемый контракт

Канонический активный каталог — `BIBLIOGRAPHY_SOURCES` в `tools/thesis_dsl/citations.py`. Из него строятся frozen `BibliographicEntry` и номера по порядку списка. При редактуре записи сохраняется её `source_id`; номера не хранятся в рукописи вручную. Архивные номера в JSON обозначены `original_number`, действующие — `active_number`.

Обычный `ref` на текст элемента `enum` не поддерживается: эксперимент с Typst 0.15.1 завершился `cannot reference text`. Это соответствует [официальному контракту ref](https://typst.app/docs/reference/model/ref/). Поэтому сохранён исходный `+`-список, а в конце записи помещается невидимый `source-anchor(id)` с metadata и label. `source-cite("bib:...")` печатает `[N]`, создаёт ссылку на якорь и отдельный типизированный metadata-элемент. Это явный специализированный контракт, а не фиктивная ссылка `ref(enum)`.

Компилируемый пример и извлечённый текст PDF подтвердили `References [1] and [2].` и фактические строки `1. Alpha...`, `2. Beta...`. Автотест повторяет компиляцию, PDF text extraction и `query(metadata)`; проверяются реальные числа, а не наличие label в исходном файле.

`validate_citation_metadata` проверяет неизвестные ID, отсутствие цитирования, отсутствие и дубли якорей, неправильные номера и некорректную последовательность каталога. В автореферате без библиографии общий helper не печатает ссылки из совместных файлов введения; для основного текста применена полная проверка.

До → после: свободные авторские упоминания и эвристика фамилий → явные frozen-привязки с точным абзацем, устойчивым ID и содержательным основанием (KISS). Ручные номера → один вычисляемый реестр, генерация списка и helper из него (DRY).

## Доказательства и границы

Исходный снимок: 195 страниц, 254 записи, 10 enum, 42 native ref, 0 библиографических ref и 0 citation metadata. Эти значения сохранены в JSON и не подменены результатом миграции.

После миграции Typst query извлёк 223 bibliography-entry metadata и 101 citation metadata; использованы все 223 действующих ID, журнал `validate_citation_metadata` пуст. Сборки обоих PDF выполнены; после итоговой редакционной компрессии основная рукопись занимает 190 страниц, автореферат — 20 физических страниц. 17 тестов, включая настоящую компиляцию, прошли.

Источники привязывались по различимым работе, автору, году и результату. В частности, разделены две работы Смирнова (2002/2024), Бёккелер (2025/2026), Мюндлера (диффузионные грамматики/PLDI), Faros AI (2025/2026), две публикации Карпатого и работы Шен/Шэнь по разным темам. Общий термин не признавался доказательством использования произвольной работы.

Первичный [arXiv Чоу](https://arxiv.org/abs/2512.22418) указывает подачу 27.12.2025, редакцию 30.12.2025 и принятие ESEC/FSE 2026; эти даты явно разведены в тексте. [MCP changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog) реально открыт: исходный URL не содержит внутреннего пробела.

Добавленные модельные источники: [Claude Haiku 4.5](https://www.anthropic.com/news/claude-haiku-4-5), [Claude Sonnet 5.5](https://www.anthropic.com/claude-sonnet-5-5). В 264 записях эксперимента сохранены только метки `haiku`/`sonnet`; `harness.py` фиксирует запрошенные CLI ID, но серверная ревизия не записана. Это ограничение явно сохранено в тексте; журналы и результаты не изменялись.

Источники для систематизации: [JSON Schema](https://json-schema.org/overview/what-is-jsonschema), [Gherkin](https://cucumber.io/docs/gherkin/reference/). Для всех активных электронных ресурсов указаны даты обращения. Шесть прежде не датированных URL были реально открыты 14.11.2026; недостающие исходные годы не выдумывались.

## Исключённые 35 позиций

Номера ниже относятся к исходному архиву из 254 записей. Записи и причины сохранены полностью; исключение не означает отрицательной оценки публикации.

| Исходный № | Источник | Причина |
|---:|---|---|
| 33 | Armstrong J. Making Reliable Distributed Systems in the Presence of Software Errors: PhD thesis. | Не найдено обсуждения диссертации Армстронга, Erlang или соответствующего подхода к надёжным распределённым системам. |
| 37 | Baader F., Calvanese D., McGuinness D. L., Nardi D., Patel-Schneider P. F. (eds.) The Description Logic Handbook: Theory, Implementation and Applications. | Онтологии упоминаются, но нет идентифицируемого обсуждения Handbook, авторов или конкретного результата логик описаний. |
| 39 | Beck K. Extreme Programming Explained: Embrace Change. | Есть TDD и К. Бек, относящиеся к отдельной русской книге 2003 года (запись 2); Extreme Programming Explained 1999 года отдельно не идентифицируется. |
| 48 | Boehm B. W. A Spiral Model of Software Development and Enhancement | Спиральная модель Б. Боэма 1988 года в действующем основном тексте не рассматривается. |
| 49 | Böhm C., Jacopini G. Flow Diagrams, Turing Machines and Languages with Only Two Formation Rules | Теорема Бёма — Якопини и две формы управления в действующем основном тексте не рассматриваются. |
| 58 | Chamberlin D. D., Boyce R. F. SEQUEL: A Structured English Query Language | SQL приведён как пример ПОЯ; работа о SEQUEL 1974 года и её отличительные результаты не упомянуты. |
| 74 | Codd E. F. A Relational Model of Data for Large Shared Data Banks | SQL и реляционные данные названы, но работа Кодда 1970 года и реляционная модель как её результат не обсуждаются. |
| 77 | Csikszentmihalyi M. Flow: The Psychology of Optimal Experience. | Состояние потока упомянуто в связи с DevEx 2023 года; книгу Чиксентмихайи 1990 года это не идентифицирует. |
| 79 | Cunningham W. The WyCash Portfolio Management System | Упомянут технический долг, но нет У. Каннингема или WyCash; принадлежность конкретной работе 1992 года не подтверждена. |
| 81 | Dahl O.-J., Dijkstra E. W., Hoare C. A. R. Structured Programming. | Есть общий обзор структурного программирования без книги Dahl/Dijkstra/Hoare 1972 года и без различимого изложения её результата. |
| 85 | DeMarco T., Lister T. Peopleware: Productive Projects and Teams. | Peopleware, ДеМарко и Листер в действующем основном тексте не упомянуты. |
| 89 | Dijkstra E. W. Go To Statement Considered Harmful | Заметка Go To Statement Considered Harmful 1968 года не обсуждается; другое упоминание Дейкстры относится к EWD 1036 и статье 1979 года. |
| 94 | Fagan M. E. Design and Code Inspections to Reduce Errors in Program Development | Инспекции Фэгана 1976 года не идентифицируются; общие слова о рецензировании не доказывают использование этой статьи. |
| 98 | Forgy C. L. Rete: A Fast Algorithm for the Many Pattern/Many Object Pattern Match Problem | Rete и Форги в действующем основном тексте не упоминаются. |
| 101 | Fowler M. Continuous Integration [Электронный ресурс]. | Непрерывная интеграция названа как практика, но именно статья Фаулера Continuous Integration отдельно не идентифицируется. |
| 108 | Goldberg A., Robson D. Smalltalk-80: The Language and Its Implementation. | Smalltalk назван в историческом обзоре; монография Goldberg/Robson 1983 года или её отличительные сведения не идентифицируются. |
| 115 | Hoare C. A. R. An Axiomatic Basis for Computer Programming | Аксиоматический метод Хоара 1969 года не обсуждается; общие пред- и постусловия не выделяют эту работу из других источников. |
| 116 | Hoare C. A. R. Communicating Sequential Processes | CSP и статья Communicating Sequential Processes 1978 года в основном тексте не упоминаются. |
| 123 | Humble J., Farley D. Continuous Delivery: Reliable Software Releases through Build, Test, and Deployment Automation. | Continuous Delivery, Хамбл и Фарли 2010 года не идентифицируются; автоматизация поставки упомянута лишь как общая практика. |
| 142 | Kiczales G., Lamping J., Mendhekar A. et al. Aspect-Oriented Programming | Aspect-Oriented Programming и Кичалес в основном тексте не рассматриваются. |
| 144 | Knuth D. E. Structured Programming with go to Statements | Кнут упомянут как создатель TeX; это не относится к статье Structured Programming with go to Statements 1974 года. |
| 147 | Kwa T., West B., Becker J. et al. Measuring AI Ability to Complete Long Software Tasks | Текст обсуждает текущий временной горизонт METR и значения 2026 года (запись 234); отдельный результат Kwa et al. 2025 года не выделен. Требуется самостоятельное содержательное упоминание исходной работы. |
| 150 | Language Server Protocol [Электронный ресурс] | Language Server Protocol/Microsoft LSP в действующем основном тексте не идентифицируется. |
| 163 | Manifesto for Agile Software Development [Электронный ресурс]. | Agile Manifesto 2001 года и его принципы в действующем основном тексте не рассматриваются. |
| 164 | Mark G., Gudith D., Klocke U. The Cost of Interrupted Work: More Speed and Stress | Сосредоточенная работа упомянута, но эксперимент Mark/Gudith/Klocke 2008 года и его результаты не идентифицируются. |
| 165 | Martin J. Application Development Without Programmers. | Р. Мартин назван в связи с Clean Code (запись 6); это другой автор и другая книга, чем J. Martin Application Development Without Programmers 1982 года. |
| 168 | McCarthy J. Recursive Functions of Symbolic Expressions and Their Computation by Machine, Part I | Функциональные языки описаны обобщённо; Lisp, Маккарти и работа Recursive Functions 1960 года не идентифицируются. |
| 169 | McIlroy M. D. Mass Produced Software Components | Повторное использование библиотек упомянуто, но доклад Макилроя о компонентах 1968/1969 года не обсуждается. |
| 174 | Milner R. A Theory of Type Polymorphism in Programming | Есть общая фраза о выводе типов; конкретная теория полиморфизма Милнера 1978 года не идентифицируется. |
| 186 | North D. Introducing BDD | BDD названо в перечне практик без Д. Норта, Introducing BDD 2006 года или специфического изложения метода. |
| 188 | Nygard M. Documenting Architecture Decisions [Электронный ресурс]. | Архитектурные решения упомянуты как документация; статья Nygard 2011 года и формат ADR явно не идентифицируются. |
| 197 | Peng S., Kalliamvakou E., Cihon P., Demirer M. The Impact of AI on Developer Productivity: Evidence from GitHub Copilot. | Исследование Peng et al. 2023 года с отдельным экспериментом Copilot в основном тексте не найдено. Нельзя подменять им эксперименты Cui et al. 2025 года (запись 78). |
| 206 | Royce W. W. Managing the Development of Large Software Systems | Работа Ройса 1970 года не обсуждается; критика каскадности у Занинотто относится к иному источнику. |
| 211 | Skelton M., Pais M. Team Topologies: Organizing Business and Technology Teams for Fast Flow. | Team Topologies, Скелтон и Пайс 2019 года в действующем основном тексте не идентифицируются. |
| 232 | The Reactive Manifesto [Электронный ресурс]. | The Reactive Manifesto и его принципы в действующем основном тексте не рассматриваются. |

## Файлы и API

`plan_citation_edits(entries, bindings, texts)` возвращает предлагаемые тексты без записи; `plan_citation_files(root, bindings)` также добавляет локальные импорты и две генерируемые проекции. `render_bibliography()` и `render_citation_helpers()` предназначены для общего конвейера. Миграция применена один раз после валидации всех точных фрагментов; повторять её поверх вставленных вызовов не следует.

Список затронутых миграцией файлов:

- `typst/parts/section1/13-method-support.typ`
- `typst/parts/section1/03-improvement-approaches.typ`
- `typst/parts/section1/06-abstraction-levels.typ`
- `typst/parts/section1/12-language-oriented.typ`
- `typst/parts/section2/05-formal-properties.typ`
- `typst/parts/section1/05-dsl-approach.typ`
- `typst/parts/section1/07-llm-programming.typ`
- `typst/parts/section1/11-approaches-skills.typ`
- `typst/parts/section1/08-agents-skills.typ`
- `typst/parts/section1/09-spec-driven.typ`
- `typst/parts/section1/10-ai-dlc.typ`
- `typst/parts/section1/04-productivity.typ`
- `typst/parts/section1/02-history-languages.typ`
- `typst/parts/section1/11-education.typ`
- `typst/parts/intro/development.typ`
- `typst/parts/section3/02-llm-integration.typ`
- `typst/parts/section4/04-evaluation.typ`
- `typst/parts/bibliography.typ`
- `generated/citations.typ`

## Итоговая компрессия рукописей

В автореферате сокращены 10 повторяющихся обзорных абзацев: 18 969 → 15 517 символов. Три абзаца со всеми вызовами метрик и p-значений, обе поправки чувствительности, общие формулировки паспорта и основной шрифт сохранены. `typst compile`, `pdfinfo` и `query` подтвердили 20 физических страниц. Отрендерены и просмотрены PNG всех семи страниц с рисунками (9, 11, 12, 13, 14, 16, 18); отмеченное сокращение текста внутри узла рисунка 7 передано в отдельную правку генератора.

В основной рукописи сжаты только разделы 1.7, 1.8 и 1.10: 9013 → 6081 слово (−32,5 %). До → после: подробная хронология выпусков и повторение реферативных выводов → сравнение механизмов, границ экспериментов и требований к передаче знания. Обозначения, схемы, ссылки на них, все 101 вызов библиографических ссылок и полный охват 223 источников сохранены. Полные прежние тексты точных привязок остаются в JSON. Итоговая основная рукопись вернулась с 199 к 190 страницам; обе рукописи компилируются.
