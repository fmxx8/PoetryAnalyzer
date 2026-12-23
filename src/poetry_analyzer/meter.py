from enum import Enum
from collections import Counter

class Meter(Enum):
    TROCHEE = (1, 0)
    IAMB = (0, 1)
    DACTYL = (1, 0, 0)
    AMPHIBRACH = (0, 1, 0)
    ANAPEST = (0, 0, 1)

    def project(self, length):
        
        return self.value * (length // len(self.value)) + self.value[:(length % len(self.value))]

def compare_schemes(lexical, metrical, syllables, anacrusis=0):

    matches = {
        "matched_stresses": 0,
        "missed_ictuses": 0,
        "extra_monosyllabic": 0,
        "extra_polysyllabic": 0,
        "matched_unstressed": 0,
        "unknown": 0,
        "ignored_initial_stresses": 0
    }

    for i, (lex_pos, metr_pos, syllable_count) in enumerate(
            zip(lexical, metrical, syllables, strict=True)
        ):
        if lex_pos == 1 and metr_pos == 1:
            matches["matched_stresses"] += 1
        elif lex_pos == 0 and metr_pos == 1:
            matches["missed_ictuses"] += 1
        elif lex_pos == 1 and metr_pos == 0 and syllable_count == 1:
            matches["extra_monosyllabic"] += 1
        elif lex_pos == 1 and metr_pos == 0 and syllable_count > 1:
                if i < anacrusis:
                    matches["ignored_initial_stresses"] += 1
                else:
                    matches["extra_polysyllabic"] += 1
        elif lex_pos == 0 and metr_pos == 0:
            matches["matched_unstressed"] += 1
        else:
            matches["unknown"] += 1

    return matches

def evaluate_line(lexical, syllables, ignore_anacrusis=False):
    result = dict()

    for meter in Meter:
        anacrusis = meter.value.index(1) if ignore_anacrusis else 0
        result[meter] = compare_schemes(lexical, meter.project(len(lexical)), syllables, anacrusis)

    return result

def evaluate_poem(analysis, ignore_anacrusis=False):
    result = []

    for line, scheme in zip(
        analysis.poem.lines,
        analysis.line_schemes,
        strict=True
    ):
        lexical = scheme.stresses
        syllables = line.get_word_syllable_counts()

        result.append(evaluate_line(lexical, syllables, ignore_anacrusis))

    return result

def aggregate(evaluation):
    result = {meter: Counter() for meter in Meter}

    for stat in evaluation:
        for meter, stats in stat.items():
            result[meter].update(stats)

    return result

def detect_meter(statistics, max_ratio=0.25):
    extra = dict()
    total_extra = 0

    for meter, stats in statistics.items():
        count = stats["extra_polysyllabic"]
        extra[meter] = count
        total_extra += count

    if total_extra == 0:
        return None

    ranked = sorted(extra, key=lambda x: extra[x]) 

    best = ranked[0]

    if extra[best] / total_extra * 3 > max_ratio:
        return None
    else:
        return best

def count_reliable_lines(evaluation):
    reliable_lines = {meter: 0 for meter in Meter}

    for stat in evaluation:

        for meter, stats in stat.items():
            if stats["extra_polysyllabic"] == 0 and stats["missed_ictuses"] == 0 and stats['matched_stresses'] > 0:
                reliable_lines[meter] += 1

    return reliable_lines

def detect_meter_fallback(evaluation, min_ratio=0.25, min_lines=5):
    if not evaluation:
        return None

    lines = count_reliable_lines(evaluation)

    fallback_meter = max(lines, key=lambda x: lines[x])
    best = lines[fallback_meter]

    if sum(1 for line in lines.values() if line == best) > 1:
        return None

    if min_ratio > best / len(evaluation):
        return None
    elif min_lines > best:
        return None
    else:
        return fallback_meter
    
def detect_poem_meter(analysis):
    evaluation = evaluate_poem(analysis)
    statistics = aggregate(evaluation)
    meter = detect_meter(statistics)

    if meter is None:
        evaluation = evaluate_poem(analysis, ignore_anacrusis=True)
        return detect_meter_fallback(evaluation)
    else:
        return meter

def count_line_feet(lexical, meter):
    metrical = meter.project(len(lexical))

    stressed = [
        i for i, stress in enumerate(lexical)
        if stress == 1
    ]

    if not stressed:
        return None

    last_stress = stressed[-1]

    if metrical[last_stress] != 1:
        return None

    return sum(metrical[:last_stress + 1])


def count_poem_feet(analysis, meter):
    if meter is None:
        return None

    return [
        count_line_feet(scheme.stresses, meter)
        for scheme in analysis.line_schemes
    ]


def format_feet(feet):
    if not feet:
        return None

    n = len(feet)

    for size in range(1, n + 1):
        if n % size == 0:
            pattern = feet[:size]

            if pattern * (n // size) == feet:
                return "-".join(
                    str(value) if value is not None else "?"
                    for value in pattern
                )
