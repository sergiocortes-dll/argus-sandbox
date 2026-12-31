# palabras

Contador de palabras de la línea de comandos. Usa solo la biblioteca estándar de Python.

## Uso

Desde la raíz del repositorio:

```
python palabras/palabras.py <archivo>
```

Ejemplo de salida:

```
Lineas: 2
Palabras: 3
Caracteres: 16
Las 5 palabras mas comunes:
  2 hola
  1 adios
```

La herramienta imprime:

- **Lineas:** número de líneas. Una última línea sin salto de línea también cuenta.
- **Palabras:** número de palabras.
- **Caracteres:** caracteres del texto, saltos de línea incluidos. El BOM no se cuenta.
- **Las 5 palabras más comunes:** pares `veces palabra`. Las mayúsculas se ignoran, así que `Casa` y `casa` suman juntas. Si hay empate, aparece primero la palabra que se vio antes en el texto.

## Reglas de conteo

- Una palabra es una secuencia de letras (incluye acentos y la ñ).
- `don't` (apóstrofo recto o curvo `’`) y `mesa-redonda` cuentan como una sola palabra.
- Los dígitos, los signos de puntuación y los guiones sueltos no son palabras.
- El archivo se lee como UTF-8. Si no es UTF-8 válido, la herramienta termina con código 1.

## Códigos de salida

| Código | Significado                         |
|--------|-------------------------------------|
| 0      | Éxito                               |
| 1      | El archivo no es UTF-8 válido       |
| 2      | El archivo no existe                |

## Pruebas

Desde la raíz del repositorio:

```
python -m unittest
```

Las pruebas están en `palabras/test_palabras.py`. El archivo `palabras/__init__.py` (vacío) hace que `unittest` encuentre la carpeta.

## Límites conocidos

- Un guion al final de línea (`mesa-` / `redonda`) cuenta como dos palabras.
