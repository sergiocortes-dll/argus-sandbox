import unittest

from cuenta.reparto import por_persona


class PorPersona(unittest.TestCase):
    def test_sin_propina(self):
        self.assertEqual(por_persona(100, 0, 4), 25)

    def test_sin_personas(self):
        with self.assertRaises(ValueError):
            por_persona(100, 0, 0)


if __name__ == "__main__":
    unittest.main()
