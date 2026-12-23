from pathlib import Path
from functools import cached_property

from poetry_analyzer.verse import Poem
from poetry_analyzer.stresses import load_stress_dictionary, DictionaryStressPredictor, FallbackStressPredictor
from poetry_analyzer.mlstresses import MLStressPredictor
from poetry_analyzer.rhythm_scheme import RhythmScheme
from poetry_analyzer.meter import detect_poem_meter, count_poem_feet, format_feet

class PoetryAnalyzer:
    def __init__(self, predictor):
        self.predictor = predictor

    def __call__(self, text):
        poem = Poem(text)

        schemes = [
            [line.get_rhythm_scheme(self.predictor) for line in stanza]
            for stanza in poem.stanzas
            ]

        return PoetryAnalysis(poem, schemes)

    @classmethod
    def from_pretrained(cls):
        project_root = Path(__file__).resolve().parents[2]
        dict_path = project_root / "data" / "ru-stress-dict.gz"
        models_dir = project_root / "models"
        stress_dict = load_stress_dictionary(dict_path)

        dictionary = DictionaryStressPredictor(stress_dict)
        ml = MLStressPredictor(models_dir)

        predictor = FallbackStressPredictor(dictionary, ml)

        return cls(predictor)

class PoetryAnalysis:
    def __init__(self, poem, schemes):
        self.poem = poem
        self.schemes = schemes

    @property
    def line_schemes(self):
        return [line_scheme for schemes in self.schemes for line_scheme in schemes]

    @cached_property
    def meter(self):
        return detect_poem_meter(self)

    @cached_property
    def feet(self):
        return count_poem_feet(self, self.meter)

    def format(self, show_text=True, meter=None):
        stanza_output = []

        for stanza, schemes in zip(self.poem.stanzas, self.schemes):
            verse_output = []

            for verse, scheme in zip(stanza, schemes):
                if meter is not None:
                    scheme = RhythmScheme(scheme, meter)
                if show_text:
                    verse_output.append(f"{verse.text:<35} {scheme}")
                else:
                    verse_output.append(str(scheme))

            stanza_output.append('\n'.join(verse_output))

        return '\n\n'.join(stanza_output)

    def __str__(self):
        if self.meter is None:
            header = "Не удалось установить метр\nЛексическая схема:"
        else:
            header = f"Метр: {self.meter.name}\nСтопность: {format_feet(self.feet)}"

        return header + '\n\n' + self.format(meter=self.meter)