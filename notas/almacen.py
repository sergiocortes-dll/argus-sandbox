"""Almacenamiento de notas en un archivo JSON en UTF-8."""

from __future__ import annotations

import contextlib
import json
import os
import tempfile
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

VERSION = 1
RUTA_POR_DEFECTO = Path(__file__).resolve().parent / "notas.json"


class ErrorNotas(Exception):
    """Error esperado; la interfaz lo muestra al usuario sin traceback."""


class ArchivoDanado(ErrorNotas):
    """El archivo de notas existe pero no tiene el formato esperado."""


class TextoVacio(ErrorNotas):
    """Se intentó guardar o buscar un texto vacío."""


class NotaNoEncontrada(ErrorNotas):
    """No existe ninguna nota con el número indicado."""


@dataclass(frozen=True)
class Nota:
    numero: int
    texto: str
    fecha: str  # ISO 8601 local con hora, p. ej. "2026-12-30T10:15:00"

    @property
    def dia(self) -> str:
        return datetime.fromisoformat(self.fecha).strftime("%Y-%m-%d")


@dataclass
class _Libreta:
    siguiente: int = 1
    notas: list[Nota] = field(default_factory=list)


def agregar(ruta: Path, texto: str) -> Nota:
    """Guarda una nota nueva con el siguiente número disponible."""
    limpio = _limpiar_texto(texto, "el texto de la nota no puede estar vacío.")
    libreta = _cargar(ruta)
    nota = Nota(libreta.siguiente, limpio, datetime.now().isoformat(timespec="seconds"))
    libreta.notas.append(nota)
    libreta.siguiente += 1
    _guardar(ruta, libreta)
    return nota


def listar(ruta: Path) -> list[Nota]:
    """Devuelve todas las notas ordenadas por número."""
    return sorted(_cargar(ruta).notas, key=lambda nota: nota.numero)


def buscar(ruta: Path, texto: str) -> list[Nota]:
    """Devuelve las notas que contienen el texto, sin distinguir mayúsculas ni acentos."""
    buscado = _normalizar(_limpiar_texto(texto, "indica el texto que quieres buscar."))
    return [nota for nota in listar(ruta) if buscado in _normalizar(nota.texto)]


def borrar(ruta: Path, numero: int) -> Nota:
    """Borra la nota con ese número. El número no se vuelve a usar."""
    libreta = _cargar(ruta)
    for indice, nota in enumerate(libreta.notas):
        if nota.numero == numero:
            del libreta.notas[indice]
            _guardar(ruta, libreta)
            return nota
    raise NotaNoEncontrada(f"no existe ninguna nota con el número {numero}.")


def _limpiar_texto(texto: str, mensaje: str) -> str:
    limpio = texto.strip()
    if not limpio:
        raise TextoVacio(mensaje)
    return limpio


def _normalizar(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFKD", texto)
    sin_marcas = "".join(caracter for caracter in descompuesto if not unicodedata.combining(caracter))
    return sin_marcas.casefold()


def _cargar(ruta: Path) -> _Libreta:
    """Lee el archivo. Si no existe, la libreta está vacía."""
    try:
        with open(ruta, encoding="utf-8") as archivo:
            contenido = archivo.read()
    except FileNotFoundError:
        return _Libreta()
    except UnicodeDecodeError:
        raise _danado(ruta, "el archivo no está codificado en UTF-8") from None
    try:
        datos = json.loads(contenido)
    except json.JSONDecodeError as error:
        raise _danado(ruta, f"no es JSON válido, línea {error.lineno}") from None
    return _validar(datos, ruta)


def _validar(datos: Any, ruta: Path) -> _Libreta:
    if not isinstance(datos, dict):
        raise _danado(ruta, "la raíz del archivo no es un objeto")
    version = datos.get("version")
    if type(version) is not int or version != VERSION:
        raise _danado(ruta, f"versión de formato no soportada: {version!r}")
    siguiente = datos.get("siguiente")
    if type(siguiente) is not int or siguiente < 1:
        raise _danado(ruta, "el campo 'siguiente' no es un entero positivo")
    brutas = datos.get("notas")
    if not isinstance(brutas, list):
        raise _danado(ruta, "el campo 'notas' no es una lista")

    notas: list[Nota] = []
    numeros: set[int] = set()
    for posicion, bruta in enumerate(brutas, start=1):
        nota = _validar_nota(bruta, posicion, ruta)
        if nota.numero in numeros:
            raise _danado(ruta, f"el número de nota {nota.numero} está repetido")
        numeros.add(nota.numero)
        notas.append(nota)

    if siguiente <= max(numeros, default=0):
        raise _danado(ruta, "el campo 'siguiente' no es mayor que los números de las notas")
    return _Libreta(siguiente=siguiente, notas=notas)


def _validar_nota(bruta: Any, posicion: int, ruta: Path) -> Nota:
    if not isinstance(bruta, dict):
        raise _danado(ruta, f"la nota {posicion} no es un objeto")
    numero = bruta.get("numero")
    texto = bruta.get("texto")
    fecha = bruta.get("fecha")
    if type(numero) is not int or numero < 1:
        raise _danado(ruta, f"la nota {posicion} tiene un número no válido")
    if not isinstance(texto, str) or not texto.strip():
        raise _danado(ruta, f"la nota {numero} tiene un texto no válido")
    if not isinstance(fecha, str):
        raise _danado(ruta, f"la nota {numero} tiene una fecha no válida")
    try:
        datetime.fromisoformat(fecha)
    except ValueError:
        raise _danado(ruta, f"la nota {numero} tiene una fecha no válida") from None
    return Nota(numero=numero, texto=texto, fecha=fecha)


def _danado(ruta: Path, motivo: str) -> ArchivoDanado:
    return ArchivoDanado(
        f"el archivo de notas '{ruta}' está dañado: {motivo}. "
        "No se ha modificado; corrígelo o muévelo para empezar de nuevo."
    )


def _guardar(ruta: Path, libreta: _Libreta) -> None:
    """Escribe el archivo de forma atómica: temporal, fsync y reemplazo."""
    datos = {
        "version": VERSION,
        "siguiente": libreta.siguiente,
        "notas": [
            {"numero": nota.numero, "texto": nota.texto, "fecha": nota.fecha}
            for nota in libreta.notas
        ],
    }
    ruta.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporal = tempfile.mkstemp(dir=ruta.parent, prefix=f".{ruta.name}.", suffix=".tmp")
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as archivo:
            json.dump(datos, archivo, ensure_ascii=False, indent=2)
            archivo.write("\n")
            archivo.flush()
            os.fsync(archivo.fileno())
        os.replace(temporal, ruta)
    except BaseException:
        with contextlib.suppress(OSError):
            os.remove(temporal)
        raise
