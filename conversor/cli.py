"""Interfaz de línea de comandos del conversor."""

import math
import sys
from decimal import Decimal

from .unidades import LONGITUD, PESO, TEMPERATURA, UNIDADES, ErrorConversion, convertir

USO = (
    "Uso:\n"
    "  python -m conversor <valor> <desde> <hasta>   (ejemplo: python -m conversor 100 km mi)\n"
    "  python -m conversor unidades"
)


def formatear(valor):
    """Redondea a 10 cifras significativas y escribe sin notación científica."""
    if valor == 0:
        return "0"
    return format(Decimal(f"{valor:.10g}"), "f")


def _leer_valor(texto):
    try:
        valor = float(texto)
    except ValueError:
        raise ErrorConversion(f"'{texto}' no es un número válido.") from None
    if not math.isfinite(valor):
        raise ErrorConversion(f"'{texto}' no es un número finito.")
    return valor


def _listar_unidades():
    for grupo in (TEMPERATURA, LONGITUD, PESO):
        partes = [
            f"{unidad} ({nombre})"
            for unidad, (g, nombre) in UNIDADES.items()
            if g == grupo
        ]
        print(f"{grupo}: " + ", ".join(partes))


def main(argv):
    """Ejecuta el comando con los argumentos dados y devuelve el código de salida."""
    if len(argv) == 1 and argv[0].lower() == "unidades":
        _listar_unidades()
        return 0

    if len(argv) != 3:
        print(USO, file=sys.stderr)
        return 1

    valor_texto, origen, destino = argv
    try:
        valor = _leer_valor(valor_texto)
        resultado = convertir(valor, origen, destino)
    except ErrorConversion as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"{valor_texto} {origen} = {formatear(resultado)} {destino}")
    return 0
