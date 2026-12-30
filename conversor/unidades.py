"""Tablas de unidades y lógica de conversión."""

import math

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
FACTORES = {
    "mm": 0.001,
    "cm": 0.01,
    "m": 1.0,
    "km": 1000.0,
    "in": 0.0254,
    "ft": 0.3048,
    "mi": 1609.344,
    "g": 1.0,
    "kg": 1000.0,
    "lb": 453.59237,
    "oz": 28.349523125,
}

# Cero absoluto de cada escala de temperatura, expresado en esa misma escala.
CERO_ABSOLUTO = {"c": -273.15, "k": 0.0, "f": -459.67}

MENSAJE_NEGATIVO = {
    LONGITUD: "la longitud no puede ser negativa.",
    PESO: "el peso no puede ser negativo.",
}


class ErrorConversion(ValueError):
    """Error de conversión. Su mensaje está en español y se muestra al usuario."""


def _comprobar_cero_absoluto(valor, unidad):
    limite = CERO_ABSOLUTO[unidad]
    if valor < limite:
        raise ErrorConversion(
            "la temperatura no puede estar por debajo del cero absoluto "
            f"({limite:g} {unidad.upper()})."
        )


def _convertir_temperatura(valor, origen, destino):
    _comprobar_cero_absoluto(valor, origen)
    if origen == destino:
        return valor
    # Redondeo a 9 decimales: quita el ruido de punto flotante de las sumas
    # de 273.15 y 32 (por ejemplo, -459.67 F -> K daría -5.7e-14).
    return round(_desde_celsius(_a_celsius(valor, origen), destino), 9)


def _a_celsius(valor, origen):
    if origen == "c":
        return valor
    if origen == "k":
        return valor - 273.15
    return (valor - 32) * 5 / 9


def _desde_celsius(celsius, destino):
    if destino == "c":
        return celsius
    if destino == "k":
        return celsius + 273.15
    return celsius * 9 / 5 + 32


def convertir(valor, origen, destino):
    """Convierte ``valor`` de la unidad ``origen`` a la unidad ``destino``.

    Los nombres de unidad no distinguen mayúsculas. Lanza ErrorConversion
    si una unidad no existe, si las unidades son de grupos distintos, si el
    valor no es finito, si una magnitud es negativa o si la temperatura está
    bajo el cero absoluto.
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
        resultado = valor * FACTORES[o] / FACTORES[d]

    if not math.isfinite(resultado):
        raise ErrorConversion("el resultado es demasiado grande para mostrarlo.")
    return resultado
