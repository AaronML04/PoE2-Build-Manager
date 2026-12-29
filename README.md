# PoE II Build Manager

![Icono](app.ico)

Gestor de escritorio para organizar y activar los archivos `.build` de Path of Exile 2 por clase o personaje, sin modificar los archivos del juego ni borrar las builds originales.

## Funciones

- Importar archivos `.build` y ZIP.
- Organizar builds por categorías y activar una selección o toda una categoría.
- Detectar la carpeta `BuildPlanner` de Windows y proteger archivos preexistentes.
- Renombrar, mover builds a la papelera y crear copias de seguridad.
- Interfaz de escritorio oscura con icono propio.

## Uso en Windows

1. Instala Python 3 con Tkinter.
2. Descarga o clona este repositorio.
3. Ejecuta `Abrir.cmd`, o desde una terminal `python app.pyw`.
4. Importa tus builds y selecciona las que quieras activar.

Para generar un ejecutable portátil, ejecuta `Crear_EXE.cmd`. Necesita Internet para instalar PyInstaller la primera vez. Las builds se conservan en `%LOCALAPPDATA%\PoE2BuildManager`.

## Desarrollo

`app.pyw` contiene la interfaz; `manager.py`, la lógica de archivos; `test_manager.py`, las pruebas. Ejecuta `python -m unittest -v` para probar el gestor. Consulta [LEEME.md](LEEME.md) para más detalles.

Proyecto no oficial e independiente de Grinding Gear Games. No incluye archivos ni credenciales personales.
