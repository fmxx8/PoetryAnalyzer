import unittest

from poetry_analyzer.rhythm_scheme import Scheme, LexicalScheme, RhythmScheme
from poetry_analyzer.meter import Meter


class TestLexicalScheme(unittest.TestCase):

    def test_string_representation(self):
        scheme = LexicalScheme((1, 0, None))

        self.assertEqual(str(scheme), "— ∪ ?")

    def test_invalid_stress_value(self):
        with self.assertRaises(ValueError):
            LexicalScheme((1, 2, 0))


class TestRhythmScheme(unittest.TestCase):

    def test_remove_extra_stress(self):
        lexical = LexicalScheme((1, 0, 1, 0, 0, 1))
        rhythm = RhythmScheme(lexical, Meter.ANAPEST)

        self.assertEqual(str(rhythm), "∪ ∪ — ∪ ∪ —")

    def test_missed_ictus(self):
        lexical = LexicalScheme((0, 1, 0, 0, 0, 1))
        rhythm = RhythmScheme(lexical, Meter.IAMB)

        self.assertEqual(str(rhythm), "∪ — ∪ × ∪ —")

    def test_unknown_stress(self):
        lexical = LexicalScheme((None, 1))
        rhythm = RhythmScheme(lexical, Meter.IAMB)

        self.assertEqual(str(rhythm), "? —")

    def test_dactylic_clausula(self):
        lexical = LexicalScheme((0, 1, 0, 1, 0, 0))
        rhythm = RhythmScheme(lexical, Meter.IAMB)

        self.assertEqual(str(rhythm), "∪ — ∪ — ∪ ∪")

    def test_lexical_scheme_is_preserved(self):
        lexical = LexicalScheme((1, 0, 1))
        RhythmScheme(lexical, Meter.ANAPEST)

        self.assertEqual(lexical.stresses, (1, 0, 1))

    def test_common_base_class(self):
        lexical = LexicalScheme((0, 1))
        rhythm = RhythmScheme(lexical, Meter.IAMB)

        self.assertIsInstance(lexical, Scheme)
        self.assertIsInstance(rhythm, Scheme)