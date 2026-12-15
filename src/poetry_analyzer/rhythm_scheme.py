import re

def extract_vowels(word):
    return re.findall(r"\+?[аеёиоуыэюя]", word.lower())

def get_stresses(vowels):
    return [1 if '+' in vowel else 0 for vowel in vowels]

class RhythmScheme:

    def __init__(self, stresses):
        if any(stress not in (0, 1, None) for stress in stresses):
            raise ValueError

        self.stresses = tuple(stresses)

    def __str__(self):
        return " ".join(
            "—" if stress == 1 else "∪" if stress == 0 else "?"
            for stress in self.stresses
        )