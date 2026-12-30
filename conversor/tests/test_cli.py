import contextlib
import io
import os
import subprocess
import sys
import unittest
from pathlib import Path

from conversor.cli import formatear, main
from conversor.unidades import UNIDADES

# conversor/tests/test_cli.py -> raíz del repositorio
RAIZ = Path(__file__).resolve().parents[2]


def ejecutar(*argumentos):
    salida, error = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(error):
        codigo = main(list(argumentos))
    return codigo, salida.getvalue(), error.getvalue()


def ejecutar_proceso(*argumentos):
    entorno = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    return subprocess.run(
        [sys.executable, "-m", "conversor", *argumentos],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=entorno,
    )


class FormatearTest(unittest.TestCase):
    def test_sin_ruido_de_punto_flotante(self):
        self.assertEqual(formatear(0.1 + 0.2), "0.3")

    def test_cero_negativo_se_muestra_como_cero(self):
        self.assertEqual(formatear(-0.0), "0")

    def test_sin_notacion_cientifica(self):
        self.assertEqual(formatear(1e20), "100000000000000000000")
        self.assertEqual(formatear(1 * 0.001 / 1609.344), "0.0000006213711922")

    def test_diez_cifras_significativas(self):
        self.assertEqual(formatear(100 * 1000 / 1609.344), "62.13711922")

    def test_enteros_sin_decimales(self):
        self.assertEqual(formatear(-40.0), "-40")
        self.assertEqual(formatear(212.0), "212")

    def test_parte_entera_grande_no_se_pierde(self):
        self.assertEqual(formatear(123456789012), "123456789012")

    def test_once_a_quince_cifras_conservan_decimales(self):
        self.assertEqual(formatear(12345678901.234), "12345678901.234")

    def test_acarreo_no_cambia_la_parte_entera(self):
        self.assertEqual(formatear(9.99999999999), "9.999999999")
        self.assertEqual(formatear(1234567890.99999), "1234567890")
        self.assertEqual(formatear(12345678901.99999), "12345678901.9999")

    def test_mas_de_quince_cifras_se_escriben_con_repr(self):
        self.assertEqual(formatear(float(123456789012345678)), "123456789012345680")


class MainTest(unittest.TestCase):
    def test_conversion_correcta(self):
        codigo, salida, error = ejecutar("100", "km", "mi")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "100 km = 62.13711922 mi\n")
        self.assertEqual(error, "")

    def test_negativo_sin_sintaxis_especial(self):
        codigo, salida, _ = ejecutar("-40", "c", "f")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "-40 c = -40 f\n")

    def test_notacion_cientifica_sin_error(self):
        codigo, salida, _ = ejecutar("1e3", "g", "kg")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "1e3 g = 1 kg\n")

    def test_parte_entera_grande_conserva_sus_digitos(self):
        codigo, salida, _ = ejecutar("123456789012", "mm", "mm")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "123456789012 mm = 123456789012 mm\n")

    def test_decimales_de_resultado_grande(self):
        codigo, salida, _ = ejecutar("12345678901234", "g", "kg")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "12345678901234 g = 12345678901.234 kg\n")

    def test_resultado_pequeno_no_cambia(self):
        codigo, salida, _ = ejecutar("1", "mm", "mi")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "1 mm = 0.0000006213711922 mi\n")

    def test_resultado_inexacto_se_marca_como_aproximado(self):
        codigo, salida, _ = ejecutar("1e23", "m", "m")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "1e23 m = 100000000000000000000000 m (aproximado)\n")

    def test_resultado_en_el_limite_exacto_no_se_marca(self):
        codigo, salida, _ = ejecutar("9007199254740991", "m", "m")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "9007199254740991 m = 9007199254740991 m\n")

    def test_resultado_desde_el_limite_exacto_se_marca(self):
        codigo, salida, _ = ejecutar("9007199254740992", "m", "m")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "9007199254740992 m = 9007199254740992 m (aproximado)\n")

    def test_mm_a_cm_sin_ruido_de_punto_flotante(self):
        codigo, salida, _ = ejecutar("290", "mm", "cm")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "290 mm = 29 cm\n")

    def test_cm_a_pulgadas_exacto(self):
        codigo, salida, _ = ejecutar("2.54", "cm", "in")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "2.54 cm = 1 in\n")

    def test_kg_a_libras_diez_cifras(self):
        codigo, salida, _ = ejecutar("1", "kg", "lb")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "1 kg = 2.204622622 lb\n")

    def test_unidades_sin_distinguir_mayusculas(self):
        codigo, salida, _ = ejecutar("1", "KM", "Km")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "1 KM = 1 Km\n")

    def test_negativo_en_longitud_da_error_sin_traceback(self):
        codigo, salida, error = ejecutar("-1", "m", "km")
        self.assertEqual(codigo, 1)
        self.assertEqual(salida, "")
        self.assertIn("no puede ser negativa", error)
        self.assertNotIn("Traceback", error)

    def test_negativo_en_peso_da_error(self):
        codigo, _, error = ejecutar("-2", "kg", "lb")
        self.assertEqual(codigo, 1)
        self.assertIn("no puede ser negativo", error)

    def test_cero_absoluto_limite_permitido_en_cli(self):
        codigo, salida, _ = ejecutar("-273.15", "c", "k")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "-273.15 c = 0 k\n")

    def test_cero_absoluto_sin_ruido_de_punto_flotante(self):
        codigo, salida, _ = ejecutar("-459.67", "f", "k")
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "-459.67 f = 0 k\n")

    def test_cero_absoluto_por_debajo_da_error(self):
        for valor, origen in (("-273.16", "c"), ("-0.1", "k"), ("-459.68", "f")):
            with self.subTest(origen=origen):
                codigo, _, error = ejecutar(valor, origen, "c")
                self.assertEqual(codigo, 1)
                self.assertIn("cero absoluto", error)
                self.assertNotIn("Traceback", error)

    def test_grupos_distintos_dan_error(self):
        codigo, _, error = ejecutar("1", "km", "kg")
        self.assertEqual(codigo, 1)
        self.assertIn("no se puede convertir", error)

    def test_unidad_desconocida_da_error(self):
        codigo, _, error = ejecutar("1", "parsecs", "m")
        self.assertEqual(codigo, 1)
        self.assertIn("unidad desconocida", error)
        self.assertNotIn("Traceback", error)

    def test_valor_no_numerico_da_error(self):
        codigo, _, error = ejecutar("abc", "m", "km")
        self.assertEqual(codigo, 1)
        self.assertIn("no es un número válido", error)

    def test_nan_y_inf_dan_error(self):
        for valor in ("nan", "inf", "-inf", "1e400"):
            with self.subTest(valor=valor):
                codigo, _, error = ejecutar(valor, "m", "km")
                self.assertEqual(codigo, 1)
                self.assertIn("finito", error)
                self.assertNotIn("Traceback", error)

    def test_numero_de_argumentos_incorrecto(self):
        for argumentos in ((), ("1",), ("1", "m"), ("1", "m", "km", "extra")):
            with self.subTest(argumentos=argumentos):
                codigo, salida, error = ejecutar(*argumentos)
                self.assertEqual(codigo, 1)
                self.assertEqual(salida, "")
                self.assertIn("Uso", error)

    def test_unidades_lista_los_catorce_con_su_grupo(self):
        codigo, salida, _ = ejecutar("unidades")
        self.assertEqual(codigo, 0)
        lineas = salida.splitlines()
        self.assertEqual(len(lineas), 3)
        self.assertTrue(lineas[0].startswith("Temperatura: "))
        self.assertTrue(lineas[1].startswith("Longitud: "))
        self.assertTrue(lineas[2].startswith("Peso: "))
        for unidad, (_, nombre) in UNIDADES.items():
            self.assertIn(f"{unidad} ({nombre})", salida)
        self.assertEqual(len(UNIDADES), 14)


class SubprocesoTest(unittest.TestCase):
    def test_conversion_desde_la_raiz(self):
        resultado = ejecutar_proceso("100", "km", "mi")
        self.assertEqual(resultado.returncode, 0)
        self.assertEqual(resultado.stdout, "100 km = 62.13711922 mi\n")
        self.assertNotIn("Traceback", resultado.stderr)

    def test_parte_entera_grande_desde_la_raiz(self):
        resultado = ejecutar_proceso("123456789012", "mm", "mm")
        self.assertEqual(resultado.returncode, 0)
        self.assertEqual(resultado.stdout, "123456789012 mm = 123456789012 mm\n")

    def test_decimales_de_resultado_grande_desde_la_raiz(self):
        resultado = ejecutar_proceso("12345678901234", "g", "kg")
        self.assertEqual(resultado.returncode, 0)
        self.assertEqual(resultado.stdout, "12345678901234 g = 12345678901.234 kg\n")

    def test_negativo_desde_la_raiz(self):
        resultado = ejecutar_proceso("-40", "c", "f")
        self.assertEqual(resultado.returncode, 0)
        self.assertEqual(resultado.stdout, "-40 c = -40 f\n")

    def test_error_sale_con_codigo_1_sin_traceback(self):
        resultado = ejecutar_proceso("-5", "m", "km")
        self.assertEqual(resultado.returncode, 1)
        self.assertIn("no puede ser negativa", resultado.stderr)
        self.assertNotIn("Traceback", resultado.stderr)

    def test_unidades_desde_la_raiz(self):
        resultado = ejecutar_proceso("unidades")
        self.assertEqual(resultado.returncode, 0)
        self.assertIn("Longitud:", resultado.stdout)


if __name__ == "__main__":
    unittest.main()
