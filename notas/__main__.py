"""Permite ejecutar la libreta con: python -m notas <comando>."""

import sys

from .cli import main


def _preparar_consola() -> None:
    """Escribe en UTF-8 para que las tildes salgan bien en la consola de Windows."""
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8")


if __name__ == "__main__":
    _preparar_consola()
    sys.exit(main())
