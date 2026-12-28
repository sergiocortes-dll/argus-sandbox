"""Unit tests for calc.add."""

import unittest

from calc import add


class TestAdd(unittest.TestCase):
    def test_positive_numbers(self):
        self.assertEqual(add(2, 3), 5)

    def test_negative_numbers(self):
        self.assertEqual(add(-2, -3), -5)

    def test_mixed_sign_numbers(self):
        self.assertEqual(add(-2, 3), 1)

    def test_zero_with_zero(self):
        self.assertEqual(add(0, 0), 0)

    def test_zero_with_positive(self):
        self.assertEqual(add(0, 5), 5)

    def test_positive_with_zero(self):
        self.assertEqual(add(5, 0), 5)

    def test_floats(self):
        self.assertAlmostEqual(add(0.5, 0.25), 0.75)


if __name__ == "__main__":
    unittest.main()
