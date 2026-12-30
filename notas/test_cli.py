"""Pruebas de los comandos y códigos de salida. Usan archivos temporales, nunca notas.json."""

import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from notas import almacen, cli

RAIZ = Path(__file__).resolve().parent.parent


class CliTest(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.ruta = Path(temporal.name) / "notas.json"
        parche = mock.patch.dict(os.environ, {"NOTAS_ARCHIVO": str(self.ruta)})
        parche.start()
        self.addCleanup(parche.stop)

    def ejecutar(self, *args):
        salida, error = io.StringIO(), io.StringIO()
        with redirect_stdout(salida), redirect_stderr(error):
            codigo = cli.main(list(args))
        return codigo, salida.getvalue(), error.getvalue()

    def test_agregar_y_listar(self):
        codigo, salida, _ = self.ejecutar("agregar", "Comprar", "pan")
        self.assertEqual(0, codigo)
        self.assertEqual("Nota 1 guardada.\n", salida)

        codigo, salida, _ = self.ejecutar("listar")
        self.assertEqual(0, codigo)
        self.assertIn("Comprar pan", salida)
        self.assertIn("   1  ", salida)

    def test_listar_vacio_no_es_error(self):
        codigo, salida, _ = self.ejecutar("listar")
        self.assertEqual(0, codigo)
        self.assertEqual("No hay notas.\n", salida)

    def test_buscar_sin_acentos(self):
        self.ejecutar("agregar", "Año", "nuevo")

        codigo, salida, _ = self.ejecutar("buscar", "ano")
        self.assertEqual(0, codigo)
        self.assertIn("Año nuevo", salida)

        codigo, salida, _ = self.ejecutar("buscar", "zzz")
        self.assertEqual(0, codigo)
        self.assertEqual("No hay notas que coincidan.\n", salida)

    def test_borrar(self):
        self.ejecutar("agregar", "algo")

        codigo, salida, _ = self.ejecutar("borrar", "1")
        self.assertEqual(0, codigo)
        self.assertEqual("Nota 1 borrada.\n", salida)
        self.assertEqual([], almacen.listar(self.ruta))

    def test_borrar_numero_desconocido(self):
        codigo, _, error = self.ejecutar("borrar", "7")
        self.assertEqual(1, codigo)
        self.assertIn("no existe ninguna nota con el número 7", error)
        self.assertNotIn("Traceback", error)

    def test_borrar_no_numerico(self):
        codigo, _, error = self.ejecutar("borrar", "abc")
        self.assertEqual(1, codigo)
        self.assertIn("Error de uso", error)
        self.assertNotIn("argument", error)
        self.assertNotIn("Traceback", error)

    def test_texto_vacio_en_agregar_y_buscar(self):
        codigo, _, error = self.ejecutar("agregar", "   ")
        self.assertEqual(1, codigo)
        self.assertIn("vacío", error)
        self.assertFalse(self.ruta.exists())

        codigo, _, error = self.ejecutar("buscar", " ")
        self.assertEqual(1, codigo)
        self.assertNotIn("Traceback", error)

    def test_agregar_sin_texto(self):
        codigo, _, error = self.ejecutar("agregar")
        self.assertEqual(1, codigo)
        self.assertIn("Error de uso", error)
        self.assertNotIn("Traceback", error)

    def test_comando_desconocido(self):
        codigo, _, error = self.ejecutar("fusionar")
        self.assertEqual(1, codigo)
        self.assertIn("comando desconocido", error)
        self.assertNotIn("Traceback", error)

    def test_sin_comando(self):
        codigo, _, error = self.ejecutar()
        self.assertEqual(1, codigo)
        self.assertNotIn("Traceback", error)

    def test_ayuda_sale_con_cero(self):
        codigo, salida, _ = self.ejecutar("-h")
        self.assertEqual(0, codigo)
        self.assertIn("agregar", salida)

    def test_archivo_danado_se_informa_y_no_se_modifica(self):
        contenido = b"{roto"
        self.ruta.write_bytes(contenido)

        for args in (("listar",), ("agregar", "x"), ("buscar", "x"), ("borrar", "1")):
            with self.subTest(comando=args[0]):
                codigo, _, error = self.ejecutar(*args)
                self.assertEqual(1, codigo)
                self.assertIn("dañado", error)
                self.assertNotIn("Traceback", error)
                self.assertEqual(contenido, self.ruta.read_bytes())

    def test_usa_NOTAS_ARCHIVO(self):
        self.ejecutar("agregar", "en otro sitio")
        self.assertTrue(self.ruta.exists())

    def test_ruta_por_defecto_esta_en_la_carpeta_del_paquete(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("NOTAS_ARCHIVO", None)
            ruta = cli.ruta_archivo()
        self.assertEqual(almacen.RUTA_POR_DEFECTO, ruta)
        self.assertEqual("notas", ruta.parent.name)
        self.assertEqual("notas.json", ruta.name)

    def test_variable_vacia_usa_ruta_por_defecto(self):
        with mock.patch.dict(os.environ, {"NOTAS_ARCHIVO": "  "}):
            self.assertEqual(almacen.RUTA_POR_DEFECTO, cli.ruta_archivo())


class ProcesoTest(unittest.TestCase):
    def test_python_m_notas_desde_la_raiz(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        entorno = os.environ.copy()
        entorno["NOTAS_ARCHIVO"] = str(Path(temporal.name) / "notas.json")

        def correr(*args):
            return subprocess.run(
                [sys.executable, "-m", "notas", *args],
                cwd=RAIZ,
                env=entorno,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=60,
            )

        resultado = correr("agregar", "año", "nuevo")
        self.assertEqual(0, resultado.returncode, resultado.stderr)

        resultado = correr("buscar", "ano")
        self.assertEqual(0, resultado.returncode, resultado.stderr)
        self.assertIn("año nuevo", resultado.stdout)

        resultado = correr("fusionar")
        self.assertEqual(1, resultado.returncode)
        self.assertNotIn("Traceback", resultado.stderr)


if __name__ == "__main__":
    unittest.main()
