# Poetry Analyzer

[Русский](#описание-проекта) | [English](#project-overview)

## Описание проекта

Poetry Analyzer — исследовательский инструмент для
автоматического ритмического анализа русской поэзии.

Цель проекта — построение реальной ритмической
(и метрической) схемы без ограничения
анализа силлабо-тонической системой стихосложения.

В текущей версии реализовано автоматическое определение
лексических ударений на основе словаря и машинного
обучения с последующим построением акцентной схемы.

## Установка

Требуется Python 3.14 или выше.

### С помощью uv (рекомендуется)

```bash
uv sync
```

### С помощью pip

```bash
python -m pip install -e .
```
## Пример использования

```python
from poetry_analyzer.analyzer import PoetryAnalyzer

analyzer = PoetryAnalyzer.from_pretrained()

text = """Буря мглою небо кроет,
Вихри снежные крутя;
То, как зверь, она завоет,
То заплачет, как дитя."""

result = analyzer(text)
print(result.format())
```
Результат:

```text
Буря мглою небо кроет,               — ∪ — ∪ — ∪ — ∪
Вихри снежные крутя;                 — ∪ — ∪ ∪ ∪ —
То, как зверь, она завоет,           — — — ∪ — ∪ — ∪
То заплачет, как дитя.               — ∪ — ∪ — ∪ —
```

Обозначения: `—` — ударный слог, `∪` — безударный слог,
`?` — неопределённое ударение.

В текущей версии схема отражает лексические ударения
без учёта их ритмической реализации.


## Реализация

Проект построен на принципах объектно-ориентированного
программирования. Для определения лексических ударений
используется гибридный подход: словарный предиктор
и ансамбль логистической регрессии с полиномиальными
признаками и CatBoost. Модели учитывают позиционные,
символьные и морфологические признаки слова.

## Дальнейшее развитие

Планируется реализация метрического анализа, определения
нереализованных иктов и статистических характеристик
стихотворного текста. 

В более отдалённой перспективе рассматривается возможность расширения
анализатора для работы с поэтическими текстами на других
языках.

## Источники данных

Информация об используемом словаре и его лицензии:
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

## Project Overview

Poetry Analyzer is a research tool for automated rhythmic
analysis of Russian poetry.

The project aims to reconstruct actual rhythmic patterns
and, where applicable, metrical structures without limiting
the analysis to syllabic-accentual verse.

The current version implements automatic lexical stress
prediction using a combination of dictionary lookup and
machine learning, producing stress patterns from poetic texts.

## Installation

Python 3.14 or later is required.

### Using uv (recommended)

```bash
uv sync
```

### Using pip

```bash
python -m pip install -e .
```

## Usage Example

```python
from poetry_analyzer.analyzer import PoetryAnalyzer

analyzer = PoetryAnalyzer.from_pretrained()

text = """Буря мглою небо кроет,
Вихри снежные крутя;
То, как зверь, она завоет,
То заплачет, как дитя."""

result = analyzer(text)
print(result.format())
```

Output:

```text
Буря мглою небо кроет,               — ∪ — ∪ — ∪ — ∪
Вихри снежные крутя;                 — ∪ — ∪ ∪ ∪ —
То, как зверь, она завоет,           — — — ∪ — ∪ — ∪
То заплачет, как дитя.               — ∪ — ∪ — ∪ —
```

Symbols: `—` — stressed syllable, `∪` — unstressed syllable,
`?` — undetermined stress.

The current version represents lexical stress without
accounting for its realization in verse rhythm.

## Implementation

The project follows object-oriented programming principles.
Lexical stress prediction relies on a hybrid approach
combining a dictionary-based predictor and an ensemble
of logistic regression with polynomial features and CatBoost.

The models incorporate positional, character-level,
and morphological features of words.

## Future Development

Planned features include metrical analysis, identification
of unrealized ictuses, and statistical analysis of poetic texts.

In the longer term, support for poetry in other languages
may also be explored.

## Data Sources

Information about the stress dictionary and its license
is available in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).