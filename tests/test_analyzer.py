import unittest

from poetry_analyzer.analyzer import PoetryAnalyzer
from poetry_analyzer.stresses import DictionaryStressPredictor
from poetry_analyzer.rhythm_scheme import LexicalScheme
from poetry_analyzer.meter import (
    Meter,
    evaluate_poem,
    aggregate,
    detect_meter
)


class TestPoetryAnalyzer(unittest.TestCase):

    def setUp(self):
        predictor = DictionaryStressPredictor({
            "буря": 0,
            "мглою": 0,
            "небо": 0,
            "кроет": 0,
            "снова": 0,
            "тучи": 0,
            "вдали": 1,
            "дом": 0
        })

        self.analyzer = PoetryAnalyzer(predictor)

    def test_trochee_analysis(self):
        analysis = self.analyzer("Буря мглою небо кроет")

        self.assertEqual(analysis.meter, Meter.TROCHEE)
        self.assertEqual(analysis.feet, [4])

    def test_anapest_fallback(self):
        text = "\n".join(["Снова тучи вдали"] * 5)
        analysis = self.analyzer(text)

        statistics = aggregate(evaluate_poem(analysis))

        self.assertIsNone(detect_meter(statistics))
        self.assertEqual(analysis.meter, Meter.ANAPEST)

    def test_undefined_meter(self):
        analysis = self.analyzer("Дом")

        self.assertIsNone(analysis.meter)
        self.assertIsNone(analysis.feet)
        self.assertIn("Не удалось установить метр", str(analysis))

    def test_original_schemes_preserved(self):
        analysis = self.analyzer("Буря мглою небо кроет")

        analysis.format(meter=analysis.meter)

        self.assertIsInstance(analysis.line_schemes[0], LexicalScheme)

    def test_user_interface(self):
        analysis = self.analyzer("Буря мглою небо кроет")
        output = str(analysis)

        self.assertIn("TROCHEE", output)
        self.assertIn("Стопность: 4", output)
        self.assertIn("Буря мглою небо кроет", output)
        self.assertIn("— ∪ — ∪ — ∪ — ∪", output)