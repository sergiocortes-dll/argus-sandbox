"""Interfaz de línea de comandos del conversor."""

import math
import sys
from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal

from .unidades import LONGITUD, PESO, TEMPERATURA, UNIDADES, ErrorConversion, convertir

USO = (
    "Uso:\n"
    "  python -m conversor <valor> <desde> <hasta>   (ejemplo: python -m conversor 100 km mi)\n"
    "  python -m conversor unidades"
)

# Por encima de 2**53 no todos los enteros son floats exactos; esos resultados se marcan.
LIMITE_EXACTO = 2**53


def formatear(valor):
    """Escribe el valor sin notación científica, redondeando solo los decimales.

    Parte de repr(valor), el número más corto que identifica al float. Con hasta
    10 dígitos enteros (o valores menores que 1) conserva 10 cifras significativas;
    con 11 a 15 dígitos enteros, 15. Con 16 o más no redondea.
    """
    if valor == 0:
        return "0"
    exacto = Decimal(repr(valor))
    enteros = 0 if abs(valor) < 1 else exacto.adjusted() + 1
    if enteros >= 16:
        return format(exacto.normalize(), "f")
    cifras = 15 if enteros > 10 else 10
    return format(_redondear(exacto, cifras), "f")


def _redondear(exacto, cifras):
    """Redondea a las cifras significativas dadas sin cambiar la parte entera."""
    unidad = Decimal(1).scaleb(exacto.adjusted() - cifras + 1)
    redondeado = exacto.quantize(unidad, rounding=ROUND_HALF_UP)
    entera = exacto.to_integral_value(rounding=ROUND_DOWN)
    if redondeado.to_integral_value(rounding=ROUND_DOWN) != entera:
        redondeado = exacto.quantize(unidad, rounding=ROUND_DOWN)
    return redondeado.normalize()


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

    marca = " (aproximado)" if abs(resultado) >= LIMITE_EXACTO else ""
    print(f"{valor_texto} {origen} = {formatear(resultado)} {destino}{marca}")
    return 0
