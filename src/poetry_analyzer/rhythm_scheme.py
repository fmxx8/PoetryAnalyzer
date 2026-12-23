import re
from abc import ABC, abstractmethod


def extract_vowels(word):
    return re.findall(r"\+?[аеёиоуыэюя]", word.lower())

def get_stresses(vowels):
    return [1 if '+' in vowel else 0 for vowel in vowels]

class Scheme(ABC):

    @abstractmethod
    def __str__(self):
        pass

class LexicalScheme(Scheme):

    def __init__(self, stresses):
        self.stresses = tuple(stresses)
        
        if any(stress not in (0, 1, None) for stress in stresses):
            raise ValueError

    def __str__(self):
        return " ".join(
            "—" if stress == 1 else "∪" if stress == 0 else "?"
            for stress in self.stresses
        )

class RhythmScheme(Scheme):

    def __init__(self, lexical_scheme, meter):
        self.lexical_scheme = lexical_scheme
        self.meter = meter
        self.symbols = self._build_scheme()

    def _build_scheme(self):
        lexical = self.lexical_scheme.stresses
        metrical = self.meter.project(len(lexical))

        stressed = [
            i for i, stress in enumerate(lexical)
            if stress == 1
        ]

        if stressed:
            last_stress = stressed[-1]
            ending = lexical[last_stress + 1:]

            if (
                metrical[last_stress] == 1
                and 1 <= len(ending) <= 2
                and all(stress == 0 for stress in ending)
            ):
                metrical = (
                    metrical[:last_stress + 1]
                    + (0,) * len(ending)
                )

        result = []

        for lex, metr in zip(lexical, metrical, strict=True):
            if lex is None:
                result.append("?")
            elif metr == 0:
                result.append("∪")
            elif lex == 1:
                result.append("—")
            else:
                result.append("×")

        return tuple(result)

    def __str__(self):
        return " ".join(self.symbols)