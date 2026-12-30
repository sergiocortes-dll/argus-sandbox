# Calculadora de línea de comandos

Calculadora sencilla escrita en Python con solo la biblioteca estándar.

Admite los operadores `+`, `-`, `*` y `/`, paréntesis, números decimales y
signo negativo unario, con la precedencia habitual (`*` y `/` antes que `+` y `-`).
Los cálculos usan `Decimal`, así que `0.1 + 0.2` da `0.3`.

## Requisitos

- Python 3.8 o superior.

## Cómo ejecutarla

Desde la raíz del repositorio:

Con una expresión como argumento:

```bash
python -m calculadora "2 + 3 * (4 - 1)"
```

Imprime `11` y termina con código 0. Use comillas para que la shell no
interprete los paréntesis ni los asteriscos.

Sin argumentos, inicia el modo interactivo:

```bash
python -m calculadora
```

```text
calc> 2 + 3 * (4 - 1)
11
calc> 1/0
Error: División por cero.
calc> salir
```

Escriba `salir` para terminar. También puede usar Ctrl+C o Ctrl+Z (Windows) seguido de Enter.

### Errores

- Una expresión no válida o una división por cero muestran un mensaje en
  español en la salida de error, sin traceback.
- En modo argumento, un error termina con código 1.
- En modo interactivo, el error se muestra y la sesión continúa.
- Si se pasan varios argumentos sin comillas, la calculadora lo indica y termina con código 1.

## Cómo ejecutar las pruebas

Desde la raíz del repositorio:

```bash
python -m unittest
```

Las pruebas están en `calculadora/tests/`:

- `test_motor.py`: el analizador y el evaluador (precedencia, decimales, errores).
- `test_cli.py`: el modo argumento, el modo interactivo y una ejecución real con `python -m calculadora`.

## Estructura

| Archivo | Función |
|---|---|
| `__main__.py` | Permite `python -m calculadora`. |
| `cli.py` | Entrada y salida: modo argumento y modo interactivo. |
| `motor.py` | Tokenizador, analizador y evaluador. No hace E/S. |
| `tests/` | Pruebas unitarias. |
