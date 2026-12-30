"""Tablas de unidades y lógica de conversión."""

import math
from fractions import Fraction

TEMPERATURA = "Temperatura"
LONGITUD = "Longitud"
PESO = "Peso"

# Unidad -> (grupo, nombre en español). El orden define el orden del listado.
UNIDADES = {
    "c": (TEMPERATURA, "grados Celsius"),
    "f": (TEMPERATURA, "grados Fahrenheit"),
    "k": (TEMPERATURA, "kelvin"),
    "mm": (LONGITUD, "milímetros"),
    "cm": (LONGITUD, "centímetros"),
    "m": (LONGITUD, "metros"),
    "km": (LONGITUD, "kilómetros"),
    "in": (LONGITUD, "pulgadas"),
    "ft": (LONGITUD, "pies"),
    "mi": (LONGITUD, "millas"),
    "g": (PESO, "gramos"),
    "kg": (PESO, "kilogramos"),
    "lb": (PESO, "libras"),
    "oz": (PESO, "onzas"),
}

# Factor para pasar a la unidad base del grupo: metros para longitud, gramos para peso.
# Fraction construida desde texto decimal: la aritmética con estos factores es exacta.
FACTORES = {
    "mm": Fraction("0.001"),
    "cm": Fraction("0.01"),
    "m": Fraction(1),
    "km": Fraction(1000),
    "in": Fraction("0.0254"),
    "ft": Fraction("0.3048"),
    "mi": Fraction("1609.344"),
    "g": Fraction(1),
    "kg": Fraction(1000),
    "lb": Fraction("453.59237"),
    "oz": Fraction("28.349523125"),
}

# Cero absoluto de cada escala de temperatura, expresado en esa misma escala.
CERO_ABSOLUTO = {"c": Fraction("-273.15"), "k": Fraction(0), "f": Fraction("-459.67")}

MENSAJE_NEGATIVO = {
    LONGITUD: "la longitud no puede ser negativa.",
    PESO: "el peso no puede ser negativo.",
}


class ErrorConversion(ValueError):
    """Error de conversión. Su mensaje está en español y se muestra al usuario."""


def _exacto(valor):
    """Devuelve el número que el usuario escribió, como fracción exacta.

    ``repr`` da el decimal más corto que identifica al float, así que para un
    valor leído de texto recupera ese texto. Un float calculado por el llamador
    se convierte según su ``repr``.
    """
    return Fraction(repr(valor))


def _comprobar_cero_absoluto(valor, unidad):
    limite = CERO_ABSOLUTO[unidad]
    if _exacto(valor) < limite:
        raise ErrorConversion(
            "la temperatura no puede estar por debajo del cero absoluto "
            f"({float(limite):g} {unidad.upper()})."
        )


def _convertir_temperatura(valor, origen, destino):
    _comprobar_cero_absoluto(valor, origen)
    if origen == destino:
        return valor
    return _desde_celsius(_a_celsius(_exacto(valor), origen), destino)


def _a_celsius(valor, origen):
    if origen == "c":
        return valor
    if origen == "k":
        return valor - Fraction("273.15")
    return (valor - 32) * Fraction(5, 9)


def _desde_celsius(celsius, destino):
    if destino == "c":
        return _a_float(celsius)
    if destino == "k":
        return _a_float(celsius + Fraction("273.15"))
    return _a_float(celsius * Fraction(9, 5) + 32)


def _a_float(fraccion):
    """Redondea una vez al float más cercano. Si no cabe, devuelve infinito."""
    try:
        return float(fraccion)
    except OverflowError:
        return math.inf


def convertir(valor, origen, destino):
    """Convierte ``valor`` de la unidad ``origen`` a la unidad ``destino``.

    Los nombres de unidad no distinguen mayúsculas. Lanza ErrorConversion
    si una unidad no existe, si las unidades son de grupos distintos, si el
    valor no es finito, si una magnitud es negativa o si la temperatura está
    bajo el cero absoluto.

    La aritmética es racional sobre el decimal de ``valor`` (ver ``_exacto``),
    así que el resultado se redondea una sola vez al float más cercano.
    """
    o = origen.lower()
    d = destino.lower()

    for original, unidad in ((origen, o), (destino, d)):
        if unidad not in UNIDADES:
            raise ErrorConversion(
                f"unidad desconocida: '{original}'. "
                "Usa 'python -m conversor unidades' para ver las disponibles."
            )

    grupo = UNIDADES[o][0]
    if grupo != UNIDADES[d][0]:
        raise ErrorConversion(
            "no se puede convertir entre unidades de grupos distintos "
            f"({grupo.lower()} y {UNIDADES[d][0].lower()})."
        )

    if not math.isfinite(valor):
        raise ErrorConversion("el valor debe ser un número finito.")

    if grupo == TEMPERATURA:
        resultado = _convertir_temperatura(valor, o, d)
    else:
        if valor < 0:
            raise ErrorConversion(MENSAJE_NEGATIVO[grupo])
        resultado = _a_float(_exacto(valor) * FACTORES[o] / FACTORES[d])

    if not math.isfinite(resultado):
        raise ErrorConversion("el resultado es demasiado grande para mostrarlo.")
    return resultado
