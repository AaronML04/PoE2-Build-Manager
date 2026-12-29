# PoE II Build Manager · 1.0

Gestor de escritorio independiente para las guías locales de Path of Exile 2. No modifica el juego ni necesita acceso a tu cuenta.

## Utilizar en Windows 11

1. Extrae **todo** el ZIP a una carpeta.
2. Si tienes Python 3 (con Tkinter, incluido en el instalador normal de Windows), ejecuta `Abrir.cmd` con doble clic. Si no, instálalo desde https://www.python.org/downloads/windows/ y marca Add Python to PATH.
3. Elige la categoría de tu personaje y pulsa Importar builds. Puedes elegir archivos .build o ZIP que los contengan.
4. Si el directorio no se detecta, utiliza Configuración para seleccionar `Documents\My Games\Path of Exile 2\BuildPlanner`. Si todavía no existe, créalo manualmente.
5. Pulsa Activar selección o Activar categoría. Dentro de PoE 2, abre el árbol de pasivas con P y selecciona la guía. Si no se refresca, vuelve a abrir el panel o reinicia el juego.

## Crear un EXE portátil

Ejecuta `Crear_EXE.cmd` en Windows. Requiere Python e Internet la primera vez para instalar PyInstaller en un entorno virtual local. Al acabar, tendrás `PoE2BuildManager.exe` en la misma carpeta. El EXE resultante no necesita Python ni Internet para las funciones del gestor. Windows puede mostrar una advertencia de SmartScreen porque no hay firma digital.

## Qué hace y qué no hace

- Conserva las builds originales en `%LOCALAPPDATA%\PoE2BuildManager\Biblioteca`.
- Activa únicamente las seleccionadas o toda la categoría. Sustituye el conjunto anterior gestionado por el programa.
- Nunca sobrescribe archivos del usuario: si el nombre existe, añade un sufijo.
- Solo desactiva copias que figuran en su registro y cuyo contenido sigue siendo idéntico. Si modificaste una copia activa, se conserva.
- El botón Eliminar mueve a `%LOCALAPPDATA%\PoE2BuildManager\Papelera`; puedes recuperarla desde allí. Renombrar o eliminar la original no cambia inmediatamente la copia activa.
- La copia de seguridad ZIP incluye las builds de todas las categorías; se puede reimportar por grupos.
- Los archivos .build se copian tal cual. No se comprueba su validez interna o compatibilidad con el parche del juego.
- No uses dos instancias del gestor a la vez. Si cambias de carpeta del juego, el programa mantiene registros separados por ruta; desactiva las anteriores si quieres limpiarlas.

## Icono

El icono original dorado y negro está incluido como `app.ico` y se aplica a la ventana y al ejecutable generado. Para actualizar una versión anterior, cierra el gestor, extrae el ZIP encima de la carpeta de la aplicación y vuelve a generar el EXE si lo usas. La biblioteca permanece en LocalAppData.

## Código y pruebas

`app.pyw`: interfaz gráfica (Tkinter).
`manager.py`: biblioteca, importación, copias, protección de archivos y persistencia.
`test_manager.py`: pruebas automatizadas. Desde la carpeta, ejecuta `python -m unittest -v`.

Versión de fuente preparada y lógica verificada en Linux. La interfaz y el empaquetado EXE requieren verificación en Windows.
