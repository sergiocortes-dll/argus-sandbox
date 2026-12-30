# Conversor de unidades

Herramienta de línea de comandos para convertir valores entre unidades de temperatura, longitud y peso. Usa solo la biblioteca estándar de Python.

## Uso

Ejecuta el comando desde la raíz del repositorio (la carpeta que contiene `conversor/`):

```
python -m conversor <valor> <desde> <hasta>
```

Ejemplos:

```
python -m conversor 100 km mi
python -m conversor -40 c f
python -m conversor 2.5 LB KG
```

Los nombres de unidad no distinguen mayúsculas. Los valores negativos se escriben directamente, sin sintaxis especial.

Para ver las unidades disponibles agrupadas por tipo:

```
python -m conversor unidades
```

## Unidades

| Grupo       | Unidades                                                          |
|-------------|-------------------------------------------------------------------|
| Temperatura | `c` (grados Celsius), `f` (grados Fahrenheit), `k` (kelvin)       |
| Longitud    | `mm` (milímetros), `cm` (centímetros), `m` (metros), `km` (kilómetros), `in` (pulgadas), `ft` (pies), `mi` (millas) |
| Peso        | `g` (gramos), `kg` (kilogramos), `lb` (libras), `oz` (onzas)      |

Solo se pueden convertir unidades del mismo grupo.

## Resultados y errores

- El resultado se redondea a 10 cifras significativas y se muestra sin notación científica.
- Si la conversión funciona, el programa termina con código 0.
- Si hay un error, muestra un mensaje en español en la salida de error y termina con código 1. No muestra trazas de error. Son errores:
  - unidad desconocida;
  - unidades de grupos distintos;
  - valor que no es un número finito (`nan`, `inf`) o no es un número;
  - longitud o peso negativos;
  - temperatura por debajo del cero absoluto (−273.15 °C, 0 K, −459.67 °F);
  - número de argumentos incorrecto.

## Tests

Las pruebas usan `unittest` y están en `conversor/tests/`. Ejecútalas desde la raíz del repositorio:

```
python -m unittest
```

Para ejecutar solo las pruebas de este proyecto:

```
python -m unittest conversor.tests.test_unidades conversor.tests.test_cli
```

Requisitos: Python 3 (sin dependencias externas).
