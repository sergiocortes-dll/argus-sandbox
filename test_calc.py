import unittest

from calc import multiply


class TestMultiply(unittest.TestCase):
    def test_positive_integers(self):
        self.assertEqual(multiply(2, 3), 6)

    def test_zero_on_left(self):
        self.assertEqual(multiply(0, 5), 0)

    def test_zero_on_right(self):
        self.assertEqual(multiply(5, 0), 0)

    def test_negative_times_positive(self):
        self.assertEqual(multiply(-2, 3), -6)

    def test_negative_times_negative(self):
        self.assertEqual(multiply(-2, -3), 6)

    def test_identity(self):
        self.assertEqual(multiply(7, 1), 7)

    def test_floats(self):
        self.assertAlmostEqual(multiply(1.5, 2), 3.0)

    def test_large_integers_do_not_overflow(self):
        self.assertEqual(multiply(10**20, 10**20), 10**40)


if __name__ == "__main__":
    unittest.main()
