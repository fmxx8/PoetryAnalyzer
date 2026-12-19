import unittest
from unittest.mock import Mock
from poetry_analyzer.stresses import DictionaryStressPredictor, FallbackStressPredictor, line_stresses



class TestDictionaryStressPredictor(unittest.TestCase):

    def setUp(self):
        self.predictor = DictionaryStressPredictor({
            "буря": 0,
            "молоко": 2,
            "принцесса": 1
        })

    def test_first_vowel_stressed(self):
        self.assertEqual(self.predictor.predict("буря"), 0)

    def test_case_insensitive(self):
        self.assertEqual(self.predictor.predict("ПРИНЦЕССА"), 1)

    def test_unknown_word(self):
        self.assertEqual(self.predictor.predict("верность"), None)

    def test_line_stresses(self):
        self.assertEqual(line_stresses("Буря молоко принцесса верность", self.predictor), [1, 0, 0, 0, 1, 0, 1, 0, None, None])

class TestFallbackStressPredictor(unittest.TestCase):

    def setUp(self):
        self.dictionary = DictionaryStressPredictor({"буря": 0})
        self.ml = Mock(return_value=2)
        self.predictor = FallbackStressPredictor(
            self.dictionary, self.ml
        )

    def test_dictionary_priority(self):
        self.assertEqual(self.predictor("буря"), 0)
        self.ml.assert_not_called()

    def test_ml_fallback(self):
        self.assertEqual(self.predictor("молоко"), 2)
        self.ml.assert_called_once_with("молоко")

    def test_undefined_stress(self):
        self.ml.return_value = None
        self.assertIsNone(self.predictor("в"))