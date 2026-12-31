"""Contador de palabras: lineas, palabras, caracteres y las 5 palabras mas comunes.

Uso:
    python palabras/palabras.py <archivo>

Solo usa la biblioteca estandar.
"""

import argparse
import re
import sys
from collections import Counter

# Letras (incluye acentos y la enie), sin digitos ni guion bajo.
# Se permite un apostrofo o guion entre letras: don't, mesa-redonda.
WORD_RE = re.compile(r"[^\W\d_]+(?:['\u2019-][^\W\d_]+)*")

TOP_N = 5


def read_text(path):
    """Lee el archivo como UTF-8 y descarta el BOM si existe."""
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return handle.read()


def count_lines(text):
    """Cuenta lineas; una ultima linea sin salto de linea tambien cuenta."""
    return len(text.splitlines())


def find_words(text):
    """Devuelve las palabras tal como aparecen en el texto."""
    return WORD_RE.findall(text)


def count_words(text):
    """Cuenta las palabras del texto."""
    return len(find_words(text))


def count_chars(text):
    """Cuenta caracteres del texto decodificado, saltos de linea incluidos."""
    return len(text)


def top_words(text, n=TOP_N):
    """Devuelve hasta n pares (palabra, veces) en minusculas.

    Los empates se ordenan por primera aparicion.
    """
    counts = Counter(word.casefold() for word in find_words(text))
    return counts.most_common(n)


def format_report(text):
    """Arma el texto del reporte que imprime la herramienta."""
    lines = [
        f"Lineas: {count_lines(text)}",
        f"Palabras: {count_words(text)}",
        f"Caracteres: {count_chars(text)}",
        f"Las {TOP_N} palabras mas comunes:",
    ]
    for word, times in top_words(text):
        lines.append(f"  {times} {word}")
    return "\n".join(lines)


def main(argv=None):
    """Punto de entrada. Devuelve el codigo de salida."""
    parser = argparse.ArgumentParser(
        description="Cuenta lineas, palabras y caracteres de un archivo."
    )
    parser.add_argument("archivo", help="ruta del archivo de texto (UTF-8)")
    args = parser.parse_args(argv)

    try:
        text = read_text(args.archivo)
    except FileNotFoundError:
        print(f"error: no existe el archivo: {args.archivo}", file=sys.stderr)
        return 2
    except UnicodeDecodeError:
        print(f"error: el archivo no es UTF-8 valido: {args.archivo}", file=sys.stderr)
        return 1

    print(format_report(text))
    return 0


if __name__ == "__main__":
    sys.exit(main())
