import unittest

from poetry_analyzer.meter import (
    Meter,
    compare_schemes,
    evaluate_line,
    aggregate,
    detect_meter,
    count_reliable_lines,
    detect_meter_fallback,
    count_line_feet,
    format_feet
)


class TestMeter(unittest.TestCase):

    def test_projection(self):
        cases = {
            Meter.TROCHEE: (1, 0, 1, 0, 1, 0, 1),
            Meter.IAMB: (0, 1, 0, 1, 0, 1, 0),
            Meter.DACTYL: (1, 0, 0, 1, 0, 0, 1),
            Meter.AMPHIBRACH: (0, 1, 0, 0, 1, 0, 0),
            Meter.ANAPEST: (0, 0, 1, 0, 0, 1, 0)
        }

        for meter, expected in cases.items():
            with self.subTest(meter=meter):
                self.assertEqual(meter.project(7), expected)

    def test_empty_projection(self):
        self.assertEqual(Meter.IAMB.project(0), ())

    def test_compare_schemes(self):
        stats = compare_schemes(
            (1, 0, 1, 1, 0, None, 1),
            (1, 1, 0, 0, 0, 1, 0),
            (2, 2, 1, 2, 2, 2, 2)
        )

        self.assertEqual(stats, {
            "matched_stresses": 1,
            "missed_ictuses": 1,
            "extra_monosyllabic": 1,
            "extra_polysyllabic": 2,
            "matched_unstressed": 1,
            "unknown": 1,
            "ignored_initial_stresses": 0
        })

    def test_ignore_anacrusis(self):
        lexical = (1, 0, 1, 0, 0, 1)
        syllables = (2,) * 6

        regular = evaluate_line(lexical, syllables)
        adjusted = evaluate_line(lexical, syllables, ignore_anacrusis=True)

        self.assertEqual(regular[Meter.ANAPEST]["extra_polysyllabic"], 1)
        self.assertEqual(adjusted[Meter.ANAPEST]["extra_polysyllabic"], 0)
        self.assertEqual(adjusted[Meter.ANAPEST]["ignored_initial_stresses"], 1)

    def test_anacrusis_does_not_ignore_internal_stress(self):
        lexical = (1, 0, 1, 1, 0, 1)
        syllables = (2,) * 6

        stats = evaluate_line(lexical, syllables, ignore_anacrusis=True)

        self.assertEqual(stats[Meter.ANAPEST]["extra_polysyllabic"], 1)
        self.assertEqual(stats[Meter.ANAPEST]["ignored_initial_stresses"], 1)

    def test_aggregation(self):
        line = evaluate_line((0, 1, 0, 1), (2,) * 4)
        statistics = aggregate([line, line])

        self.assertEqual(statistics[Meter.IAMB]["matched_stresses"], 4)

    def test_detect_iamb(self):
        line = evaluate_line((0, 1, 0, 1), (2,) * 4)
        statistics = aggregate([line] * 5)

        self.assertEqual(detect_meter(statistics), Meter.IAMB)

    def test_empty_evaluation(self):
        self.assertIsNone(detect_meter(aggregate([])))
        self.assertIsNone(detect_meter_fallback([]))


class TestFallback(unittest.TestCase):

    def setUp(self):
        self.line = evaluate_line(
            (1, 0, 1, 0, 0, 1),
            (2,) * 6,
            ignore_anacrusis=True
        )

    def test_reliable_lines(self):
        counts = count_reliable_lines([self.line] * 5)

        self.assertEqual(counts[Meter.ANAPEST], 5)
        self.assertEqual(counts[Meter.TROCHEE], 0)

    def test_successful_fallback(self):
        self.assertEqual(detect_meter_fallback([self.line] * 5), Meter.ANAPEST)

    def test_insufficient_lines(self):
        self.assertIsNone(detect_meter_fallback([self.line] * 4))

    def test_insufficient_ratio(self):
        unreliable = evaluate_line((0,) * 6, (2,) * 6)
        evaluation = [self.line] * 5 + [unreliable] * 16

        self.assertIsNone(detect_meter_fallback(evaluation))

    def test_ratio_boundary(self):
        unreliable = evaluate_line((0,) * 6, (2,) * 6)
        evaluation = [self.line] * 5 + [unreliable] * 15

        self.assertEqual(detect_meter_fallback(evaluation), Meter.ANAPEST)

    def test_tied_meters(self):
        line = evaluate_line((1,), (1,))

        self.assertIsNone(detect_meter_fallback([line] * 8))


class TestFeet(unittest.TestCase):

    def test_different_clausulas(self):
        cases = (
            (0, 1, 0, 1),
            (0, 1, 0, 1, 0),
            (0, 1, 0, 1, 0, 0)
        )

        for lexical in cases:
            with self.subTest(lexical=lexical):
                self.assertEqual(count_line_feet(lexical, Meter.IAMB), 2)

    def test_pyrrhic_does_not_reduce_feet(self):
        lexical = (0, 1, 0, 0, 0, 1)

        self.assertEqual(count_line_feet(lexical, Meter.IAMB), 3)

    def test_undefined_feet(self):
        self.assertIsNone(count_line_feet((None, None), Meter.IAMB))

    def test_format_feet(self):
        cases = [
            ([4, 4, 4, 4], "4"),
            ([4, 5, 4, 5], "4-5"),
            ([4, 4, 3, 4, 4, 3], "4-4-3"),
            ([4, 6, 8, 3, 2, 10], "4-6-8-3-2-10"),
            ([4, None, 5], "4-?-5")
        ]

        for feet, expected in cases:
            with self.subTest(feet=feet):
                self.assertEqual(format_feet(feet), expected)