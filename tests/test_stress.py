import unittest
from poetry_analyzer.stresses import DictionaryStressPredictor, line_stresses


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