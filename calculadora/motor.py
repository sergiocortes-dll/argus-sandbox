"""Motor de la calculadora: tokenizador, analizador y evaluador.

Las expresiones se analizan con descenso recursivo; no se usa eval ni exec.
Los números son Decimal para evitar errores de coma flotante (0.1 + 0.2 = 0.3).
Este módulo no hace entrada ni salida.
"""

import re
from decimal import MAX_PREC, Context, Decimal, DecimalException
from decimal import DivisionByZero, InvalidOperation, Overflow

# Sumas, restas, productos, negaciones y normalización son exactos.
# Sólo la división redondea, a PRECISION cifras significativas.
PRECISION = 28
_EXACTO = Context(prec=MAX_PREC)
_DIVISION = Context(prec=PRECISION)

_NUMERO = re.compile(r"[0-9]+\.?[0-9]*|\.[0-9]+")
_SIMBOLOS = "+-*/()"


class ErrorCalculadora(Exception):
    """Expresión no válida. El mensaje está en español y es apto para el usuario."""


def _mensaje_decimal(error):
    """Traduce una excepción de decimal a un mensaje en español."""
    if isinstance(error, Overflow):
        return "El resultado es demasiado grande."
    if isinstance(error, DivisionByZero):
        return "División por cero."
    if isinstance(error, InvalidOperation):
        return "Operación no válida."
    return "Error aritmético."


def _tokenizar(texto):
    """Devuelve una lista de tuplas (tipo, lexema, posición base 0)."""
    tokens = []
    i = 0
    while i < len(texto):
        c = texto[i]
        if c.isspace():
            i += 1
        elif c in _SIMBOLOS:
            tokens.append((c, c, i))
            i += 1
        else:
            coincidencia = _NUMERO.match(texto, i)
            if coincidencia is None:
                raise ErrorCalculadora(
                    f"Carácter no válido '{c}' en la posición {i + 1}."
                )
            tokens.append(("NUM", coincidencia.group(), i))
            i = coincidencia.end()
    return tokens


class _Analizador:
    """Gramática (asociatividad izquierda):

    expr   := termino (('+' | '-') termino)*
    termino := unario (('*' | '/') unario)*
    unario := '-' unario | factor
    factor := NUM | '(' expr ')'
    """

    def __init__(self, tokens):
        self._tokens = tokens
        self.pos = 0

    def _tipo_actual(self):
        if self.pos < len(self._tokens):
            return self._tokens[self.pos][0]
        return None

    def _consumir(self):
        token = self._tokens[self.pos]
        self.pos += 1
        return token

    def expr(self):
        valor = self._termino()
        while self._tipo_actual() in ("+", "-"):
            operador = self._consumir()[0]
            derecho = self._termino()
            if operador == "+":
                valor = _EXACTO.add(valor, derecho)
            else:
                valor = _EXACTO.subtract(valor, derecho)
        return valor

    def _termino(self):
        valor = self._unario()
        while self._tipo_actual() in ("*", "/"):
            operador, _, _ = self._consumir()
            derecho = self._unario()
            if operador == "*":
                valor = _EXACTO.multiply(valor, derecho)
            else:
                if derecho == 0:
                    raise ErrorCalculadora("División por cero.")
                valor = _DIVISION.divide(valor, derecho)
        return valor

    def _unario(self):
        if self._tipo_actual() == "-":
            self._consumir()
            return _EXACTO.minus(self._unario())
        return self._factor()

    def _factor(self):
        if self.pos >= len(self._tokens):
            raise ErrorCalculadora("La expresión termina antes de lo esperado.")
        tipo, lexema, posicion = self._tokens[self.pos]
        if tipo == "NUM":
            self._consumir()
            return Decimal(lexema)
        if tipo == "(":
            self._consumir()
            dentro = self.expr()
            if self._tipo_actual() != ")":
                raise ErrorCalculadora(
                    f"Falta ')' para cerrar el paréntesis de la posición {posicion + 1}."
                )
            self._consumir()
            return dentro
        raise ErrorCalculadora(
            f"Token inesperado '{lexema}' en la posición {posicion + 1}."
        )


def evaluar(texto):
    """Evalúa una expresión aritmética y devuelve un Decimal.

    Lanza ErrorCalculadora si la expresión no es válida o divide por cero.
    """
    if not texto.strip():
        raise ErrorCalculadora("La expresión está vacía.")
    try:
        tokens = _tokenizar(texto)
        analizador = _Analizador(tokens)
        valor = analizador.expr()
        if analizador.pos < len(tokens):
            _, lexema, posicion = tokens[analizador.pos]
            raise ErrorCalculadora(
                f"Token inesperado '{lexema}' en la posición {posicion + 1}."
            )
    except DecimalException as error:
        raise ErrorCalculadora(_mensaje_decimal(error)) from None
    return valor


def formatear(valor):
    """Devuelve el número en notación normal, sin ceros sobrantes ni exponente."""
    try:
        normal = _EXACTO.normalize(valor)
        texto = format(normal, "f")
    except DecimalException as error:
        raise ErrorCalculadora(_mensaje_decimal(error)) from None
    if normal == 0:
        return "0"
    return texto
