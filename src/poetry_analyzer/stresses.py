import re
import gzip
from .rhythm_scheme import extract_vowels
from .dataset import char_to_index

from abc import ABC, abstractmethod

def load_stress_dictionary(path):
    stress_dict = {}

    with gzip.open(path, "rt", encoding="utf-8") as file:
        for line in file:
            word, position = line.split()
            stress_index = char_to_index(word, int(position))
    
            if stress_index is not None:
                stress_dict[word] = stress_index

    return stress_dict

class StressPredictor(ABC):

    @abstractmethod
    def predict(self, word):
        pass

    def __call__(self, word):
        return self.predict(word)

class DictionaryStressPredictor(StressPredictor):
    def __init__(self, stress_dict):
        self.stress_dict = stress_dict

    def predict(self, word):
        return self.stress_dict.get(word.lower())

class FallbackStressPredictor(StressPredictor):
    def __init__(self, dictionary_predictor, ml_predictor):
        self.dictionary_predictor = dictionary_predictor
        self.ml_predictor = ml_predictor

    def predict(self, word):
        stress_index = self.dictionary_predictor(word)

        if stress_index is not None:
            return stress_index
        else: 
            return self.ml_predictor(word)

def extract_words(text):
     return re.findall(r"[а-яё]+(?:-[а-яё]+)*", text.lower())

def stresses_from_index(word, stress_index):
    return [1 if i == stress_index else 0 for i in range (len(extract_vowels(word)))]

def line_stresses(text, predictor):
    words = extract_words(text)
    result = []

    for word in words:
        stress_index = predictor(word)

        if stress_index is None:
            result.extend([None] * len(extract_vowels(word)))
        else:
            result.extend(stresses_from_index(word, stress_index))

    return result