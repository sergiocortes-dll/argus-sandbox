"""Interfaz de línea de comandos: modo de argumento y modo interactivo.

Toda la entrada y salida está aquí; el motor no hace E/S.
"""

import sys

from calculadora.motor import ErrorCalculadora, evaluar, formatear

PROMPT = "calc> "
COMANDO_SALIR = "salir"


def _calcular(texto):
    """Devuelve el resultado en texto, o lanza ErrorCalculadora."""
    try:
        return formatear(evaluar(texto))
    except RecursionError:
        raise ErrorCalculadora("la expresión tiene demasiados paréntesis anidados.")


def _modo_argumento(expresion):
    try:
        resultado = _calcular(expresion)
    except ErrorCalculadora as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(resultado)
    return 0


def _modo_interactivo():
    print("Calculadora. Escriba una expresión, o 'salir' para terminar.")
    while True:
        try:
            linea = input(PROMPT)
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        texto = linea.strip()
        if not texto:
            continue
        if texto.lower() == COMANDO_SALIR:
            return 0
        try:
            print(_calcular(texto))
        except ErrorCalculadora as error:
            print(f"Error: {error}", file=sys.stderr)


def main(argv):
    """Punto de entrada. argv es sys.argv (argv[0] es el nombre del programa)."""
    argumentos = argv[1:]
    if not argumentos:
        return _modo_interactivo()
    if len(argumentos) > 1:
        print(
            "Error: pase la expresión entre comillas, por ejemplo: "
            "python -m calculadora \"2 + 3\".",
            file=sys.stderr,
        )
        return 1
    return _modo_argumento(argumentos[0])
