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

- El resultado se muestra sin notación científica. El redondeo solo afecta a los decimales, nunca a la parte entera:
  - si el valor es menor que 1 o tiene hasta 10 dígitos enteros, se muestran 10 cifras significativas;
  - si tiene de 11 a 15 dígitos enteros, se muestran 15 cifras significativas (por ejemplo, `12345678901234 g kg` da `12345678901.234 kg`);
  - si tiene 16 o más dígitos enteros, no se redondea.
  - Si el redondeo cambiaría la parte entera (por ejemplo, `9.99999999999` daría `10`), se corta en lugar de redondear: `9.99999999999` se muestra como `9.999999999`.
- Los resultados de 2^53 (9007199254740992) o más se marcan con ` (aproximado)` al final. A partir de ese valor no todos los enteros se pueden representar exactamente en coma flotante, así que los dígitos mostrados podrían no ser exactos. Ejemplo: `python -m conversor 1e23 m m` → `1e23 m = 100000000000000000000000 m (aproximado)`.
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
