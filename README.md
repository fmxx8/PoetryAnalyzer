# Poetry Analyzer

[Русский](#описание-проекта) | [English](#project-overview)

## Описание проекта

Poetry Analyzer — исследовательский инструмент для автоматического ритмического анализа русской поэзии.

Анализатор расставляет лексические ударения, определяет метр и стопность стихотворения и строит ритмическую схему с учётом найденного метра. Если метр не удалось определить, анализатор сохраняет возможность показать лексическую схему текста.

### Возможности

- Автоматическая расстановка ударений с помощью словаря и машинного обучения.
- Распознавание пяти силлабо-тонических метров: ямба, хорея, дактиля, амфибрахия и анапеста.
- Определение стопности отдельных строк, включая разностопные стихотворения.
- Отображение реализованных и нереализованных иктов.
- Сохранение строфической структуры стихотворения.
- Доступ к первичным схемам ударений и результатам анализа через Python API.

## Установка

Требуется Python 3.14 или выше.

Клонируйте репозиторий:

```bash
git clone https://github.com/fmxx8/PoetryAnalyzer.git
cd PoetryAnalyzer
```

Для работы необходимы файлы предобученных моделей в `models/` и словарь в `data/`.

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
print(result)
```

Результат:

```text
Метр: TROCHEE
Стопность: 4

Буря мглою небо кроет,               — ∪ — ∪ — ∪ — ∪
Вихри снежные крутя;                 — ∪ — ∪ × ∪ —
То, как зверь, она завоет,           — ∪ — ∪ — ∪ — ∪
То заплачет, как дитя.               — ∪ — ∪ — ∪ —
```

Обозначения ритмической схемы:

| Символ | Значение |
|---|---|
| `—` | Реализованный икт |
| `∪` | Метрически слабая позиция |
| `×` | Нереализованный икт |
| `?` | Неопределённое ударение |

При построении нормализованной ритмической схемы сверхсхемные ударения отображаются как слабые позиции. Исходная лексическая схема при этом сохраняется отдельно.

Если метр не определён, выводится соответствующее сообщение и лексическая схема, где `—` означает лексически ударный слог, а `∪` — безударный.

### Программный доступ к результатам

```python
result.meter                      # Meter или None
result.feet                       # Стопность каждой строки
result.line_schemes               # Исходные лексические схемы
result.format()                   # Лексическая схема стихотворения
result.format(meter=result.meter) # Схема с учётом найденного метра
```

Модель достаточно загрузить один раз и переиспользовать экземпляр анализатора для нескольких текстов.

## Реализация

### Расстановка ударений

Используется гибридный подход: словарный предиктор и резервный ансамбль логистической регрессии с полиномиальными признаками и CatBoost. Модели учитывают позиционные, символьные и морфологические признаки слова.

### Определение метра

1. Лексические схемы сравниваются с проекциями пяти метрических схем.
2. Для каждого кандидата подсчитываются реализованные ударения, пропущенные икты и сверхсхемные ударения.
3. Основной классификатор выбирает метр на основе нормализованного количества сверхсхемных ударений в многосложных словах.
4. Если основной классификатор не определил метр, включается резервный этап: сверхсхемные ударения в анакрусе игнорируются, а выбор выполняется по количеству и доле доверительных строк без пропущенных иктов и сверхсхемных ударений в многосложных словах.
5. Если уверенность недостаточна или на резервном этапе несколько метров имеют одинаковый лучший результат, анализатор возвращает `None`.

Стопность определяется отдельно для каждой строки с учётом положения последнего ударения и клаузулы. При неоднозначном результате стопность строки может остаться неопределённой.

### Архитектура

Проект построен на принципах объектно-ориентированного программирования.

| Модуль | Ответственность |
|---|---|
| `analyzer.py` | Единая точка входа и объект результата анализа |
| `verse.py` | Представление стихотворения, строф и строк, валидация текста |
| `stresses.py` | Интерфейс предикторов и словарная расстановка ударений |
| `mlstresses.py` | ML-предиктор ударений |
| `dataset.py` | Подготовка данных и признаков |
| `meter.py` | Сравнение схем, определение метра и стопности |
| `rhythm_scheme.py` | Лексические и ритмические схемы |

Предикторы имеют общий абстрактный интерфейс (`StressPredictor`), а лексические и ритмические схемы реализуют общий абстрактный класс `Scheme`. `PoetryAnalyzer` служит фасадом для анализа текста. Результаты определения метра и стопности вычисляются лениво и кэшируются в объекте результата.

## Результаты экспериментов

Классификаторы сравнивались на выборке из **543 стихотворений** корпуса [UD Russian-Poetry](https://github.com/UniversalDependencies/UD_Russian-Poetry).

| Вариант алгоритма | Правильно | Ошибок | Accuracy |
|---|---:|---:|---:|
| Исходный классификатор | 519 | 24 | 95,58% |
| Классификатор с изменённым порогом | 534 | 9 | 98,34% |
| Итоговый алгоритм с резервным этапом | 538 | 5 | **99,08%** |

Количество расхождений с исходной разметкой сократилось с 24 до 5 (на 79,2%). Итоговый результат также воспроизведён на финальной реализации анализатора.

Эти значения отражают качество на исследованной выборке, а не независимую оценку обобщающей способности: параметры разрабатывались и подбирались с использованием того же корпуса. Полноценная внешняя валидация остаётся задачей дальнейшего исследования.

Исследовательские тетрадки по подготовке данных, обучению моделей и экспериментам находятся в каталоге `notebooks/`.

## Тестирование

Для запуска модульных и интеграционных тестов:

```bash
uv run python -m unittest discover -s tests -v
```

Тесты покрывают словарную расстановку ударений, резервный предиктор, структуры стихотворения, метрические проекции, обработку анакрусы, пороги и неоднозначность классификации, стопность, клаузулы, ритмические схемы и пользовательский API. Для детерминированных проверок используются также небольшие словарные предикторы без загрузки ML-моделей.

## Ограничения и дальнейшее развитие

- Классификатор распознаёт пять классических силлабо-тонических метров. Результат `None` означает, что метр не определён, а не доказывает принадлежность текста к верлибру или иной системе стихосложения.
- Расстановка ударений может ошибаться на омографах, редких словах и контекстно зависимых ударениях.
- Короткие строки, смешанные размеры и сложные клаузулы могут приводить к неоднозначной классификации или стопности.
- Требуется независимая валидация метрического анализа и отдельная оценка качества определения стопности.

В дальнейшем планируется расширение поддержки метрических систем, улучшение контекстного определения ударений и, возможно, анализ поэзии на других языках.

## Источники данных

Информация об используемом словаре и его лицензии: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Корпус для экспериментов по определению метра: [UD Russian-Poetry](https://github.com/UniversalDependencies/UD_Russian-Poetry).

---

## Project Overview

Poetry Analyzer is a research tool for automated rhythmic analysis of Russian poetry.

The analyzer predicts lexical stress, identifies the meter and foot count, and constructs a normalized rhythmic pattern when a meter is recognized. If the meter cannot be determined, it can still display the original lexical stress pattern.

### Features

- Automatic stress prediction using a dictionary and machine learning.
- Recognition of five syllabic-accentual meters: iamb, trochee, dactyl, amphibrach, and anapest.
- Line-level foot counting, including variable-foot verse.
- Identification of realized and unrealized ictuses.
- Preservation of stanza structure.
- A Python API for access to original stress patterns and analysis results.

## Installation

Python 3.14 or later is required.

Clone the repository:

```bash
git clone https://github.com/fmxx8/PoetryAnalyzer.git
cd PoetryAnalyzer
```

The pretrained models in `models/` and the stress dictionary in `data/` are required.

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
print(result)
```

The example is analyzed as trochaic tetrameter (`TROCHEE`, 4 feet). The output uses Russian labels, preserves the verse lines, and displays the normalized rhythmic pattern.

| Symbol | Meaning |
|---|---|
| `—` | Realized ictus |
| `∪` | Metrically weak position |
| `×` | Unrealized ictus |
| `?` | Undetermined stress |

Extrametrical stresses are shown as weak positions in the normalized pattern. The original lexical stress patterns remain available separately. If no meter is recognized, the analyzer outputs a message and the lexical stress pattern instead.

### Programmatic Access

```python
result.meter                      # Meter or None
result.feet                       # Foot count for each line
result.line_schemes               # Original lexical stress patterns
result.format()                   # Lexical stress pattern
result.format(meter=result.meter) # Meter-aware rhythmic pattern
```

Load the pretrained analyzer once and reuse it for multiple texts.

## Implementation

Lexical stress prediction combines dictionary lookup with a fallback ensemble of logistic regression with polynomial features and CatBoost. The models incorporate positional, character-level, and morphological word features.

Meter detection compares lexical stress patterns against projections of the five supported meters. The primary classifier uses the normalized number of extrametrical stresses in polysyllabic words. If it cannot identify a meter, the fallback stage ignores extrametrical stresses in the anacrusis and evaluates the number and proportion of reliable lines. Low-confidence results and ties at the fallback stage return `None`.

The foot count is estimated independently for each line, taking the final stress position and verse ending into account.

The object-oriented architecture separates stress prediction, verse representation, meter detection, pattern rendering, and the public analyzer API. Abstract base classes define shared interfaces for predictors and schemes. `PoetryAnalyzer` provides a facade, and the detected meter and foot counts are lazily computed and cached in the analysis object.

## Experimental Results

The algorithms were compared on **543 poems** from [UD Russian-Poetry](https://github.com/UniversalDependencies/UD_Russian-Poetry).

| Algorithm | Correct | Errors | Accuracy |
|---|---:|---:|---:|
| Initial classifier | 519 | 24 | 95.58% |
| Classifier with revised threshold | 534 | 9 | 98.34% |
| Final classifier with fallback | 538 | 5 | **99.08%** |

The number of disagreements with the original annotations decreased from 24 to 5 (a 79.2% reduction). The final result was reproduced using the final analyzer implementation.

These are results on the investigated corpus, not an independent estimate of generalization performance: the same corpus was used to develop and tune the classifier. Independent external validation remains future work.

Research notebooks are available in `notebooks/`.

## Testing

```bash
uv run python -m unittest discover -s tests -v
```

The tests cover stress predictors, verse structures, meter projections, anacrusis handling, classification thresholds and ties, foot counts, verse endings, rhythmic patterns, and the public API.

## Limitations and Future Development

- The meter classifier supports five classical syllabic-accentual meters. A result of `None` means that no meter was identified; it does not establish that the text is free verse.
- Stress prediction may be unreliable for homographs, rare words, and context-dependent stresses.
- Short lines, mixed meters, and complex verse endings may yield ambiguous classifications or foot counts.
- Independent validation of meter detection and a separate evaluation of foot counting are needed.

Future work may include support for additional metrical systems, improved context-sensitive stress prediction, and poetry in other languages.

## Data Sources

Information about the stress dictionary and its license is available in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Meter evaluation corpus: [UD Russian-Poetry](https://github.com/UniversalDependencies/UD_Russian-Poetry).
