"""Interfaz de línea de comandos de la libreta de notas."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Sequence

from . import almacen

VARIABLE_ARCHIVO = "NOTAS_ARCHIVO"
COMANDOS = ("agregar", "listar", "buscar", "borrar")


class _Parser(argparse.ArgumentParser):
    """Parser que sale con código 1 y mensajes en español en lugar de código 2."""

    def error(self, message: str) -> None:
        self.exit(1, f"Error de uso: {_traducir(message)}\nUsa -h para ver la ayuda.\n")


def ruta_archivo() -> Path:
    """Ruta de la libreta: NOTAS_ARCHIVO si está definida; si no, notas/notas.json."""
    valor = os.environ.get(VARIABLE_ARCHIVO, "")
    if valor.strip():
        return Path(valor)
    return almacen.RUTA_POR_DEFECTO


def main(argv: Sequence[str] | None = None) -> int:
    parser = _construir_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as salida:
        return salida.code if isinstance(salida.code, int) else 1

    ruta = ruta_archivo()
    try:
        return _ejecutar(args, ruta)
    except almacen.ErrorNotas as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        motivo = error.strerror or str(error)
        print(f"Error: no se pudo acceder al archivo '{ruta}': {motivo}.", file=sys.stderr)
        return 1


def _construir_parser() -> _Parser:
    parser = _Parser(prog="python -m notas", description="Libreta de notas en la línea de comandos.")
    subcomandos = parser.add_subparsers(dest="comando", metavar="comando", required=True)

    agregar = subcomandos.add_parser("agregar", help="guarda una nota nueva")
    agregar.add_argument("texto", nargs="+", help="texto de la nota")

    subcomandos.add_parser("listar", help="muestra todas las notas")

    buscar = subcomandos.add_parser("buscar", help="busca notas sin distinguir mayúsculas ni acentos")
    buscar.add_argument("texto", nargs="+", help="texto a buscar")

    borrar = subcomandos.add_parser("borrar", help="borra una nota por su número")
    borrar.add_argument("numero", type=_numero_positivo, help="número de la nota")
    return parser


def _numero_positivo(valor: str) -> int:
    try:
        numero = int(valor)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{valor}' no es un número de nota válido") from None
    if numero < 1:
        raise argparse.ArgumentTypeError(f"'{valor}' no es un número de nota válido")
    return numero


def _ejecutar(args: argparse.Namespace, ruta: Path) -> int:
    if args.comando == "agregar":
        nota = almacen.agregar(ruta, " ".join(args.texto))
        print(f"Nota {nota.numero} guardada.")
    elif args.comando == "listar":
        _mostrar(almacen.listar(ruta), "No hay notas.")
    elif args.comando == "buscar":
        _mostrar(almacen.buscar(ruta, " ".join(args.texto)), "No hay notas que coincidan.")
    elif args.comando == "borrar":
        nota = almacen.borrar(ruta, args.numero)
        print(f"Nota {nota.numero} borrada.")
    return 0


def _mostrar(notas: list[almacen.Nota], vacio: str) -> None:
    if not notas:
        print(vacio)
        return
    for nota in notas:
        print(f"{nota.numero:>4}  {nota.dia}  {nota.texto}")


def _traducir(mensaje: str) -> str:
    if "invalid choice" in mensaje:
        return f"comando desconocido. Comandos válidos: {', '.join(COMANDOS)}."
    if "the following arguments are required" in mensaje:
        faltan = mensaje.split(":", 1)[-1].strip()
        return f"faltan argumentos: {faltan}."
    if "unrecognized arguments" in mensaje:
        return mensaje.replace("unrecognized arguments:", "argumentos no reconocidos:")
    if mensaje.startswith("argument ") and ": " in mensaje:
        return mensaje.split(": ", 1)[1]
    return mensaje
