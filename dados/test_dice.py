"""Unit tests for dice.py. They use a scripted random source, so no test depends on chance."""

import contextlib
import io
import random
import unittest

try:
    from . import dice  # discovered from the repo root as package 'dados'
except ImportError:
    import dice  # run as a top-level module, e.g. -s dados


class ScriptedRandom:
    """Stands in for random.Random: randint returns the scripted values in order."""

    def __init__(self, values):
        self._values = list(values)

    def randint(self, low, high):
        value = self._values.pop(0)
        if not low <= value <= high:
            raise AssertionError(f"scripted value {value} outside {low}..{high}")
        return value


class ParseExpressionTests(unittest.TestCase):
    def test_accepts_valid_expressions(self):
        cases = {
            "d20": dice.Expression(count=1, sides=20, modifier=0),
            "2d6": dice.Expression(count=2, sides=6, modifier=0),
            "2d6+3": dice.Expression(count=2, sides=6, modifier=3),
            "4D8-1": dice.Expression(count=4, sides=8, modifier=-1),
            "  3d4  ": dice.Expression(count=3, sides=4, modifier=0),
            "100d1000": dice.Expression(count=100, sides=1000, modifier=0),
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(dice.parse_expression(text), expected)

    def test_rejects_invalid_expressions_with_message(self):
        invalid = ["2d", "d", "2d6+", "2d6 + 3", "5", "abc", "2x6", "-2d6", "2d6+3+1"]
        for text in invalid:
            with self.subTest(text=text):
                with self.assertRaises(ValueError) as ctx:
                    dice.parse_expression(text)
                self.assertIn("invalid expression", str(ctx.exception))

    def test_rejects_empty_expression(self):
        for text in ["", "   "]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError) as ctx:
                    dice.parse_expression(text)
                self.assertIn("empty", str(ctx.exception))

    def test_rejects_zero_dice(self):
        with self.assertRaises(ValueError) as ctx:
            dice.parse_expression("0d6")
        self.assertIn("number of dice must be between 1 and 100", str(ctx.exception))

    def test_rejects_too_many_dice(self):
        with self.assertRaises(ValueError) as ctx:
            dice.parse_expression("101d6")
        self.assertIn("number of dice must be between 1 and 100", str(ctx.exception))

    def test_rejects_sides_below_two(self):
        with self.assertRaises(ValueError) as ctx:
            dice.parse_expression("2d1")
        self.assertIn("number of sides must be between 2 and 1000", str(ctx.exception))

    def test_rejects_sides_above_limit(self):
        with self.assertRaises(ValueError) as ctx:
            dice.parse_expression("2d1001")
        self.assertIn("number of sides must be between 2 and 1000", str(ctx.exception))


class RollTests(unittest.TestCase):
    def test_returns_scripted_dice_and_total(self):
        expression = dice.Expression(count=3, sides=6, modifier=0)
        result = dice.roll(expression, ScriptedRandom([4, 6, 1]))
        self.assertEqual(result.dice, [4, 6, 1])
        self.assertEqual(result.total, 11)

    def test_applies_positive_modifier(self):
        expression = dice.Expression(count=2, sides=6, modifier=3)
        result = dice.roll(expression, ScriptedRandom([4, 6]))
        self.assertEqual(result.dice, [4, 6])
        self.assertEqual(result.total, 13)

    def test_applies_negative_modifier(self):
        expression = dice.Expression(count=2, sides=8, modifier=-1)
        result = dice.roll(expression, ScriptedRandom([2, 5]))
        self.assertEqual(result.dice, [2, 5])
        self.assertEqual(result.total, 6)

    def test_seeded_rng_stays_within_bounds(self):
        expression = dice.Expression(count=50, sides=6, modifier=0)
        result = dice.roll(expression, random.Random(12345))
        self.assertEqual(len(result.dice), 50)
        self.assertTrue(all(1 <= value <= 6 for value in result.dice))
        self.assertEqual(result.total, sum(result.dice))

    def test_default_rng_stays_within_bounds(self):
        # No rng argument: roll creates its own random.Random.
        expression = dice.Expression(count=20, sides=4, modifier=-2)
        result = dice.roll(expression)
        self.assertEqual(len(result.dice), 20)
        self.assertTrue(all(1 <= value <= 4 for value in result.dice))
        self.assertEqual(result.total, sum(result.dice) - 2)


class FormatResultTests(unittest.TestCase):
    def test_lines_show_expression_dice_and_total(self):
        result = dice.RollResult(dice=[4, 6], total=13)
        self.assertEqual(
            dice.format_result("2d6+3", result),
            ["2d6+3", "die 1: 4", "die 2: 6", "total: 13"],
        )


class MainTests(unittest.TestCase):
    def test_valid_argument_prints_lines_and_returns_zero(self):
        out = io.StringIO()
        err = io.StringIO()
        code = dice.main(
            ["2d6+3"],
            rng=ScriptedRandom([4, 6]),
            stdout=out,
            stderr=err,
        )
        self.assertEqual(code, 0)
        self.assertEqual(
            out.getvalue().splitlines(),
            ["2d6+3", "die 1: 4", "die 2: 6", "total: 13"],
        )
        self.assertEqual(err.getvalue(), "")

    def test_default_random_source_prints_valid_roll(self):
        # No rng is passed, so main uses the default random source. The check is
        # on structure and bounds only, never on specific values.
        out = io.StringIO()
        err = io.StringIO()
        code = dice.main(["3d6+2"], stdout=out, stderr=err)
        self.assertEqual(code, 0)
        lines = out.getvalue().splitlines()
        self.assertEqual(len(lines), 5)
        self.assertEqual(lines[0], "3d6+2")
        values = []
        for index, line in enumerate(lines[1:4], start=1):
            self.assertTrue(line.startswith(f"die {index}: "), line)
            value = int(line.split(": ", 1)[1])
            self.assertTrue(1 <= value <= 6, line)
            values.append(value)
        self.assertEqual(lines[4], f"total: {sum(values) + 2}")
        self.assertEqual(err.getvalue(), "")

    def test_invalid_argument_returns_two_and_writes_stderr(self):
        out = io.StringIO()
        err = io.StringIO()
        code = dice.main(["0d6"], rng=ScriptedRandom([]), stdout=out, stderr=err)
        self.assertEqual(code, 2)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("error: number of dice must be between 1 and 100", err.getvalue())

    def test_missing_argument_exits_with_two(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            with self.assertRaises(SystemExit) as ctx:
                dice.main([], rng=ScriptedRandom([]), stdout=io.StringIO())
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("expression", err.getvalue())


if __name__ == "__main__":
    unittest.main()
