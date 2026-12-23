import unittest

from poetry_analyzer.verse import Poem, VerseLine
from poetry_analyzer.stresses import DictionaryStressPredictor
from poetry_analyzer.verse import UnsupportedScriptError

class TestPoem(unittest.TestCase):

    def test_multiple_blank_lines(self):
        poem = Poem("\nБуря мглою небо кроет,\n\n\n"
                    "Вихри снежные крутя;\n\n")

        self.assertEqual(len(poem.stanzas), 2)
        self.assertEqual([len(s) for s in poem.stanzas], [1, 1])
        self.assertEqual([verse.text for stanza in poem.stanzas for verse in stanza], ["Буря мглою небо кроет,", "Вихри снежные крутя;"])

    def test_empty_poem(self):
        for text in ("", "\n", "   "):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    Poem(text)

    def test_invalid_input(self):
        for text in (123, None, []):
            with self.subTest(text=text):
                with self.assertRaises(TypeError):
                    Poem(text)

class TestVerseLine(unittest.TestCase):

    def test_stress_scheme_consistency(self):
        predictor = DictionaryStressPredictor({
            "всё": 0,
            "по-прежнему": 1
        })

        line = VerseLine("Всё в тени по-прежнему.")
        scheme = line.get_rhythm_scheme(predictor)

        self.assertEqual(
            len(scheme.stresses), line.syllable_count()
        )

        self.assertEqual(
            scheme.stresses,
            (1, None, None, 0, 1, 0, 0)
        )

class TestPoemOperations(unittest.TestCase):

    def test_poem_addition(self):
        first = Poem("Буря мглою небо кроет")
        second = Poem("Вихри снежные крутя")

        result = first + second

        self.assertIsInstance(result, Poem)
        self.assertEqual(len(result), 2)
        self.assertEqual(len(result.stanzas), 2)

    def test_unsupported_script(self):
        with self.assertRaises(UnsupportedScriptError):
            VerseLine("Hello world")