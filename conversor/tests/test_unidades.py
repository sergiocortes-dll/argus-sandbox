import unittest

from conversor.unidades import ErrorConversion, convertir


class ConvertirTest(unittest.TestCase):
    def assertConvierte(self, valor, origen, destino, esperado):
        self.assertAlmostEqual(convertir(valor, origen, destino), esperado, places=9)

    def test_temperatura(self):
        self.assertConvierte(-40, "c", "f", -40)
        self.assertConvierte(100, "c", "f", 212)
        self.assertConvierte(212, "f", "c", 100)
        self.assertConvierte(0, "c", "k", 273.15)
        self.assertConvierte(273.15, "k", "c", 0)
        self.assertConvierte(0, "k", "f", -459.67)

    def test_longitud(self):
        self.assertConvierte(1, "mi", "km", 1.609344)
        self.assertConvierte(1, "in", "mm", 25.4)
        self.assertConvierte(1, "ft", "in", 12)
        self.assertConvierte(1, "km", "m", 1000)
        self.assertConvierte(100, "cm", "m", 1)
        self.assertConvierte(1, "mm", "cm", 0.1)

    def test_peso(self):
        self.assertConvierte(1, "lb", "g", 453.59237)
        self.assertConvierte(1, "kg", "g", 1000)
        self.assertConvierte(1, "lb", "oz", 16)
        self.assertConvierte(1, "oz", "g", 28.349523125)

    def test_unidades_ignoran_mayusculas(self):
        self.assertConvierte(1, "KM", "m", 1000)
        self.assertConvierte(1, "Km", "M", 1000)
        self.assertConvierte(100, "C", "F", 212)

    def test_valores_negativos_de_temperatura(self):
        self.assertConvierte(-40, "c", "f", -40)

    def test_cero_absoluto_limite_permitido(self):
        self.assertConvierte(-273.15, "c", "k", 0)
        self.assertConvierte(0, "k", "c", -273.15)
        convertir(-459.67, "f", "c")

    def test_cero_absoluto_por_debajo_rechazado(self):
        with self.assertRaises(ErrorConversion):
            convertir(-273.16, "c", "f")
        with self.assertRaises(ErrorConversion):
            convertir(-0.001, "k", "c")
        with self.assertRaises(ErrorConversion):
            convertir(-459.68, "f", "k")

    def test_magnitudes_negativas_rechazadas(self):
        with self.assertRaises(ErrorConversion):
            convertir(-1, "m", "km")
        with self.assertRaises(ErrorConversion):
            convertir(-0.5, "kg", "g")

    def test_cero_en_longitud_y_peso_permitido(self):
        self.assertConvierte(0, "km", "mi", 0)
        self.assertConvierte(0, "lb", "kg", 0)

    def test_grupos_distintos_rechazados(self):
        with self.assertRaises(ErrorConversion):
            convertir(1, "km", "kg")
        with self.assertRaises(ErrorConversion):
            convertir(1, "c", "m")

    def test_unidad_desconocida_rechazada(self):
        with self.assertRaises(ErrorConversion):
            convertir(1, "xx", "m")

    def test_valores_no_finitos_rechazados(self):
        for valor in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ErrorConversion):
                convertir(valor, "m", "km")

    def test_resultado_desbordado_rechazado(self):
        with self.assertRaises(ErrorConversion):
            convertir(1e308, "km", "mm")

    def test_resultados_exactos_sin_ruido_de_punto_flotante(self):
        self.assertEqual(convertir(290, "mm", "cm"), 29.0)
        self.assertEqual(convertir(1000, "m", "km"), 1.0)
        self.assertEqual(convertir(2.54, "cm", "in"), 1.0)
        self.assertEqual(convertir(100, "c", "f"), 212.0)
        self.assertEqual(convertir(-459.67, "f", "k"), 0.0)

    def test_mensajes_en_espanol(self):
        with self.assertRaisesRegex(ErrorConversion, "cero absoluto"):
            convertir(-300, "c", "k")
        with self.assertRaisesRegex(ErrorConversion, "longitud no puede ser negativa"):
            convertir(-1, "m", "m")
        with self.assertRaisesRegex(ErrorConversion, "peso no puede ser negativo"):
            convertir(-1, "g", "g")
        with self.assertRaisesRegex(ErrorConversion, "grupos"):
            convertir(1, "km", "kg")
        with self.assertRaisesRegex(ErrorConversion, "desconocida"):
            convertir(1, "xx", "m")
        with self.assertRaisesRegex(ErrorConversion, "finito"):
            convertir(float("nan"), "m", "m")


if __name__ == "__main__":
    unittest.main()
