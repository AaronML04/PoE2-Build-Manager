# PoE II Build Manager · 1.1

Gestor de escritorio independiente para organizar y activar archivos `.build` de Path of Exile 2.

## Novedades de la versión 1.1

- Categorías y subcategorías anidadas, con opción de renombrar y mover a la papelera.
- Mover builds entre carpetas y detectar contenido idéntico mediante SHA-256.
- Importación asistida de archivos existentes en BuildPlanner, con selección y respaldo opcional antes de retirarlos.
- Evita crear duplicados al activar builds; conserva los archivos externos.
- Indicadores de builds activas y externas; botón Actualizar.
- Compatibilidad con la biblioteca y configuración de la versión 1.0.

## Uso en Windows

1. Instala Python 3 con Tkinter.
2. Descarga o clona el repositorio. Para probar la versión 1.1, usa la rama `develop`.
3. Ejecuta `python app.pyw` desde una terminal (o `Abrir.cmd` si no existe un ejecutable anterior).
4. Importa tus builds y selecciona las que quieras activar.

Para generar un ejecutable portátil, ejecuta `Crear_EXE.cmd` con Internet la primera vez. Si actualizas desde la V1.0, cierra el ejecutable antiguo y vuelve a generarlo; la biblioteca permanece en `%LOCALAPPDATA%\PoE2BuildManager`.

## Desarrollo

`app.pyw`: interfaz. `manager.py`: lógica de archivos. `test_manager.py`: pruebas. Ejecuta `python -m unittest -v`.
Consulta [LEEME.md](LEEME.md) para más detalles.

Proyecto no oficial e independiente de Grinding Gear Games. No incluye archivos ni credenciales personales.
