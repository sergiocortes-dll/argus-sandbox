# Notas

Libreta de notas para la línea de comandos. Usa solo la biblioteca estándar de Python.

## Requisitos

- Python 3.9 o superior.

## Uso

Ejecuta los comandos desde la raíz del repositorio:

```
python -m notas agregar "Comprar pan y leche"
python -m notas listar
python -m notas buscar "ano"
python -m notas borrar 1
```

| Comando | Qué hace |
|---|---|
| `agregar "texto"` | Guarda una nota nueva. Las palabras se unen con espacios. |
| `listar` | Muestra todas las notas con su número y fecha. |
| `buscar "texto"` | Muestra las notas que contienen el texto. Ignora mayúsculas y acentos: `ano` encuentra `Año`. |
| `borrar <número>` | Borra la nota con ese número. |

Cada nota tiene un número que no se reutiliza, ni siquiera después de borrarla.

Los errores se muestran en español, sin traceback, y el programa termina con código 1. Esto incluye texto vacío, número inexistente, comando desconocido y archivo dañado.

## Archivo de notas

Las notas se guardan en `notas/notas.json`, en UTF-8. Git ignora ese archivo.

Para usar otro archivo, define la variable de entorno `NOTAS_ARCHIVO`:

```
set NOTAS_ARCHIVO=C:\datos\mis_notas.json      (Windows, cmd)
$env:NOTAS_ARCHIVO = "C:\datos\mis_notas.json" (Windows, PowerShell)
NOTAS_ARCHIVO=/home/yo/mis_notas.json python -m notas listar   (Linux, macOS)
```

- Si el archivo no existe, se trata como una libreta vacía y se crea al guardar la primera nota.
- Cada escritura usa un archivo temporal y luego lo reemplaza. Si la escritura se interrumpe, las notas anteriores se conservan.
- Si el archivo está dañado, los comandos lo indican y no lo modifican. Corrígelo o muévelo para empezar de nuevo.
- Dos procesos que escriben a la vez pueden perder una nota. La libreta no usa bloqueos.

## Pruebas

Desde la raíz del repositorio:

```
python -m unittest
```

Las pruebas usan archivos temporales y nunca tocan `notas/notas.json`.
