import re
from .rhythm_scheme import LexicalScheme, extract_vowels
from .stresses import line_stresses, extract_words

class VerseLine:
    vowels = "аеёиоуыэюя"

    def __init__(self, text):
        if not isinstance(text, str):
            raise TypeError
        if not text.strip():
            raise ValueError("Текст строки не может быть пустым")

        if re.search(r"[a-zA-Z]", text):
            raise UnsupportedScriptError

        self.text = text

    def syllable_count(self):
        return sum(letter in self.vowels for letter in self.text.lower())


    def get_lexical_stresses(self, predictor):
        return line_stresses(self.text, predictor)

    def get_rhythm_scheme(self, predictor):
        return LexicalScheme(self.get_lexical_stresses(predictor))

    def get_word_syllable_counts(self):
        counts = []

        for word in extract_words(self.text):
            n = len(extract_vowels(word))
            counts.extend([n] * n)

        return tuple(counts)

        

class Poem:

    def __init__(self, text):

        if not isinstance(text, str):
                    raise TypeError("Тип данных не поддерживается")

        if not text.strip():
            raise ValueError("Текст не должен быть пустым")

        
        self.text = text
        self.stanzas = []
        current_stanza = []

        for line in text.splitlines():
            if line.strip():
                current_stanza.append(VerseLine(line))
            else:
                 if current_stanza:
                    self.stanzas.append(current_stanza)
                    current_stanza = []

        if current_stanza:
            self.stanzas.append(current_stanza)

    @property
    def lines(self):
        return [line for stanza in self.stanzas for line in stanza]

    def line_count(self):
        return len(self.lines)

    def total_syllables(self):
        return sum(line.syllable_count() for line in self.lines)
        
    def __str__(self):
        return '\n\n'.join(
            '\n'.join(line.text for line in stanza) for stanza in self.stanzas)
    
    def __len__(self):
        return len(self.lines)
    
    def __add__(self, other):
        if isinstance(other, Poem):
            return Poem('\n\n'.join([str(self), str(other)]))
        else:
            return NotImplemented
    
    def get_rhythm_schemes(self):
        return [line.get_rhythm_scheme() for line in self.lines]

class PoetryError(Exception):
    pass

class UnsupportedScriptError(PoetryError):
    pass