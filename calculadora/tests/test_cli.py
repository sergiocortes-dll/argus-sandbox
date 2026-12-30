import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from calculadora.cli import main

RAIZ = Path(__file__).resolve().parents[2]


def ejecutar(argumentos, entradas=None):
    """Llama a main capturando stdout y stderr. entradas simula input()."""
    salida = io.StringIO()
    error = io.StringIO()
    with redirect_stdout(salida), redirect_stderr(error):
        if entradas is None:
            codigo = main(["calculadora", *argumentos])
        else:
            with patch("builtins.input", side_effect=entradas):
                codigo = main(["calculadora", *argumentos])
    return codigo, salida.getvalue(), error.getvalue()


class ModoArgumentoTest(unittest.TestCase):
    def test_expresion_valida_imprime_resultado(self):
        codigo, salida, error = ejecutar(["2 + 3 * (4 - 1)"])
        self.assertEqual(codigo, 0)
        self.assertEqual(salida, "11\n")
        self.assertEqual(error, "")

    def test_expresion_invalida_devuelve_1(self):
        codigo, salida, error = ejecutar(["2+"])
        self.assertEqual(codigo, 1)
        self.assertEqual(salida, "")
        self.assertIn("Error:", error)
        self.assertNotIn("Traceback", error)

    def test_division_por_cero_devuelve_1(self):
        codigo, salida, error = ejecutar(["1/0"])
        self.assertEqual(codigo, 1)
        self.assertEqual(salida, "")
        self.assertIn("División por cero", error)
        self.assertNotIn("Traceback", error)

    def test_varios_argumentos_devuelve_1(self):
        codigo, salida, error = ejecutar(["2", "+", "3"])
        self.assertEqual(codigo, 1)
        self.assertEqual(salida, "")
        self.assertIn("entre comillas", error)

    def test_resultado_enorme_devuelve_1_sin_traceback(self):
        expresion = "1" + "0" * 600000 + "*1" + "0" * 600000
        codigo, salida, error = ejecutar([expresion])
        self.assertEqual(codigo, 1)
        self.assertEqual(salida, "")
        self.assertIn("demasiado grande", error)
        self.assertNotIn("Traceback", error)

    def test_parentesis_muy_anidados_no_muestra_traceback(self):
        expresion = "(" * 100000 + "1" + ")" * 100000
        codigo, salida, error = ejecutar([expresion])
        self.assertEqual(codigo, 1)
        self.assertIn("paréntesis anidados", error)
        self.assertNotIn("Traceback", error)


class ModoInteractivoTest(unittest.TestCase):
    def test_sesion_con_errores_y_salir(self):
        codigo, salida, error = ejecutar([], entradas=["1+1", "1/0", "", "salir"])
        self.assertEqual(codigo, 0)
        self.assertIn("2", salida.splitlines())
        self.assertIn("División por cero", error)
        self.assertNotIn("Traceback", error)

    def test_salir_ignora_mayusculas_y_espacios(self):
        codigo, salida, error = ejecutar([], entradas=["  SALIR  "])
        self.assertEqual(codigo, 0)

    def test_fin_de_entrada_termina_sin_error(self):
        codigo, salida, error = ejecutar([], entradas=["2*2", EOFError])
        self.assertEqual(codigo, 0)
        self.assertIn("4", salida.splitlines())
        self.assertNotIn("Traceback", error)

    def test_ctrl_c_termina_sin_error(self):
        codigo, salida, error = ejecutar([], entradas=[KeyboardInterrupt])
        self.assertEqual(codigo, 0)
        self.assertNotIn("Traceback", error)


class EjecucionComoModuloTest(unittest.TestCase):
    def test_python_m_calculadora(self):
        resultado = subprocess.run(
            [sys.executable, "-m", "calculadora", "2 + 3 * (4 - 1)"],
            cwd=RAIZ,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(resultado.stdout.strip(), "11")
        self.assertEqual(resultado.returncode, 0)
        self.assertNotIn("Traceback", resultado.stderr)


if __name__ == "__main__":
    unittest.main()
