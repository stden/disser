# Рекомендации, выводы и источники

> Часть обзора «Последние достижения в области предметно-ориентированных языков (DSL) 2024-2025»; оглавление — [README](README.md).

## 14. Рекомендации для исследователей и практиков

### 14.1 Когда создавать собственный DSL

**Критерии "GO":**
1. Домен стабилен и хорошо изучен
2. Часто повторяющиеся задачи в домене
3. Доступны доменные эксперты для валидации
4. Ожидается долгосрочное использование (>2 лет)
5. Большое количество пользователей (>10)

**Критерии "NO-GO":**
1. Домен быстро меняется
2. Одноразовые задачи
3. Малое количество пользователей
4. Недостаток ресурсов для поддержки

### 14.2 Выбор language workbench

**JetBrains MPS — когда:**
- Нужна свобода в дизайне нотации (не только текст)
- Требуется композиция множества DSL
- Есть ресурсы на обучение команды

**Eclipse Xtext — когда:**
- Текстовый синтаксис достаточен
- Нужна интеграция с Eclipse EMF
- Важна стабильность и зрелость инструмента

**Spoofax — когда:**
- Нужен full control над всеми аспектами языка
- Исследовательский проект
- Требуется интеграция формальных методов

### 14.3 Интеграция AI в DSL-проекты

**Рекомендуемый подход:**
1. **Начать с RAG** для существующих DSL
   - Низкие затраты
   - Быстрая реализация
   - Хорошие результаты для well-documented DSL

2. **Fine-tuning для production**
   - Когда достаточно данных (>1000 примеров)
   - Для критичных применений
   - Контролируемые затраты на inference

3. **Neurosymbolic для safety-critical**
   - Комбинация neural и symbolic методов
   - Гарантии корректности
   - Explainability

---

## 15. Выводы и тренды 2025

### 15.1 Мейнстрим тренды

1. **Convergence DSL ↔ AI**
   - DSL становятся natural для LLM
   - LLM помогают создавать и использовать DSL
   - Взаимное усиление

2. **Low-Code/No-Code = DSL для всех**
   - Визуальные DSL для citizen developers
   - AI-assisted app building
   - Democratization разработки

3. **Industrial adoption**
   - DSL переходят из academia в industry
   - Case studies и success stories
   - ROI становится очевидным

### 15.2 Emerging тренды

1. **Neurosymbolic Program Synthesis**
   - Combining лучших из neural и symbolic
   - Correctness + flexibility
   - Будущее автоматизации DSL-разработки

2. **Live, collaborative DSL environments**
   - Real-time collaboration на уровне моделей
   - Cloud-based language workbenches
   - Version control для моделей

3. **DSL-as-a-Service**
   - Облачные платформы для создания и hosting DSL
   - Pay-per-use модель
   - Instant deployment

### 15.3 Вызовы и риски

1. **Обучение и adoption**
   - Сопротивление изменениям
   - Инвестиции в обучение
   - Долгий ROI период

2. **Vendor lock-in**
   - Зависимость от языковых платформ
   - Сложность миграции
   - Риски устаревания инструментов

3. **Качество AI-генерированного кода**
   - Галлюцинации LLM
   - Security vulnerabilities
   - Необходимость верификации

---

## Источники и дальнейшее чтение

### Конференции и журналы
1. MODELS (ACM/IEEE International Conference on Model Driven Engineering)
2. Software and Systems Modeling (Springer)
3. Expert Systems (Wiley)
4. Formal Methods in System Design
5. NeurIPS (Neural Information Processing Systems)
6. ASPLOS (Architectural Support for Programming Languages and Operating Systems)

### Ключевые публикации 2024-2025
1. "Bridging MDE and AI" (Software and Systems Modeling, 2024)
2. "Survey on LLM-based Code Generation" (arXiv:2410.03981, октябрь 2024)
3. "DSL-Xpert: LLM-driven Generic DSL Code Generation" (MODELS 2024)
4. "Neurosymbolic Program Synthesis" (NeurIPS 2024)
5. "Industrial applications of large language models" (Scientific Reports, 2025)

### Рыночные отчёты
1. Gartner: "Magic Quadrant for Enterprise Low-Code Application Platforms" (2024)
2. Precedence Research: "Low-Code and No-Code Development Platforms Market" (2024-2034)
3. MarketsandMarkets: "No-Code AI Platform Market" (2024-2029)

### Инструменты и платформы
1. JetBrains MPS: https://www.jetbrains.com/mps/
2. Eclipse Xtext: https://www.eclipse.org/Xtext/
3. Spoofax: https://www.spoofax.dev/
4. Claude Code: https://www.anthropic.com/claude-code
5. GitHub Copilot: https://github.com/features/copilot

---

**Последнее обновление:** 20 октября 2025
**Составитель:** Claude (Anthropic)
**Для:** Диссертационное исследование по теме "Модели и методы компьютерной поддержки взаимодействия эксперта и программиста в рамках отдельной предметной области"
