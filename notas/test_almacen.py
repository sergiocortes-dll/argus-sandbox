"""Pruebas del almacenamiento de notas. Usan archivos temporales, nunca notas.json."""

import json
import os
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

from notas import almacen


class AlmacenTest(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.carpeta = Path(temporal.name)
        self.ruta = self.carpeta / "notas.json"
        parche = mock.patch.dict(os.environ, {"NOTAS_ARCHIVO": str(self.ruta)})
        parche.start()
        self.addCleanup(parche.stop)

    def test_ida_y_vuelta(self):
        almacen.agregar(self.ruta, "primera nota")
        almacen.agregar(self.ruta, "segunda nota")

        notas = almacen.listar(self.ruta)

        self.assertEqual([1, 2], [nota.numero for nota in notas])
        self.assertEqual(["primera nota", "segunda nota"], [nota.texto for nota in notas])
        for nota in notas:
            datetime.fromisoformat(nota.fecha)

    def test_numero_no_se_reutiliza_tras_borrar(self):
        for texto in ("a", "b", "c"):
            almacen.agregar(self.ruta, texto)
        almacen.borrar(self.ruta, 3)

        nota = almacen.agregar(self.ruta, "d")
        self.assertEqual(4, nota.numero)

        almacen.borrar(self.ruta, 4)
        nota = almacen.agregar(self.ruta, "e")
        self.assertEqual(5, nota.numero)
        self.assertEqual([1, 2, 5], [n.numero for n in almacen.listar(self.ruta)])

    def test_archivo_inexistente_es_lista_vacia_y_no_se_crea(self):
        self.assertEqual([], almacen.listar(self.ruta))
        self.assertFalse(self.ruta.exists())

    def test_agregar_crea_carpetas_intermedias(self):
        ruta = self.carpeta / "sub" / "dir" / "notas.json"

        almacen.agregar(ruta, "hola")

        self.assertEqual(["hola"], [n.texto for n in almacen.listar(ruta)])

    def test_escritura_fallida_conserva_el_archivo_original(self):
        almacen.agregar(self.ruta, "original")
        antes = self.ruta.read_bytes()

        with mock.patch.object(almacen.os, "replace", side_effect=OSError("bloqueado")):
            with self.assertRaises(OSError):
                almacen.agregar(self.ruta, "nueva")

        self.assertEqual(antes, self.ruta.read_bytes())
        self.assertEqual([], [p.name for p in self.carpeta.iterdir() if p.suffix == ".tmp"])

    def test_error_al_escribir_borra_el_temporal(self):
        almacen.agregar(self.ruta, "original")
        antes = self.ruta.read_bytes()

        with mock.patch.object(almacen.json, "dump", side_effect=OSError("disco lleno")):
            with self.assertRaises(OSError):
                almacen.agregar(self.ruta, "nueva")

        self.assertEqual(antes, self.ruta.read_bytes())
        self.assertEqual([], [p.name for p in self.carpeta.iterdir() if p.suffix == ".tmp"])

    def test_archivo_danado_no_se_sobrescribe(self):
        casos = {
            "json roto": b"{no es json",
            "vacio": b"",
            "raiz no objeto": b"[]",
            "version distinta": b'{"version": 2, "siguiente": 1, "notas": []}',
            "notas no es lista": b'{"version": 1, "siguiente": 1, "notas": {}}',
            "numero repetido": json.dumps({
                "version": 1, "siguiente": 3,
                "notas": [
                    {"numero": 1, "texto": "a", "fecha": "2026-01-01T10:00:00"},
                    {"numero": 1, "texto": "b", "fecha": "2026-01-01T10:00:00"},
                ],
            }).encode(),
            "siguiente no mayor": json.dumps({
                "version": 1, "siguiente": 1,
                "notas": [{"numero": 1, "texto": "a", "fecha": "2026-01-01T10:00:00"}],
            }).encode(),
            "numero booleano": json.dumps({
                "version": 1, "siguiente": 2,
                "notas": [{"numero": True, "texto": "a", "fecha": "2026-01-01T10:00:00"}],
            }).encode(),
            "texto vacio": json.dumps({
                "version": 1, "siguiente": 2,
                "notas": [{"numero": 1, "texto": " ", "fecha": "2026-01-01T10:00:00"}],
            }).encode(),
            "fecha invalida": json.dumps({
                "version": 1, "siguiente": 2,
                "notas": [{"numero": 1, "texto": "a", "fecha": "ayer"}],
            }).encode(),
            "no utf-8": b"\xff\xfe\x00",
        }
        for nombre, contenido in casos.items():
            with self.subTest(caso=nombre):
                self.ruta.write_bytes(contenido)

                with self.assertRaises(almacen.ArchivoDanado):
                    almacen.listar(self.ruta)
                with self.assertRaises(almacen.ArchivoDanado):
                    almacen.agregar(self.ruta, "nueva")
                with self.assertRaises(almacen.ArchivoDanado):
                    almacen.borrar(self.ruta, 1)

                self.assertEqual(contenido, self.ruta.read_bytes())

    def test_texto_se_guarda_en_utf8_sin_escapar(self):
        almacen.agregar(self.ruta, "año nuevo")

        self.assertIn("año nuevo", self.ruta.read_bytes().decode("utf-8"))

    def test_buscar_ignora_mayusculas_y_acentos(self):
        almacen.agregar(self.ruta, "Año nuevo")
        almacen.agregar(self.ruta, "compra de café")
        almacen.agregar(self.ruta, "otra cosa")

        self.assertEqual([1], [n.numero for n in almacen.buscar(self.ruta, "ano")])
        self.assertEqual([2], [n.numero for n in almacen.buscar(self.ruta, "CAFE")])
        self.assertEqual([2], [n.numero for n in almacen.buscar(self.ruta, "Compra")])
        self.assertEqual([], almacen.buscar(self.ruta, "zzz"))

    def test_borrar_numero_inexistente(self):
        almacen.agregar(self.ruta, "a")
        antes = self.ruta.read_bytes()

        with self.assertRaises(almacen.NotaNoEncontrada):
            almacen.borrar(self.ruta, 99)

        self.assertEqual(antes, self.ruta.read_bytes())

    def test_texto_vacio_se_rechaza(self):
        with self.assertRaises(almacen.TextoVacio):
            almacen.agregar(self.ruta, "   ")
        with self.assertRaises(almacen.TextoVacio):
            almacen.buscar(self.ruta, "  ")
        self.assertFalse(self.ruta.exists())


if __name__ == "__main__":
    unittest.main()
