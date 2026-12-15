import gzip
import random
from pymorphy3 import MorphAnalyzer

from poetry_analyzer.rhythm_scheme import extract_vowels

allvowels = "аеёиоуыэюя"
morph = MorphAnalyzer()

def char_to_index(word, position):
    index = -1
    for i, char in enumerate(word, start=1):
        if char in allvowels:
            index += 1
            if i == position:
                result = index
                return result

    return None

def vowel_feat(word):
    features = []
    vowels = extract_vowels(word)
    vowel_count = len(vowels)
    vowelidx = 0

    parse = morph.parse(word)[0]
    morph_feat = {
        f"gram_{gram}": 1
        for gram in parse.tag.grammemes
    }

    for index, char in enumerate(word):
        if char not in allvowels:
            continue

        context_feat = {}
        
        for offset, name, boundary in [
                    (-2, "prev2_char", "start"),
                    (2, "next2_char", "end")
            ]:
            pos = index + offset
        
            if 0 <= pos < len(word):
                context_feat[name] = word[pos]
        
            elif (offset == -2 and index == 1) or (offset == 2 and index == len(word) - 2):
                context_feat[name] = boundary    

        from_end = vowel_count - vowelidx - 1
        mark = {
            "vowel_index" : vowelidx,
            "vowel_indexct" : str(vowelidx),

            "from_end" : from_end,
            "from_endct" : str(from_end),
            "vowel_count" : vowel_count,
            "vowel": char,
            "prev_char": word[index - 1] if index > 0 else "start",
            "next_char": word[index + 1] if index + 1 < len(word) else "end",
            **morph_feat,
            **context_feat
            }

        features.append(mark)
        vowelidx += 1

    return features

def vowel_examples(word, stress_index):
    result = []
    features = vowel_feat(word)
    for i, mark in enumerate(features):
        if i == stress_index:
            result.append((mark, 1))
        else:
            result.append((mark, 0))

    return result


def load_data(path, sz=0.003):
    data = []
    rng = random.Random(42)

    with gzip.open(path, "rt", encoding="utf-8") as file:
        for line in file:
            if "-" not in line and rng.random() < sz:
                word, position = line.split()
                stress_index = char_to_index(word, int(position))

                if stress_index is not None:
                    data.append((word, stress_index))

    rng.shuffle(data)
    return data