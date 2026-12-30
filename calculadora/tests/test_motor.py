import unittest
from decimal import Decimal

from calculadora.motor import ErrorCalculadora, evaluar, formatear


def calcular(texto):
    return formatear(evaluar(texto))


class PrecedenciaTest(unittest.TestCase):
    def test_multiplicacion_antes_que_suma(self):
        self.assertEqual(calcular("2+3*4"), "14")

    def test_parentesis_cambian_precedencia(self):
        self.assertEqual(calcular("2 + 3 * (4 - 1)"), "11")

    def test_asociatividad_izquierda_resta(self):
        self.assertEqual(calcular("10-4-3"), "3")

    def test_asociatividad_izquierda_division(self):
        self.assertEqual(calcular("8/4/2"), "1")

    def test_parentesis_anidados(self):
        self.assertEqual(calcular("((1+2))*3"), "9")


class MenosUnarioTest(unittest.TestCase):
    def test_negativo_al_inicio(self):
        self.assertEqual(calcular("-3+5"), "2")

    def test_negativo_tras_operador(self):
        self.assertEqual(calcular("2*-3"), "-6")

    def test_doble_negativo(self):
        self.assertEqual(calcular("--3"), "3")

    def test_negativo_de_parentesis(self):
        self.assertEqual(calcular("-(2+3)"), "-5")

    def test_cero_negativo_imprime_cero(self):
        self.assertEqual(calcular("-0"), "0")


class DecimalesTest(unittest.TestCase):
    def test_suma_decimal_exacta(self):
        self.assertEqual(calcular("0.1+0.2"), "0.3")

    def test_decimal_sin_cero_inicial(self):
        self.assertEqual(calcular(".5*4"), "2")

    def test_decimal_sin_digitos_finales(self):
        self.assertEqual(calcular("3."), "3")

    def test_decimal_con_digitos(self):
        self.assertEqual(calcular("3.5"), "3.5")


class DivisionTest(unittest.TestCase):
    def test_fraccion_exacta(self):
        self.assertEqual(calcular("1/4"), "0.25")

    def test_periodico_tiene_28_cifras(self):
        self.assertEqual(calcular("1/3"), "0." + "3" * 28)


GRANDE = "12345678901234567890123456789"
OTRO_GRANDE = "98765432109876543210987654321"


class ExactitudTest(unittest.TestCase):
    """Sólo la división redondea; el resto de operaciones es exacto."""

    def test_numero_con_mas_de_28_cifras_no_se_redondea(self):
        self.assertEqual(calcular(GRANDE), GRANDE)

    def test_suma_con_mas_de_28_cifras_es_exacta(self):
        self.assertEqual(calcular(GRANDE + "+1"), "12345678901234567890123456790")

    def test_resta_con_decimales_largos_es_exacta(self):
        self.assertEqual(
            calcular(GRANDE + "-0.000000000000000000000000000001"),
            "12345678901234567890123456788.999999999999999999999999999999",
        )

    def test_producto_con_mas_de_28_cifras_es_exacto(self):
        esperado = str(int(GRANDE) * int(OTRO_GRANDE))
        self.assertEqual(calcular(GRANDE + "*" + OTRO_GRANDE), esperado)

    def test_negativo_de_numero_grande_es_exacto(self):
        self.assertEqual(calcular("-" + GRANDE), "-" + GRANDE)


class DesbordamientoTest(unittest.TestCase):
    def test_resultado_enorme_es_error_en_espanol(self):
        un_millon_de_ceros = "1" + "0" * 600000
        with self.assertRaises(ErrorCalculadora) as contexto:
            evaluar(un_millon_de_ceros + "*" + un_millon_de_ceros)
        self.assertIn("demasiado grande", str(contexto.exception))


class NormalizacionTest(unittest.TestCase):
    def test_division_exacta_sin_decimales(self):
        self.assertEqual(calcular("10/2"), "5")

    def test_sin_ceros_sobrantes(self):
        self.assertEqual(calcular("100/1000"), "0.1")

    def test_sin_notacion_exponencial(self):
        self.assertEqual(calcular("10*10"), "100")

    def test_valor_devuelto_es_decimal(self):
        self.assertIsInstance(evaluar("1+1"), Decimal)


class ErroresTest(unittest.TestCase):
    def assertErrorCon(self, expresion, fragmento):
        with self.assertRaises(ErrorCalculadora) as contexto:
            evaluar(expresion)
        self.assertIn(fragmento, str(contexto.exception))

    def test_division_por_cero(self):
        self.assertErrorCon("1/0", "División por cero")

    def test_division_por_cero_decimal(self):
        self.assertErrorCon("1/0.0", "División por cero")

    def test_parentesis_sin_cerrar(self):
        self.assertErrorCon("(2+3", "Falta ')'")

    def test_parentesis_sobrante(self):
        self.assertErrorCon("2+3)", "Token inesperado ')'")

    def test_operador_al_final(self):
        self.assertErrorCon("2+", "termina antes de lo esperado")

    def test_operador_al_inicio(self):
        self.assertErrorCon("*2", "Token inesperado '*'")

    def test_entrada_vacia(self):
        self.assertErrorCon("", "vacía")

    def test_entrada_solo_espacios(self):
        self.assertErrorCon("   ", "vacía")

    def test_sin_multiplicacion_implicita(self):
        self.assertErrorCon("2 3", "Token inesperado '3'")

    def test_letras_no_permitidas(self):
        self.assertErrorCon("abc", "Carácter no válido 'a'")

    def test_llamada_a_import_rechazada(self):
        self.assertErrorCon("__import__('os')", "Carácter no válido '_'")

    def test_potencia_no_soportada(self):
        self.assertErrorCon("2^3", "Carácter no válido '^'")

    def test_modulo_no_soportado(self):
        self.assertErrorCon("2%3", "Carácter no válido '%'")


if __name__ == "__main__":
    unittest.main()
