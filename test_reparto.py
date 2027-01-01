import unittest

from cuenta.reparto import por_persona


class PorPersona(unittest.TestCase):
    def test_sin_propina(self):
        self.assertEqual(por_persona(100, 0, 4), 25)

    def test_con_propina(self):
        self.assertEqual(por_persona(100, 10, 2), 55)

    def test_con_propina_otra_proporcion(self):
        self.assertEqual(por_persona(100, 25, 4), 31.25)

    def test_total_con_decimales(self):
        self.assertEqual(por_persona(80.5, 0, 2), 40.25)

    def test_sin_personas(self):
        with self.assertRaises(ValueError):
            por_persona(100, 0, 0)


if __name__ == "__main__":
    unittest.main()
