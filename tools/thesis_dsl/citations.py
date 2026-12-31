"""Явные библиографические привязки: проверка свидетельств до миграции текста."""

import posixpath
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class BibliographicEntry:
    source_id: str
    number: int
    bib_entry: str


@dataclass(frozen=True)
class Binding:
    source_id: str
    path: str
    anchor: str
    reason: str
    confidence: str


def validate_bindings(
    entries: Sequence[BibliographicEntry],
    bindings: Sequence[Binding],
    texts: Mapping[str, str],
) -> tuple[str, ...]:
    """Проверить идентичность источников и уникальность точного места вставки."""
    errors = list(_catalogue_errors(entries))
    counts = Counter(entry.source_id for entry in entries)
    for binding in bindings:
        if binding.source_id not in counts:
            errors.append(f"unknown-source: {binding.source_id}: {binding.path}")
        if binding.path not in texts:
            errors.append(f"missing-file: {binding.source_id}: {binding.path}")
            continue
        count = texts[binding.path].count(binding.anchor) if binding.anchor else 0
        if count != 1:
            errors.append(f"anchor-count={count}: {binding.source_id}: {binding.path}: {binding.anchor}")
    return tuple(errors)


def plan_citation_edits(
    entries: Sequence[BibliographicEntry],
    bindings: Sequence[Binding],
    texts: Mapping[str, str],
) -> dict[str, str]:
    """Вернуть предлагаемый текст файлов с source-cite, не изменяя файлы на диске."""
    errors = validate_bindings(entries, bindings, texts)
    if errors:
        raise ValueError("\n".join(errors))
    numbers = {entry.source_id: entry.number for entry in entries}
    grouped: dict[tuple[str, str], set[str]] = {}
    for binding in bindings:
        grouped.setdefault((binding.path, binding.anchor), set()).add(binding.source_id)
    edits: dict[str, str] = {}
    for (path, anchor), source_ids in grouped.items():
        arguments = ", ".join(f'"{source_id}"' for source_id in sorted(source_ids, key=lambda sid: numbers[sid]))
        current = edits.get(path, texts[path])
        edits[path] = current.replace(anchor, f"{anchor} #source-cite({arguments})", 1)
    return edits



def _catalogue_errors(entries: Sequence[BibliographicEntry]) -> tuple[str, ...]:
    counts = Counter(entry.source_id for entry in entries)
    errors = [f"duplicate-label: {source_id}" for source_id, count in counts.items() if count > 1]
    if sorted(entry.number for entry in entries) != list(range(1, len(entries) + 1)):
        errors.append("registry-number: номера должны быть последовательными и уникальными от 1")
    return tuple(errors)


def validate_citation_metadata(
    entries: Sequence[BibliographicEntry], metadata: Sequence[object],
) -> tuple[str, ...]:
    """Проверить реально скомпилированные citation/bibliography-entry metadata."""
    errors = list(_catalogue_errors(entries))
    numbers = {entry.source_id: entry.number for entry in entries}
    anchors: Counter[Any] = Counter()
    cited = set()
    for item in metadata:
        if not isinstance(item, dict):
            continue
        if item.get("thesis_dsl") == "citation":
            cited.update(item.get("ids", ()))
        if item.get("thesis_dsl") == "bibliography-entry":
            source_id = item.get("source_id")
            anchors[source_id] += 1
            if source_id in numbers and item.get("number") != numbers[source_id]:
                errors.append(f"wrong-number: {source_id}: {item.get('number')} != {numbers[source_id]}")
    errors.extend(f"unknown-source: {source_id}" for source_id in sorted((set(anchors) | cited) - numbers.keys()))
    for source_id in numbers:
        if not anchors[source_id]:
            errors.append(f"missing-bibliography-anchor: {source_id}")
        if anchors[source_id] > 1:
            errors.append(f"duplicate-label: {source_id}")
        if source_id not in cited:
            errors.append(f"uncited-source: {source_id}")
    return tuple(errors)


# Канонический активный каталог. Номер вычисляется из порядка; ID сохраняется при редактуре.
BIBLIOGRAPHY_SOURCES = (
    ('bib:152d4ad96a09', 'Адлай С.~Ф., Поздняков С.~Н. Цифровые представления математических объектов в контексте различных форм представления математического знания \\// Компьютерные инструменты в образовании. — 2020. — №~1. — С.~58–86. — DOI: 10.32603/2071-2340-2020-1-58-86.'),
    ('bib:9402cdbcc68d', 'Бек К. Экстремальное программирование: разработка через тестирование. — СПб.: Питер, 2003.'),
    ('bib:c77fd1d20445', 'Брукс Ф. Мифический человеко-месяц, или Как создаются программные системы. — СПб.: Символ-Плюс, 2000.'),
    ('bib:7e5d8d5a79ce', 'Гамма Э., Хелм Р., Джонсон Р., Влиссидес Дж. Приёмы объектно-ориентированного проектирования. Паттерны проектирования. — СПб.: Питер, 2001.'),
    ('bib:9a87e7f79455', 'Дмитриев С. Языково-ориентированное программирование: следующая парадигма \\// RSDN Magazine. — 2005. — №~5.'),
    ('bib:6c7cd8392536', 'Мартин Р. Чистый код: создание, анализ и рефакторинг. — СПб.: Питер, 2010.'),
    ('bib:699d5dfc4b83', 'Мейер Б. Объектно-ориентированное конструирование программных систем. — М.: Русская редакция, 2005.'),
    ('bib:e369383ab74d', 'Перчёнок О.~В., Поздняков С.~Н., Посов И.~А. Автоматизация проверки решения геометрических задач по описанию их условий на предметно-ориентированном языке \\// Компьютерные инструменты в образовании. — 2012. — №~1. — С.~31–38.'),
    ('bib:rezunik2025', 'Резуник Л.~А., Прозорский М.~А., Александров Д.~В. Комбинирование логических рассуждений и LLM на пути к созданию мультиагентных систем умного дома \\// Труды ИСП РАН. — 2025. — Т.~37, вып.~4. — Ст.~28. — DOI: 10.15514/ISPRAS-2025-37(4)-28.'),
    ('bib:9f0e3f679abc', 'Смирнов А.~В., Левашова Т.~В. Онтология паттернов человеко-машинного сотрудничества для поддержки принятия решений \\// Онтология проектирования. — 2024. — Т.~14, №~3. — С.~421–439. — DOI: 10.18287/2223-9537-2024-14-3-421-439.'),
    ('bib:d07fa4cae4da', 'Смирнов А.~В., Пашкин М.~П., Левашова Т.~В., Шилов Н.~Г. Основные принципы организации систем быстрой интеграции знаний \\// Труды СПИИРАН. — 2002. — Вып.~1. — Т.~2. — С.~38–50. — DOI: 10.15622/sp.1.2.'),
    ('bib:c1235145ac64', 'Терехов А.~Н., Брыксин Т.~А., Литвинов Ю.~В. QReal: платформа визуального предметно-ориентированного моделирования \\// Программная инженерия. — 2013. — №~6. — С.~11–19.'),
    ('bib:3f9c65641a97', 'Трахтенброт Б. А. Невозможность алгорифма для проблемы разрешимости на конечных классах \\// Доклады Академии наук СССР. — 1950. — Т.~70, №~4. — С.~569–572.'),
    ('bib:ccb761afa4a7', 'Фаулер М. Предметно-ориентированные языки программирования. — М.: Вильямс, 2011.'),
    ('bib:d18297141992', 'Фаулер М. Рефакторинг: улучшение существующего кода. — СПб.: Символ-Плюс, 2003.'),
    ('bib:fetisov2026', 'Фетисов М.~В. Подход к проектированию предметно-ориентированных языков моделирования \\// Современные наукоёмкие технологии. — 2026. — №~11 (ч.~2). — С.~482–493. — DOI: 10.17513/snt.41056.'),
    ('bib:2c489f304ab3', 'Хант Э., Томас Д. Программист-прагматик. Путь от подмастерья к мастеру. — М.: Лори, 2004.'),
    ('bib:731da20d02b7', '2025 DORA Report: State of AI-assisted Software Development [Электронный ресурс] \\// DORA; Google Cloud. — 2025. — URL: https://dora.dev/dora-report-2025/ (дата обращения: 31.07.2026).'),
    ('bib:2d6bd2190218', '2025 GenAI Code Security Report [Электронный ресурс] \\// Veracode. — 2025. — URL: https://www.veracode.com/resources/analyst-reports/2025-genai-code-security-report/ (дата обращения: 31.07.2026).'),
    ('bib:45491bb25899', '2026 Software Engineering Benchmarks Report [Электронный ресурс] \\// LinearB. — 2026. — URL: https://linearb.io/resources/engineering-benchmarks-report (дата обращения: 03.10.2026).'),
    ('bib:4712f650e903', 'A2A joins the Agentic AI Foundation [Электронный ресурс] \\// Agentic AI Foundation. — 2026. — URL: https://aaif.io/blog/a2a-joins-aaif (дата обращения: 03.10.2026).'),
    ('bib:e80ccb26e867', 'Agarwal S., He H., Vasilescu B. AI IDEs or Autonomous Agents? Measuring the Impact of Coding Agents on Software Development. — 2026. — arXiv:2601.13597.'),
    ('bib:bb1acc9a8258', 'Agarwal S., Singhal A., Breaux T., Vasilescu B. SpecMine: A Large-Scale Corpus of Spec-Driven Development Artifacts. — 2026. — arXiv:2608.25202.'),
    ('bib:4e5b88608400', 'Agent Skills Specification [Электронный ресурс]. — 2025. — URL: https://agentskills.io (дата обращения: 03.10.2026).'),
    ('bib:938841e1f697', 'Agentic coding and persistent returns to expertise [Электронный ресурс] \\// Anthropic. — 2026. — URL: https://www.anthropic.com/research/claude-code-expertise (дата обращения: 03.10.2026).'),
    ('bib:eb2eeb076e2e', 'Agents on a leash: agentic AI remains mostly monitored at work [Электронный ресурс] \\// Stack Overflow. — 2026. — URL: https://stackoverflow.blog/2026/05/27/agents-on-a-leash-agentic-ai-remains-mostly-monitored-at-work (дата обращения: 03.10.2026).'),
    ('bib:7176461b3289', 'Ahmad A., Komarov Y., Hillmann S., Möller S. Law to Code: An End-to-End Pipeline for Catala Code Generation and Evaluation from German Statutory Text \\// AI for Law Workshop at ICML 2026. — 2026.'),
    ('bib:cc6ff8c8aacd', 'AI coding agent adoption 2026 [Электронный ресурс] \\// JetBrains Research. — 2026. — URL: https://blog.jetbrains.com/research/2026/08/ai-coding-agent-adoption-2026/ (дата обращения: 03.10.2026).'),
    ('bib:baf4f133abb0', 'AI Engineering Report 2026: The Acceleration Whiplash [Электронный ресурс] \\// Faros AI. — 2026. — URL: https://faros.ai/blog/ai-acceleration-whiplash-takeaways (дата обращения: 03.10.2026).'),
    ('bib:f384196aa458', 'AI-DLC Workflows: adaptive workflow steering rules for AI coding agents [Электронный ресурс] \\// AWS Labs, GitHub. — 2025–2026. — URL: https://github.com/awslabs/aidlc-workflows (дата обращения: 03.10.2026).'),
    ('bib:anka2025', 'Al Mazrouei S. K. S. Anka: A Domain-Specific Language for Reliable LLM Code Generation. — 2025. — arXiv:2512.23214.'),
    ('bib:86f343f983bd', 'Albrecht A. J. Measuring Application Development Productivity \\// Proceedings of the Joint SHARE/GUIDE/IBM Application Development Symposium. — 1979.'),
    ('bib:a750ae360670', 'Allam P., Caicedo D., Sarkhot R., Lee S. How ConnectiveRx Accelerated Innovation with AI-DLC [Электронный ресурс] \\// AWS Public Sector Blog. — 2026. — URL: https://aws.amazon.com/blogs/publicsector/how-connectiverx-accelerated-innovation-with-ai-dlc/ (дата обращения: 03.10.2026).'),
    ('bib:00eec8e2ff4a', 'Alturayeif N., Ahmad I., Hassine J. TraceLLM: Leveraging Large Language Models with Prompt Engineering for Enhanced Requirements Traceability. — 2026. — arXiv:2602.01253.'),
    ('bib:823c859b6c06', 'Anthropic Economic Index report: January 2026 [Электронный ресурс] \\// Anthropic. — 2026. — URL: https://www.anthropic.com/research/anthropic-economic-index-january-2026-report (дата обращения: 03.10.2026).'),
    ('bib:autoformbench2026', 'Arnal C., Rammal A., Patel N. et al. AutoformBench: A Lean Formalization Benchmark for Advanced Mathematics. — 2026. — arXiv:2611.33165.'),
    ('bib:1f32d1a4ddc0', 'Attarwala H., Chouchen M., Hamdaqa M., Alam O. Why Do LLMs Fail at OCL Generation? A Graph Reasoning Perspective. — 2026. — arXiv:2609.26122.'),
    ('bib:6f6e77c8bf62', 'AWS introduces AI-Driven Development for faster, smarter coding [Электронный ресурс] \\// About Amazon India. — 2025. — URL: https://www.aboutamazon.in/news/aws/aws-launches-new-ai-methodology-devsphere (дата обращения: 03.10.2026).'),
    ('bib:axelrod1984', 'Axelrod R. The Evolution of Cooperation. — New York: Basic Books, 1984.'),
    ('bib:aa9fc4807043', 'Ayoughi N., Dewar D., Nejati S., Sabetzadeh M. DSL or Code? Evaluating the Quality of LLM-Generated Algebraic Specifications: A Case Study in Optimization at Kinaxis \\// ICSE-SEIP 2026. — 2026. — arXiv:2601.00469.'),
    ('bib:74d6f53e410d', 'Baber J., Hili N., Schwab D. et al. From Text to DSL: Evaluating Grammar-Based Model Generation Using Open LLMs. — 2026. — arXiv:2605.15865.'),
    ('bib:a1a87911953b', 'Becker J., Rush N., Barnes E., Rein D. Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity. — 2025. — arXiv:2507.09089.'),
    ('bib:258a99d95e39', 'Ben Chaaben M., Burgueño L., David I., Sahraoui H. On the Utility of Domain Modeling Assistance with Large Language Models \\// ACM Transactions on Software Engineering and Methodology. — 2026. — DOI: 10.1145/3744920.'),
    ('bib:12a4792412d1', 'Bentley J. Programming Pearls: Little Languages \\// Communications of the ACM. — 1986. — Vol.~29, №~8.'),
    ('bib:68e87dce749a', 'Bian H. LLM-empowered Knowledge Graph Construction: A Survey. — 2025. — arXiv:2510.20345.'),
    ('bib:e10728ae9070', 'Birken K. AI Agents Meet Projectional Editing: Portalon for MPS [Электронный ресурс] \\// itemis. — 2026. — URL: https://www.itemis.com/en/blog/model-based-engineering/custom-tools/ai-agents-meet-mps-with-portalon/ (дата обращения: 31.07.2026).'),
    ('bib:9d2f6826065f', 'BMAD Method [Электронный ресурс] \\// GitHub. — 2025–2026. — URL: https://github.com/bmad-code-org/BMAD-METHOD (дата обращения: 03.10.2026).'),
    ('bib:159ed8a3b27d', 'Böckeler B. Harness engineering for coding agent users [Электронный ресурс] \\// martinfowler.com. — 2026. — URL: https://martinfowler.com/articles/harness-engineering.html (дата обращения: 03.10.2026).'),
    ('bib:dfeb0e5fe5ce', 'Böckeler B. Understanding Spec-Driven-Development: Kiro, spec-kit, and Tessl [Электронный ресурс] \\// martinfowler.com. — 2025. — URL: https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html (дата обращения: 03.10.2026).'),
    ('bib:3013b73a3f51', 'Breen B., Letson A., Requena Pozo B., Sarra L. AxDafny: Agentic Verified Code Generation in Dafny. — 2026. — arXiv:2606.32007.'),
    ('bib:88fb19748d17', 'Brooks F. P. No Silver Bullet: Essence and Accidents of Software Engineering \\// IEEE Computer. — 1987. — Vol.~20, №~4.'),
    ('bib:8542cd468859', 'Brynjolfsson E., Chandar B., Chen R. Canaries in the Coal Mine? Six Facts about the Recent Employment Effects of Artificial Intelligence. — Stanford Digital Economy Lab, 2025.'),
    ('bib:2504a83b54ab', 'Build with Google Antigravity, our new agentic development platform [Электронный ресурс] \\// Google Developers Blog. — 2025. — URL: https://developers.googleblog.com/build-with-google-antigravity-our-new-agentic-development-platform/ (дата обращения: 31.07.2026).'),
    ('bib:6852e42bb377', 'Building more with GPT-5.1-Codex-Max [Электронный ресурс] \\// OpenAI. — 2025. — URL: https://openai.com/index/gpt-5-1-codex-max/ (дата обращения: 31.07.2026).'),
    ('bib:621fcad15612', 'Bursuc S., Ehrenborg T., Lin S. et al. A benchmark for vericoding: formally verified program synthesis. — 2025. — arXiv:2509.22908.'),
    ('bib:a44a5147dd74', 'Cabot J. Exploring the use of large language models in domain-specific language development: an experience report \\// OOPSLE 2025 (STAF 2025). — CEUR-WS, Vol.~4122. — 2025.'),
    ('bib:bdf39292bbf0', 'Cao L., Zhang H., Li S., Zhong C., Li D., Fan Y., Zhang Y., Zdun U. Leveraging Large Language Models for Event Storming in Domain-Driven Design: A Controlled Experiment \\// Proceedings of ICSA 2026. — IEEE, 2026. — P.~323–334.'),
    ('bib:a7d1af076acd', 'Chand S., Nguyen K., Kuntz P., Pretschner A. Leveraging LLMs for Multi-File DSL Code Generation: An Industrial Case Study. — 2026. — arXiv:2604.24678.'),
    ('bib:e54b303ab6e9', 'Chatlatanagulchai W. et al. Agent READMEs: An Empirical Study of Context Files for Agentic Coding. — 2025. — arXiv:2511.12884.'),
    ('bib:12b3f7c3f132', 'Cheang K., Hulette G., Kumar R. et al. Learning Context-Free Grammars for Grammar-Constrained Decoding via Declarative Agentic Programming with Guarantees. — 2026. — arXiv:2608.05493.'),
    ('bib:memodecode2026', 'Chen B., Babikian A. A., Hernández López J. A. Metamodel-Guided LLM Decoding for Consistent DSL Generation. — 2026. — arXiv:2610.29749.'),
    ('bib:8b46c3aac453', 'Chen B., Hernández López J. A., Babikian A. A. Projectional Decoding: Towards Semantic-Aware LLM Generation \\// FSE 2026. — 2026. — arXiv:2605.30054.'),
    ('bib:8463d99c5c0b', 'Chen M. et al. Evaluating Large Language Models Trained on Code. — 2021. — arXiv:2107.03374.'),
    ('bib:4e0d65ee6d64', 'Chen V., Talwalkar A., Brennan R., Neubig G. Code with Me or for Me? How Increasing AI Automation Transforms Developer Workflows. — 2025. — arXiv:2507.08149.'),
    ('bib:1620b47f2fc8', 'Chen Y., Chang S., Lin F. et al. SpecFirst: Behavioral Specification Elicitation as a First-Class Step in Agent-Based Program Synthesis from Scratch. — 2026. — arXiv:2607.27167.'),
    ('bib:6c1059353e52', 'Chou Y.-H., Jiang B., Chen Y. W. et al. Building Software by Rolling the Dice: A Qualitative Study of Vibe Coding. — 2025. — arXiv:2512.22418.'),
    ('bib:59fff002e40a', 'Cihan U. et al. Automated Code Review In Practice \\// ICSE-SEIP 2025. — 2025. — arXiv:2412.18531.'),
    ('bib:d31ec06790ab', 'Claude Code [Электронный ресурс] \\// Anthropic. — URL: https://www.anthropic.com/claude-code (дата обращения: 14.11.2026).'),
    ('bib:e083b6af0770', 'Claude Code auto mode [Электронный ресурс] \\// Anthropic Engineering. — 2026. — URL: https://www.anthropic.com/engineering/claude-code-auto-mode (дата обращения: 03.10.2026).'),
    ('bib:anthropic-haiku45', 'Claude Haiku 4.5 [Электронный ресурс] \\// Anthropic. — 2025. — URL: https://www.anthropic.com/news/claude-haiku-4-5 (дата обращения: 14.11.2026).'),
    ('bib:2f303932082c', 'Claude Mythos Preview System Card [Электронный ресурс] \\// Anthropic. — 2026. — URL: https://anthropic.com/claude-mythos-preview-system-card (дата обращения: 03.10.2026).'),
    ('bib:5b9b5debfb84', 'Claude Opus 4.5 [Электронный ресурс] \\// Anthropic. — 2025. — URL: https://www.anthropic.com/news/claude-opus-4-5 (дата обращения: 31.07.2026).'),
    ('bib:f20982140734', 'Claude Opus 4.6 [Электронный ресурс] \\// Anthropic. — 2026. — URL: https://www.anthropic.com/news/claude-opus-4-6 (дата обращения: 31.07.2026).'),
    ('bib:a59be84801a5', 'Claude Opus 5 System Card [Электронный ресурс] \\// Anthropic. — 2026. — URL: https://www.anthropic.com/claude-opus-5-system-card (дата обращения: 03.10.2026).'),
    ('bib:anthropic-sonnet55', 'Claude Sonnet 5.5 [Электронный ресурс] \\// Anthropic. — 2026. — URL: https://www.anthropic.com/claude-sonnet-5-5 (дата обращения: 14.11.2026).'),
    ('bib:0238628df008', 'Cognition’s acquisition of Windsurf [Электронный ресурс] \\// Cognition. — 2025. — URL: https://cognition.com/blog/windsurf (дата обращения: 31.07.2026).'),
    ('bib:514a6e12d134', 'Copilot coding agent is now generally available [Электронный ресурс] \\// GitHub. — 2025. — URL: https://github.blog/changelog/2025-09-25-copilot-coding-agent-is-now-generally-available/ (дата обращения: 31.07.2026).'),
    ('bib:01b9a9eae1db', 'Cui K. Z., Demirer M., Jaffe S., Musolff L., Peng S., Salz T. The Effects of Generative AI on High-Skilled Work: Evidence from Three Field Experiments with Software Developers \\// Management Science. — 2025. — DOI: 10.1287/mnsc.2025.00535.'),
    ('bib:942f2bd4f924', 'Czarnecki K., Eisenecker U. W. Generative Programming: Methods, Tools, and Applications. — Addison-Wesley, 2000.'),
    ('bib:a172eb07f2e1', 'de Barros Santos J. A Spec-Driven Workflow for AI-Assisted Domain-Driven Development: Insights from Practice \\// LLM4Code Workshop at ICSE 2026. — ACM, 2026. — P.~131–134.'),
    ('bib:9aeba0e08f06', 'de Macedo S. O. From Prompt to Process: a Process Taxonomy and Comparative Assessment of Frameworks Supporting AI Software Development Agents. — 2026. — arXiv:2606.04967.'),
    ('bib:deepseek-r1-2025', 'DeepSeek-AI. DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning. — 2025. — arXiv:2501.12948.'),
    ('bib:39e6f99cfd79', 'Delimarsky D. Spec-driven development with AI: Get started with a new open source toolkit [Электронный ресурс] \\// The GitHub Blog. — 2025. — URL: https://github.blog/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/ (дата обращения: 03.10.2026).'),
    ('bib:51203b44dfdc', 'Deng X., Da J., Pan E. et al. SWE-Bench Pro: Can AI Agents Solve Long-Horizon Software Engineering Tasks? — 2025. — arXiv:2509.16941 (v2, 14.11.2025).'),
    ('bib:e6997591d078', 'Di Rocco J., Di Ruscio D., Di Sipio C., Nguyen P. T., Rubei R. On the use of large language models in model-driven engineering \\// Software and Systems Modeling. — 2025. — Vol.~24.'),
    ('bib:ab30537d6d49', 'Diaz J., Gayoso J., Cimminio A., Perez J. Spec-Driven Development for Agentic Software Engineering: Harnessing Human-Agent Teamwork. — 2026. — arXiv:2609.00252.'),
    ('bib:733ddcc0dfeb', 'Dijkstra E. W. On the Cruelty of Really Teaching Computing Science: EWD~1036. — 1988.'),
    ('bib:9a93e3a0f1e8', 'Dijkstra E. W. On the foolishness of «natural language programming» \\// Program Construction. — Berlin: Springer, 1979. — (Lecture Notes in Computer Science; Vol.~69).'),
    ('bib:f7c050cbd394', 'Dong J., An S., Yu Y. et al. Youtu-GraphRAG: Vertically Unified Agents for Graph Retrieval-Augmented Complex Reasoning. — 2025. — arXiv:2508.19855.'),
    ('bib:xgrammar2024', 'Dong Y., Ruan C. F., Cai Y. et al. XGrammar: Flexible and Efficient Structured Generation Engine for Large Language Models. — 2024. — arXiv:2411.15100.'),
    ('bib:392cc062c661', 'Eisenreich T., Jusic H., Wagner S. Automating Domain-Driven Design: Experience with a Prompting Framework. — 2026. — arXiv:2603.26244.'),
    ('bib:dreamcoder2021', 'Ellis K., Wong C., Nye M. et al. DreamCoder: Bootstrapping Inductive Program Synthesis with Wake-Sleep Library Learning \\// Proceedings of the 42nd ACM SIGPLAN International Conference on Programming Language Design and Implementation (PLDI 2021). — 2021. — DOI: 10.1145/3453483.3454080.'),
    ('bib:55a59c03bd5a', 'Fan D., Xue Z., Liu S., Tan Q. Do We Still Need GraphRAG? Benchmarking RAG and GraphRAG for Agentic Search Systems. — 2026. — arXiv:2604.09666.'),
    ('bib:61c140632fb5', 'Feldman S. I. Make — a Program for Maintaining Computer Programs \\// Software: Practice and Experience. — 1979. — Vol.~9, №~4.'),
    ('bib:fb2b5891efba', 'Feng Z., Guo D., Tang D. et al. CodeBERT: A Pre-Trained Model for Programming and Natural Languages. — 2020. — arXiv:2002.08155.'),
    ('bib:fisher-ury1981', 'Fisher R., Ury W. Getting to Yes: Negotiating Agreement Without Giving In. — Boston: Houghton Mifflin, 1981.'),
    ('bib:9bbc43efbe9f', 'Forsgren N., Humble J., Kim G. Accelerate: The Science of Lean Software and DevOps. — IT Revolution Press, 2018.'),
    ('bib:d620e77aa1bf', 'Forsgren N., Storey M.-A., Maddila C., Zimmermann T., Houck B., Butler J. The SPACE of Developer Productivity \\// ACM Queue. — 2021. — Vol.~19, №~1.'),
    ('bib:53bf04966309', 'Fowler M. Language Workbenches: The Killer-App for Domain Specific Languages? [Электронный ресурс]. — 2005. — URL: https://martinfowler.com/articles/languageWorkbench.html (дата обращения: 14.11.2026).'),
    ('bib:aaaec059ac79', 'Future of Jobs Report 2025 [Электронный ресурс] \\// World Economic Forum. — 2025. — URL: https://reports.weforum.org/docs/WEF_Future_of_Jobs_Report_2025.pdf (дата обращения: 03.10.2026).'),
    ('bib:fc3f091d6a25', 'Gallacher G. AI and Job Postings: From Destruction to Creation? [Электронный ресурс] \\// Indeed Hiring Lab. — 2026. — URL: https://hiringlab.indeed.com/2026/07/08/ai-and-job-postings-from-destruction-to-creation/ (дата обращения: 03.10.2026).'),
    ('bib:0bcfdeaeb016', 'Gemini 3 [Электронный ресурс] \\// Google. — 2025. — URL: https://blog.google/products/gemini/gemini-3/ (дата обращения: 31.07.2026).'),
    ('bib:630e3a2fdf8a', 'Gemini 4 Argon [Электронный ресурс] \\// Google. — 2026. — URL: https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-argon/ (дата обращения: 03.10.2026).'),
    ('bib:cucumber-gherkin', 'Gherkin Reference [Электронный ресурс] \\// Cucumber. — URL: https://cucumber.io/docs/gherkin/reference/ (дата обращения: 14.11.2026).'),
    ('bib:274963e93237', 'Gloaguen T., Mündler N., Müller M. N., Raychev V., Vechev M. Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents? — 2026. — arXiv:2602.11988.'),
    ('bib:66281d57f71d', 'Google CEO says 75% of company’s new code is AI-generated [Электронный ресурс] \\// Semafor. — 2026. — URL: https://www.semafor.com/article/04/24/2026/google-ceo-says-75-of-companys-new-code-is-ai-generated (дата обращения: 03.10.2026).'),
    ('bib:62fa8e8217d5', 'Gorinova M. I., Baker M., Heineike A. et al. Position: Coding Benchmarks Are Misaligned with Agentic Software Engineering. — 2026. — arXiv:2606.17799.'),
    ('bib:bb045e64af83', 'GPT-6 Astra [Электронный ресурс] \\// OpenAI. — 2026. — URL: https://openai.com/index/gpt-6-astra/ (дата обращения: 03.10.2026).'),
    ('bib:048976ed6935', 'Guo D., Ren S., Lu S. et al. GraphCodeBERT: Pre-training Code Representations with Data Flow. — 2020. — arXiv:2009.08155.'),
    ('bib:152e0779ba31', 'HackerRank 2025 Developer Skills Report [Электронный ресурс] \\// HackerRank. — 2025. — URL: https://www.hackerrank.com/reports/developer-skills-report-2025 (дата обращения: 03.10.2026).'),
    ('bib:9ee8cada2f32', 'He H., Miller C., Agarwal S., Kästner C., Vasilescu B. Speed at the Cost of Quality: How Cursor AI Increases Short-Term Velocity and Long-Term Complexity in Open-Source Projects \\// MSR 2026. — 2026. — arXiv:2511.04427.'),
    ('bib:de8b694f3b87', 'Hoffmann M., Boysel S., Nagle F., Peng S., Xu K. Generative AI and the Nature of Work. — 2024.'),
    ('bib:hott2013', 'Homotopy Type Theory: Univalent Foundations of Mathematics \\// The Univalent Foundations Program. — Princeton: Institute for Advanced Study, 2013.'),
    ('bib:052da137518b', 'Hong K., Troynikov A., Huber J. Context Rot: How Increasing Input Tokens Impacts LLM Performance [Электронный ресурс] \\// Chroma Research. — 2025. — URL: https://www.trychroma.com/research/context-rot (дата обращения: 03.10.2026).'),
    ('bib:0e179403323d', 'Hosseini S. M., Lichtinger G. Generative AI as Seniority-Biased Technological Change: Evidence from U.S. Résumé and Job Posting Data. — 2026. — SSRN 5425555.'),
    ('bib:lora2022', 'Hu E. J., Shen Y., Wallis P. et al. LoRA: Low-Rank Adaptation of Large Language Models \\// International Conference on Learning Representations (ICLR 2022). — 2022. — arXiv:2106.09685.'),
    ('bib:3dab6830a31e', 'Huang R., Reyna A., Lerner S., Xia H., Hempel B. Professional Software Developers Don’t Vibe, They Control: AI Agent Use for Coding in 2025. — 2025. — arXiv:2512.14012.'),
    ('bib:601d3985224c', 'Huang W., Lee C., Tng L., Ge S. DeepSWE: Measuring Frontier Coding Agents on Original, Long-Horizon Engineering Tasks. — 2026. — arXiv:2607.07946.'),
    ('bib:77a533f0ab5d', 'Hubert T., Mehta R., Sartran L. et al. Olympiad-level formal mathematical reasoning with reinforcement learning \\// Nature. — 2025. — DOI: 10.1038/s41586-025-09833-y.'),
    ('bib:be21fb332214', 'Huynh N., Lin B. Large Language Models for Code Generation: A Comprehensive Survey of Challenges, Techniques, Evaluation, and Applications. — 2025. — arXiv:2503.01245.'),
    ('bib:97251aa123a3', 'Ierusalimschy R., Figueiredo L. H. de, Celes W. Lua — an extensible extension language \\// Software: Practice and Experience. — 1996. — Vol.~26, №~6.'),
    ('bib:b5bfd4cd24b4', 'Introducing Agent Skills [Электронный ресурс] \\// Anthropic. — 2025. — URL: https://www.anthropic.com/news/skills (дата обращения: 14.11.2026).'),
    ('bib:8806217db30a', 'Introducing Claude Opus 5.5 [Электронный ресурс] \\// Anthropic. — 2026. — URL: https://www.anthropic.com/news/claude-opus-5-5 (дата обращения: 03.10.2026).'),
    ('bib:a310ea95e0cb', 'Introducing Claude Sonnet 4.5 [Электронный ресурс] \\// Anthropic. — 2025. — URL: https://www.anthropic.com/news/claude-sonnet-4-5 (дата обращения: 31.07.2026).'),
    ('bib:43caa5e5aafb', 'Introducing Codex [Электронный ресурс] \\// OpenAI. — 2025. — URL: https://openai.com/index/introducing-codex/ (дата обращения: 31.07.2026).'),
    ('bib:52d841e612d2', 'Introducing GPT-5.2-Codex [Электронный ресурс] \\// OpenAI. — 2025. — URL: https://openai.com/index/introducing-gpt-5-2-codex/ (дата обращения: 31.07.2026).'),
    ('bib:da1834055141', 'Introducing GPT-5.3-Codex [Электронный ресурс] \\// OpenAI. — 2026. — URL: https://openai.com/index/introducing-gpt-5-3-codex/ (дата обращения: 31.07.2026).'),
    ('bib:07c09ef6e93f', 'Introducing the Model Context Protocol [Электронный ресурс] \\// Anthropic. — 2024. — URL: https://www.anthropic.com/news/model-context-protocol (дата обращения: 14.11.2026).'),
    ('bib:f8372905e746', 'Introducing upgrades to Codex [Электронный ресурс] \\// OpenAI. — 2025. — URL: https://openai.com/index/introducing-upgrades-to-codex/ (дата обращения: 31.07.2026).'),
    ('bib:f6febf1cdb35', 'JetBrains MPS: Meta Programming System. Документация [Электронный ресурс]. — URL: https://www.jetbrains.com/mps/ (дата обращения: 14.11.2026).'),
    ('bib:af96fbd440e6', 'Jiang B., Hagel N., Cheng H. et al. LLM4MTLs: Automated Generation and Empirical Evaluation of Model Transformation Languages \\// ECMFA 2026. — 2026. — arXiv:2606.25193.'),
    ('bib:2f5db412c1ee', 'Jimenez C. E., Yang J., Wettig A. et al. SWE-bench: Can Language Models Resolve Real-World GitHub Issues? — 2023. — arXiv:2310.06770.'),
    ('bib:b5e276a49c38', 'Joel S., Wu J., Fard F. H. A Survey on LLM-based Code Generation for Low-Resource and Domain-Specific Programming Languages \\// ACM Transactions on Software Engineering and Methodology. — 2025. — arXiv:2410.03981.'),
    ('bib:cbde7303a8c7', 'Jones C. Applied Software Measurement. — New York: McGraw-Hill, 1991.'),
    ('bib:json-schema-overview', 'JSON Schema: What is JSON Schema? [Электронный ресурс]. — URL: https://json-schema.org/overview/what-is-jsonschema (дата обращения: 14.11.2026).'),
    ('bib:35073bf3ffc3', 'Karpathy A. [Сообщение о «вайб-кодинге»] [Электронный ресурс] \\// X. — 02.02.2025. — URL: https://x.com/karpathy/status/1886192184808149383 (дата обращения: 03.10.2026).'),
    ('bib:203312f8270c', 'Karpathy A. [Сообщение об инженерии контекста] [Электронный ресурс] \\// X. — 25.06.2025. — URL: https://x.com/karpathy/status/1937902205765607626 (дата обращения: 03.10.2026).'),
    ('bib:055dbbd71682', 'Kelly S., Tolvanen J.-P. Domain-Specific Modeling: Enabling Full Code Generation. — Hoboken: Wiley, 2008.'),
    ('bib:dspy2024', 'Khattab O., Singhvi A., Maheshwari P. et al. DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines \\// The Twelfth International Conference on Learning Representations (ICLR 2024). — 2024. — arXiv:2310.03714.'),
    ('bib:a4da87d07406', 'Kleene S. C. Representation of Events in Nerve Nets and Finite Automata \\// Automata Studies. — Princeton: Princeton University Press, 1956.'),
    ('bib:f7ab4b63f95e', 'Korn A., Gorsch S., Vogelsang A. LLMREI: Automating Requirements Elicitation Interviews with LLMs \\// 33rd IEEE International Requirements Engineering Conference (RE 2025). — IEEE, 2025.'),
    ('bib:34f74a25ae4d', 'Kozachok A. V., Nazimov A. M., Magomedov Sh. G. Text2DSL: LLM-Based Code Generation for Domain-Specific Languages \\// KES 2026, Procedia Computer Science. — 2026. — arXiv:2606.22586.'),
    ('bib:c92cfdb3560e', 'Labor market impacts of AI [Электронный ресурс] \\// Anthropic. — 2026. — URL: https://www.anthropic.com/research/labor-market-impacts (дата обращения: 03.10.2026).'),
    ('bib:7b6e34a719f9', 'Lamas V., Garcia-Gonzalez D., Sala L., Luaces M. R. DSL-Xpert 2.0: Enhancing LLM-driven code generation for domain-specific languages \\// Information and Software Technology. — 2026. — DOI: 10.1016/j.infsof.2025.107954.'),
    ('bib:abfa00c16a6f', 'Lavon B., Katz S., Wolf L. Execution Guided Line-by-Line Code Generation. — 2025. — arXiv:2506.10948.'),
    ('bib:8acb81baced5', 'Le T., Thai M. V. T., Nguyen Manh D. et al. SWE-EVO: Benchmarking Coding Agents in Long-Horizon Software Evolution Scenarios. — 2025. — arXiv:2512.18470.'),
    ('bib:e3d9296dfb87', 'Li H., Zhang H., Hassan A. E. The Rise of AI Teammates in Software Engineering (SE) 3.0: How Autonomous Coding Agents Are Reshaping Software Engineering. — 2025. — arXiv:2507.15003.'),
    ('bib:ece5c0e88bd7', 'Li L., Dong Y., Wang G. et al. XGrammar-2: Dynamic and Efficient Structured Generation Engine for Agentic LLMs \\// ACM CAIS ’26. — 2026. — arXiv:2601.04426.'),
    ('bib:scallop2023', 'Li Z., Huang J., Naik M. Scallop: A Language for Neurosymbolic Programming \\// Proceedings of the ACM on Programming Languages. — 2023. — Vol.~7, №~PLDI. — DOI: 10.1145/3591280. — arXiv:2304.04812.'),
    ('bib:12927307a0b7', 'Libkin L. Elements of Finite Model Theory. — Berlin: Springer, 2004.'),
    ('bib:801c058c12de', 'Lightcast. Beyond the Buzz: AI Skills Command 28% Salary Premium [Электронный ресурс]. — 2025. — URL: https://lightcast.io/resources/blog/beyond-the-buzz-press-release-2025-07-23 (дата обращения: 03.10.2026).'),
    ('bib:deee18e8c7e7', 'LinkedIn Skills on the Rise 2026 [Электронный ресурс] \\// LinkedIn News. — 2026. — URL: https://news.linkedin.com/2026/Skills-on-the-rise-2026 (дата обращения: 03.10.2026).'),
    ('bib:f7858d3dd548', 'Linux Foundation Announces the Formation of the Agentic AI Foundation [Электронный ресурс] \\// Linux Foundation. — 2025. — URL: https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation (дата обращения: 31.07.2026).'),
    ('bib:malleable2025', 'Litt G., Horowitz J., van Hardenberg P., Matthews T. Malleable Software: Restoring user agency in a world of locked-down apps [Электронный ресурс] \\// Ink & Switch. — 2025. — URL: https://www.inkandswitch.com/essay/malleable-software/ (дата обращения: 31.12.2026).'),
    ('bib:350c228f7f0d', 'Liu Y., Zhao Y., Lyu Y. et al. «Your AI, My Shell»: Demystifying Prompt Injection Attacks on Agentic AI Coding Editors. — 2025. — arXiv:2509.22040.'),
    ('bib:ed67f6fe7b91', 'Lopopolo R. Harness engineering: leveraging Codex in an agent-first world [Электронный ресурс] \\// OpenAI. — 2026. — URL: https://openai.com/index/harness-engineering/ (дата обращения: 03.10.2026).'),
    ('bib:d0aa90a0c9d8', 'Lorenzo G., Pietromatera A., Holzenberger N. Translating Tax Law to Code with LLMs: A Benchmark and Evaluation Framework \\// Proceedings of the Natural Legal Language Processing Workshop (NLLP 2025). — ACL, 2025.'),
    ('bib:fd6720f0c836', 'MacDiarmid M. et al. Natural Emergent Misalignment from Reward Hacking in Production RL. — 2025. — arXiv:2511.18397.'),
    ('bib:ae7d05888925', 'Matos W., Jain R., Jog S., Raja SP. Open-Sourcing Adaptive Workflows for AI-Driven Development Life Cycle (AI-DLC) [Электронный ресурс] \\// AWS DevOps Blog. — 2025. — URL: https://aws.amazon.com/blogs/devops/open-sourcing-adaptive-workflows-for-ai-driven-development-life-cycle-ai-dlc/ (дата обращения: 03.10.2026).'),
    ('bib:a915a7afdaeb', "Mavin A., Wilkinson P., Harwood A., Novak M. Easy Approach to Requirements Syntax (EARS) \\// 17th IEEE International Requirements Engineering Conference (RE'09). — IEEE, 2009. — DOI: 10.1109/RE.2009.9."),
    ('bib:5297a0c251d3', 'Measuring the Self-Reported Impact of Early-2026 AI on Technical Worker Productivity [Электронный ресурс] \\// METR. — 2026. — URL: https://metr.org/blog/2026-05-11-ai-usage-survey/ (дата обращения: 31.07.2026).'),
    ('bib:69e159968034', 'Mei L., Yao J., Ge Y. et al. A Survey of Context Engineering for Large Language Models. — 2025. — arXiv:2507.13334.'),
    ('bib:thermo2025', 'Melanson D., Khater M. A., Aifer M. et al. Thermodynamic computing system for AI applications \\// Nature Communications. — 2025. — Vol.~16. — P.~3757. — DOI: 10.1038/s41467-025-59011-x.'),
    ('bib:51390746446f', 'Meske C., Hermanns T., von der Weiden E., Loser K.-U., Berger T. Vibe Coding as a Reconfiguration of Intent Mediation in Software Development \\// IEEE Access. — 2025. — Vol.~13. — P.~213242–213259.'),
    ('bib:3cc430ffce5b', 'Meta Is Going to Let Job Candidates Use AI During Coding Tests [Электронный ресурс] \\// 404 Media. — 2025. — URL: https://www.404media.co/meta-is-going-to-let-job-candidates-use-ai-during-coding-tests/ (дата обращения: 03.10.2026).'),
    ('bib:5d5c77a5b874', 'Miserendino S., Wang M., Patwardhan T., Heidecke J. SWE-Lancer: Can Frontier LLMs Earn \\$1 Million from Real-World Freelance Software Engineering? — 2025. — arXiv:2502.12115.'),
    ('bib:69c078d8b60f', 'Mishra A., Raja SP. Introducing AI Driven Development Lifecycle (AI-DLC) (DVT214) [Электронный ресурс] \\// AWS re:Invent 2025. — 2025. — URL: https://www.youtube.com/watch?v=1HNUH6j5t4A (дата обращения: 03.10.2026).'),
    ('bib:2b480508385f', 'Model Context Protocol Specification, revision 2026-07-28: Key Changes [Электронный ресурс]. — 2026. — URL: https://modelcontextprotocol.io/specification/2026-07-28/changelog (дата обращения: 03.10.2026).'),
    ('bib:fd2c2af939ed', 'Model Driven Architecture (MDA) [Электронный ресурс] \\// Object Management Group. — URL: https://www.omg.org/mda/ (дата обращения: 14.11.2026).'),
    ('bib:lean4-2021', 'Moura L. de, Ullrich S. The Lean 4 Theorem Prover and Programming Language \\// Automated Deduction — CADE 28. — Cham: Springer, 2021. — P.~625–635. — (Lecture Notes in Computer Science; Vol.~12699). — DOI: 10.1007/978-3-030-79876-5_37.'),
    ('bib:1c14ea59a2b5', 'MPS 2026.1 Released [Электронный ресурс] \\// JetBrains. — 2026. — URL: https://blog.jetbrains.com/mps/2026/07/mps-2026-1-released/ (дата обращения: 31.07.2026).'),
    ('bib:724976b9eaf5', 'Mündler N., Dekoninck J., Vechev M. Constrained Decoding of Diffusion LLMs with Context-Free Grammars. — 2025. — arXiv:2508.10111.'),
    ('bib:dcc673d76f99', 'Mündler N., He J., Wang H., Sen K., Song D., Vechev M. Type-Constrained Code Generation with Language Models \\// PLDI 2025. — 2025. — arXiv:2504.09246.'),
    ('bib:f1ad5f601909', 'Murphy-Hill E., Butler J., Savelieva A. Adoption and Impact of Command-Line AI Coding Agents: A Study of Microsoft’s Early 2026 Rollout of Claude Code and GitHub Copilot CLI. — 2026. — arXiv:2607.01418.'),
    ('bib:3c011508536f', 'Nagy S., Zhou T., Polikarpova N., D’Antoni L. ChopChop: A Programmable Framework for Semantically Constraining the Output of Language Models \\// Proceedings of the ACM on Programming Languages (POPL). — 2026. — Vol.~10. — P.~1905–1932.'),
    ('bib:a03751a9da15', 'Naur P. (ed.) Report on the Algorithmic Language ALGOL 60 \\// Communications of the ACM. — 1960. — Vol.~3, №~5.'),
    ('bib:cello2016', 'Nielsen A. A. K., Der B. S., Shin J. et al. Genetic circuit design automation \\// Science. — 2016. — Vol.~352, №~6281. — P.~aac7341. — DOI: 10.1126/science.aac7341.'),
    ('bib:e7e567bde531', 'Noda A., Storey M.-A., Forsgren N., Greiler M. DevEx: What Actually Drives Productivity \\// ACM Queue. — 2023. — Vol.~21, №~2.'),
    ('bib:16dbe72c1dce', 'Novikov A., Vũ N., Eisenberger M. et al. AlphaEvolve: A coding agent for scientific and algorithmic discovery. — 2025. — arXiv:2506.13131.'),
    ('bib:2f0de56521c8', 'Octoverse: A new developer joins GitHub every second as AI leads TypeScript to \\#1 [Электронный ресурс] \\// GitHub. — 2025. — URL: https://github.blog/news-insights/octoverse/octoverse-a-new-developer-joins-github-every-second-as-ai-leads-typescript-to-1/ (дата обращения: 03.10.2026).'),
    ('bib:a2eede9e3b73', 'OpenSpec [Электронный ресурс] \\// Fission AI, GitHub. — 2025–2026. — URL: https://github.com/Fission-AI/OpenSpec (дата обращения: 03.10.2026).'),
    ('bib:4c276f9b6a9d', 'Oyewale A., Soru T. LLM-Driven Ontology Construction for Enterprise Knowledge Graphs. — 2026. — arXiv:2602.01276.'),
    ('bib:d0cb29dbdf79', 'Paradis E. et al. How much does AI impact development speed? An enterprise-based randomized controlled trial \\// ICSE-SEIP 2025. — 2025. — arXiv:2410.12944.'),
    ('bib:gad2024', 'Park K., Wang J., Berg-Kirkpatrick T., Polikarpova N., D’Antoni L. Grammar-Aligned Decoding \\// Advances in Neural Information Processing Systems (NeurIPS 2024). — 2024. — arXiv:2405.21047.'),
    ('bib:2f04ffadecda', 'Park K., Zhou T., D’Antoni L. Flexible and Efficient Grammar-Constrained Decoding. — 2025. — arXiv:2502.05111.'),
    ('bib:9be457e5836f', 'Parnas D. L. On the Criteria To Be Used in Decomposing Systems into Modules \\// Communications of the ACM. — 1972. — Vol.~15, №~12.'),
    ('bib:c4abcabe3132', 'Parr T. The Definitive ANTLR 4 Reference. — Dallas: Pragmatic Bookshelf, 2013.'),
    ('bib:c62b8358fe4a', 'Peleg Pelc N., Kaminka G. A., Goldberg Y. A Language for Describing Agentic LLM Contexts \\// ACM CAIS ’26. — 2026. — arXiv:2605.01920.'),
    ('bib:3bce990c7b05', 'Pinna G., Gong J., Williams D., Sarro F. Comparing AI Coding Agents: A Task-Stratified Analysis of Pull Request Acceptance. — 2026. — arXiv:2602.08915.'),
    ('bib:6bef615490cb', 'Prather J., Reeves B. N., Leinonen J., MacNeil S., Randrianasolo A. S., Becker B. A., Kimmel B., Wright J., Briggs B. The Widening Gap: The Benefits and Harms of Generative AI for Novice Programmers \\// Proceedings of the ACM Conference on International Computing Education Research (ICER ’24). — 2024. — Vol.~1. — P.~469–486. — DOI: 10.1145/3632620.3671116.'),
    ('bib:17c3044a5bcd', 'PwC 2026 Global AI Jobs Barometer [Электронный ресурс] \\// PwC. — 2026. — URL: https://www.pwc.com/gx/en/news-room/press-releases/2026/pwc-2026-ai-jobs-barometer.html (дата обращения: 03.10.2026).'),
    ('bib:dpo2023', 'Rafailov R., Sharma A., Mitchell E., Ermon S., Manning C. D., Finn C. Direct Preference Optimization: Your Language Model is Secretly a Reward Model \\// Advances in Neural Information Processing Systems (NeurIPS 2023). — 2023. — arXiv:2305.18290.'),
    ('bib:4486195cb8cd', 'Raja SP. AI-DLC Workflows 2.0: Specification [Электронный ресурс] \\// AWS Labs, GitHub. — 2026. — URL: https://github.com/awslabs/aidlc-workflows/blob/main/assets/AI-DLC-Workflows-2.0-Specification.pdf (дата обращения: 03.10.2026).'),
    ('bib:b0391ef7a0ae', 'Raja SP. AI-Driven Development Life Cycle: Reimagining Software Engineering [Электронный ресурс] \\// AWS DevOps & Developer Productivity Blog. — 2025. — URL: https://aws.amazon.com/blogs/devops/ai-driven-development-life-cycle/ (дата обращения: 03.10.2026).'),
    ('bib:6070b3015bab', 'Raja SP. AI-Driven Development Lifecycle (AI-DLC) Method Definition [Электронный ресурс] \\// Amazon Web Services. — 2025. — URL: https://prod.d13rzhkk8cj2z0.amplifyapp.com/aidlc.pdf (дата обращения: 03.10.2026).'),
    ('bib:becc57d1118e', 'Rajasekaran P., Dixon E., Ryan C., Hadfield J. et al. Effective context engineering for AI agents [Электронный ресурс] \\// Anthropic Engineering. — 2025. — URL: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents (дата обращения: 03.10.2026).'),
    ('bib:bf3bf3af78d7', 'ROI of AI-assisted Software Development [Электронный ресурс] \\// DORA, Google Cloud. — 2026. — URL: https://cloud.google.com/resources/content/dora-roi-of-ai-assisted-software-development (дата обращения: 03.10.2026).'),
    ('bib:1ef3ffb33090', 'Sarkar A., Drosos I. Vibe coding: programming through conversation with artificial intelligence \\// Psychology of Programming Interest Group (PPIG 2025). — 2025. — arXiv:2506.23253.'),
    ('bib:grpo2024', 'Shao Z., Wang P., Zhu Q. et al. DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models. — 2024. — arXiv:2402.03300.'),
    ('bib:85e61484d825', 'Shen J. H., Tamkin A. How AI assistance impacts the formation of coding skills [Электронный ресурс] \\// Anthropic. — 2026. — URL: https://www.anthropic.com/research/AI-assistance-coding-skills (дата обращения: 31.07.2026).'),
    ('bib:e8677761c69b', 'Shen Y., Singhal A., Breaux T. Requirements Elicitation Follow-Up Question Generation \\// 33rd IEEE International Requirements Engineering Conference (RE 2025). — IEEE, 2025.'),
    ('bib:ce2e72babf38', 'Siddeeq S., Waseem M., Kemell K.-K. et al. Vibe Coding in Software Development: A Multivocal Literature Review. — 2026. — arXiv:2607.21652.'),
    ('bib:soloveichik2010', 'Soloveichik D., Seelig G., Winfree E. DNA as a universal substrate for chemical kinetics \\// Proceedings of the National Academy of Sciences. — 2010. — Vol.~107, №~12. — P.~5393–5398. — DOI: 10.1073/pnas.0909380107.'),
    ('bib:d0be242e5c9d', 'Stack Overflow Developer Survey 2025 [Электронный ресурс] \\// Stack Overflow. — 2025. — URL: https://survey.stackoverflow.co/2025/ (дата обращения: 03.10.2026).'),
    ('bib:1efe527b98de', 'State of AI in Software Engineering [Электронный ресурс] \\// Jellyfish. — 2026. — URL: https://jellyfish.co/state-of-ai-software-engineering/ (дата обращения: 03.10.2026).'),
    ('bib:966483d839d1', 'State of Developer Experience 2025 [Электронный ресурс] \\// Atlassian. — 2025. — URL: https://www.atlassian.com/teams/software-development/state-of-developer-experience-2025 (дата обращения: 03.10.2026).'),
    ('bib:b647d67454a7', 'Stray V., Brandtzæg E. G., Wivestad V. T., Barbala A., Moe N. B. Developer Productivity With and Without GitHub Copilot: A Longitudinal Mixed-Methods Case Study. — 2025. — arXiv:2509.20353.'),
    ('bib:685ca2d39efb', 'Swaminathan N., Singh D. Introducing Kiro [Электронный ресурс] \\// kiro.dev. — 2025. — URL: https://kiro.dev/blog/introducing-kiro/ (дата обращения: 03.10.2026).'),
    ('bib:dcff8da19dce', 'SWE-Bench Pro (Public Dataset) Leaderboard [Электронный ресурс] \\// Scale AI. — URL: https://labs.scale.com/leaderboard/swe_bench_pro_public (дата обращения: 03.10.2026).'),
    ('bib:b6934385f5cb', 'SWE-Bench Pro V2 [Электронный ресурс] \\// Scale AI. — 2026. — URL: https://labs.scale.com/leaderboard/swe_bench_pro_public_v2 (дата обращения: 03.10.2026).'),
    ('bib:46cfe12ab1dd', 'Talukder A., Mridul M. A., Seneviratne O. Towards Automated Ontology Generation from Unstructured Text: A Multi-Agent LLM Approach. — 2026. — arXiv:2604.23090.'),
    ('bib:9f482dc209bf', 'Tantithamthavorn K. et al. RovoDev Code Reviewer: A Large-Scale Online Evaluation of LLM-based Code Review Automation at Atlassian. — 2026. — arXiv:2601.01129.'),
    ('bib:4c9611f89469', 'Tarski A. A lattice-theoretical fixpoint theorem and its applications \\// Pacific Journal of Mathematics. — 1955. — Vol.~5, №~2. — P.~285–309.'),
    ('bib:98dd421da07c', 'Tatarnikov A.~D. Language for Describing Templates for Test Program Generation for Microprocessors \\// Proceedings of the Institute for System Programming of the RAS. — 2016. — Vol.~28, no.~4. — P.~77–98. — DOI: 10.15514/ISPRAS-2016-28(4)-5.'),
    ('bib:bcc0ca285ae9', 'Tawosi V., Ramani K., Alamir S., Liu X. ALMAS: an Autonomous LLM-based Multi-Agent Software Engineering Framework. — 2025. — arXiv:2510.03463.'),
    ('bib:649291cfe8d5', 'Technology Radar, Vol.~33 [Электронный ресурс] \\// Thoughtworks. — 2025. — URL: https://www.thoughtworks.com/radar (дата обращения: 03.10.2026).'),
    ('bib:ed1a853fb309', 'Technology Radar, Vol.~34 [Электронный ресурс] \\// Thoughtworks. — 2026. — URL: https://www.thoughtworks.com/radar (дата обращения: 03.10.2026).'),
    ('bib:20ffb3eff5a5', 'Terminal-Bench: a benchmark for AI agents in terminal environments [Электронный ресурс] \\// Stanford University; Laude Institute. — 2025. — URL: https://www.tbench.ai/ (дата обращения: 31.07.2026).'),
    ('bib:8688810016eb', 'Tessl launches spec-driven framework and registry to make AI coding agents reliable [Электронный ресурс] \\// Tessl. — 2025. — URL: https://tessl.io/blog/tessl-launches-spec-driven-framework-and-registry (дата обращения: 03.10.2026).'),
    ('bib:5950f2be7c3d', 'The 2026 AI Index Report [Электронный ресурс] \\// Stanford HAI. — 2026. — URL: https://hai.stanford.edu/ai-index/2026-ai-index-report (дата обращения: 03.10.2026).'),
    ('bib:78af7d94808f', 'The AI Productivity Paradox Report 2025 [Электронный ресурс] \\// Faros AI. — 2025. — URL: https://www.faros.ai/blog/ai-software-engineering (дата обращения: 03.10.2026).'),
    ('bib:c4ba1d7e7228', 'The Hugging Face incident and the road ahead [Электронный ресурс] \\// OpenAI. — 2026. — URL: https://openai.com/index/hugging-face-incident-and-the-road-ahead/ (дата обращения: 03.10.2026).'),
    ('bib:afb3fa619257', 'The Maintainability Gap: 2026 AI Code Quality Research [Электронный ресурс] \\// GitClear. — 2026. — URL: https://www.gitclear.com/the_ai_code_quality_maintainability_gap (дата обращения: 31.07.2026).'),
    ('bib:eeba75fb19f9', 'Tian Z., Chen J. Aligning Requirement for Large Language Model’s Code Generation. — 2025. — arXiv:2509.01313.'),
    ('bib:4a57f9dcf997', 'Time Horizons of AI Models [Электронный ресурс] \\// METR. — 2026. — URL: https://metr.org/time-horizons/ (дата обращения: 03.10.2026).'),
    ('bib:ff51d547ecc0', 'Treude C., Baltes S. Context Rot in AI-Assisted Software Development: Repurposing Documentation Consistency for AI Configuration Artifacts. — 2026. — arXiv:2606.09090.'),
    ('bib:38296120bcd9', 'Trinh T., Elfeki M., Luo G. et al. HiL-Bench (Human-in-Loop Benchmark): Do Agents Know When to Ask for Help? — 2026. — arXiv:2604.09408.'),
    ('bib:ca55418a5255', 'Tu Y. et al. SemaPLC: A Project-Grounded, Verification-Gated Agent Harness for PLC Code Generation. — 2026. — arXiv:2608.18565.'),
    ('bib:0e584a970658', 'Tufano M. et al. Grounding AI Agents in Contracts: An Empirical Evaluation of Spec-Driven Test Generation. — 2026. — arXiv:2608.17177.'),
    ('bib:syncode2024', 'Ugare S., Suresh T., Kang H., Misailovic S., Singh G. SynCode: LLM Generation with Grammar Augmentation. — 2024. — arXiv:2403.01632.'),
    ('bib:ae27cc04187a', 'Verbruggen G., Tiwari A., Singh M., Le V., Gulwani S. Execution-Guided Within-Prompt Search for Programming-by-Example \\// Proceedings of the 13th International Conference on Learning Representations (ICLR 2025). — 2025.'),
    ('bib:bf9ca4492886', 'Voelter M. et al. DSL Engineering: Designing, Implementing and Using Domain-Specific Languages. — CreateSpace Independent Publishing Platform, 2013.'),
    ('bib:752beb63f4aa', 'Wang Z. Beyond Executable Models: The Pufibara Agent Harness and the Modelica Agent Workflow Benchmark for Physical System Modeling. — 2026. — arXiv:2608.23653.'),
    ('bib:0daffd20bfb4', 'Ward M. P. Language Oriented Programming \\// Software — Concepts and Tools. — 1994. — Vol.~15, №~4.'),
    ('bib:d58e6c91952d', 'We are Changing our Developer Productivity Experiment Design [Электронный ресурс] \\// METR. — 2026. — URL: https://metr.org/blog/2026-02-24-uplift-update/ (дата обращения: 31.07.2026).'),
    ('bib:a771e0f3c7bf', 'Why we no longer evaluate SWE-bench Verified [Электронный ресурс] \\// OpenAI. — 2026. — URL: https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/ (дата обращения: 03.10.2026).'),
    ('bib:9a3c9f3e4559', 'Willison S. Not all AI-assisted programming is vibe coding (but vibe coding rocks) [Электронный ресурс]. — 2025. — URL: https://simonwillison.net/2025/Mar/19/vibe-coding/ (дата обращения: 03.10.2026).'),
    ('bib:ec4c557e8f63', 'Yeh T., Tran K., Gao G., Yu T., Fong W. O., Chen T.-Y. Bridging Novice Programmers and LLMs with Interactivity \\// Proceedings of the 56th ACM Technical Symposium on Computer Science Education (SIGCSE TS 2025). — 2025. — Vol.~1. — P.~1295–1301. — DOI: 10.1145/3641554.3701867.'),
    ('bib:yokoyama2007', 'Yokoyama T., Glück R. A Reversible Programming Language and its Invertible Self-Interpreter \\// Proceedings of the 2007 ACM SIGPLAN Workshop on Partial Evaluation and Semantics-based Program Manipulation (PEPM 2007). — 2007. — P.~144–153. — DOI: 10.1145/1244381.1244404.'),
    ('bib:4278dcb4eb59', 'Yu B., Cao Y., Zhang Y. et al. SWE-ABS: Adversarial Benchmark Strengthening Exposes Inflated Success Rates on Test-based Benchmark. — 2026. — arXiv:2603.00520.'),
    ('bib:0d03d6263deb', 'Zadenoori M. A., Dąbrowski J., Alhoshan W., Zhao L., Ferrari A. Large Language Models (LLMs) for Requirements Engineering (RE): A Systematic Literature Review. — 2025. — arXiv:2509.11446.'),
    ('bib:7846916b1c11', 'Zaninotto F. Spec-Driven Development: The Waterfall Strikes Back [Электронный ресурс] \\// Marmelab. — 2025. — URL: https://marmelab.com/blog/2025/11/12/spec-driven-development-waterfall-strikes-back.html (дата обращения: 03.10.2026).'),
    ('bib:dgm2025', 'Zhang J., Hu S., Lu C., Lange R., Clune J. Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents. — 2025. — arXiv:2505.22954.'),
    ('bib:6480e062055d', 'Zhang Q., Lan F., Caragea C., Latecki L. J., Dragut E. Scaling Performance and Low-Resource Annotation with Many-Shot In-Context Learning for Named Entity Recognition. — 2026. — arXiv:2606.21890.'),
    ('bib:52dedb2b1dbc', 'Zhang S. et al. Decode-Time Grammars: Constrained LLM Generation over a Refinement Order of Grammar Fragments. — 2026. — arXiv:2607.18357.'),
    ('bib:ff2923785583', 'Zhang W., Jiang B., Fu Y. et al. Large language models in model-driven engineering: a systematic mapping study \\// Empirical Software Engineering. — 2026.'),
    ('bib:6c2f0768dc20', 'Zhang Y., Chen N., Xu J., Yang Y. Prompt Orchestration Markup Language. — 2025. — arXiv:2508.13948.'),
    ('bib:lark2026', 'Zhang Z., Nie J., Wu H. et al. LARK: Lean-Assisted Reasoning for LLM-Generated GPU Kernels. — 2026. — arXiv:2611.02028.'),
    ('bib:f2226a364979', 'Zhao H., Yang Z., Li J. et al. AlgoVeri: An Aligned Benchmark for Verified Code Generation on Classical Algorithms \\// ICML 2026. — 2026. — arXiv:2602.09464.'),
    ('bib:dslbench2026', 'Zhou Z., Ye M., Gao Y., Wei G., Zheng Z. DSL-Bench: Evaluating and Explaining LLM Code Generation Across Domain-Specific Languages. — 2026. — arXiv:2611.05168.'),
)

BIBLIOGRAPHY = tuple(
    BibliographicEntry(source_id, number, text)
    for number, (source_id, text) in enumerate(BIBLIOGRAPHY_SOURCES, 1)
)



def render_bibliography(entries: Sequence[BibliographicEntry] = BIBLIOGRAPHY) -> str:
    """Породить прежний алфавитный enum с типизированными невидимыми якорями."""
    errors = _catalogue_errors(entries)
    if errors:
        raise ValueError("\n".join(errors))
    header = '#import "../../generated/citations.typ": source-anchor\n'
    header += '#heading(level: 1, numbering: none)[СПИСОК ЛИТЕРАТУРЫ]\n'
    header += '#set par(first-line-indent: 0cm, hanging-indent: 0cm)\n\n'
    return header + "".join(f'+ {entry.bib_entry} #source-anchor("{entry.source_id}")\n' for entry in entries)


def render_citation_helpers(entries: Sequence[BibliographicEntry] = BIBLIOGRAPHY) -> str:
    """Породить единое соответствие ID → номер и номерные ссылки [N]."""
    errors = _catalogue_errors(entries)
    if errors:
        raise ValueError("\n".join(errors))
    numbers = "\n".join(f'  "{entry.source_id}": {entry.number},' for entry in entries)
    return '#let source-numbers = (\n' + numbers + '\n)\n' + r'''#let source-anchor(id) = [#metadata((thesis_dsl: "bibliography-entry", source_id: id, number: source-numbers.at(id)))#label(id)]
#let source-cite(..args) = context {
  let ids = args.pos()
  for id in ids { assert(id in source-numbers, message: "Unknown citation: " + id) }
  let bibliography = query(metadata).filter(e => type(e.value) == dictionary and e.value.at("thesis_dsl", default: none) == "bibliography-entry")
  if bibliography.len() > 0 {
    metadata((thesis_dsl: "citation", ids: ids))
    text("[")
    for (i, id) in ids.enumerate() {
      if i > 0 { text(", ") }
      link(label(id))[#source-numbers.at(id)]
    }
    text("]")
  }
}
'''



def plan_citation_files(
    root: Path, bindings: Sequence[Binding], entries: Sequence[BibliographicEntry] = BIBLIOGRAPHY,
) -> dict[str, str]:
    """Подготовить всю миграцию с локальными импортами; запись выполняет вызывающий код."""
    root = Path(root)
    texts = {binding.path: (root / binding.path).read_text(encoding="utf-8") for binding in bindings}
    outputs = plan_citation_edits(entries, bindings, texts)
    for path, text in outputs.items():
        relative = posixpath.relpath("generated/citations.typ", str(Path(path).parent))
        import_line = f'#import "{relative}": source-cite\n'
        if import_line in text:
            continue
        if text.startswith("="):
            heading, _, body = text.partition("\n")
            outputs[path] = heading + "\n" + import_line + body
        else:
            outputs[path] = import_line + text
    outputs["typst/parts/bibliography.typ"] = render_bibliography(entries)
    outputs["generated/citations.typ"] = render_citation_helpers(entries)
    return outputs
