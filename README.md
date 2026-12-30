# PoE II Build Manager · 2.2

Gestor de archivos del Build Planner de Path of Exile 2 para Windows. Su objetivo es sencillo: reunir varias builds en una biblioteca y elegir cuáles aparecen en el juego sin mover archivos manualmente.

## Uso en tres pasos

1. **Nueva build:** crea un grupo con el nombre que quieras (por ejemplo, Mercenario de granadas).
2. **Importar archivos:** importa archivos `.build` o un ZIP que los contenga, o arrástralos a la ventana. Si ya hay archivos en BuildPlanner, usa **Desde juego**.
3. **Activar build:** coloca todas sus variantes en BuildPlanner, sustituyendo las copias gestionadas de la build anterior. Para activar solo algunas variantes, selecciónalas y pulsa **Activar selección**.

Las variantes se pueden ordenar automáticamente según sus nombres y datos de progresión. Abre el árbol de pasivas del juego para escoger la guía que necesitas. **Desactivar** retira las copias que gestiona la aplicación.

## Enlaces y biblioteca

- Guarda una URL con **Añadir enlace**. **Abrir guía** abre la página en tu navegador; **Editar enlace** permite modificarla o quitarla.
- La biblioteca conserva los archivos originales. Los duplicados se omiten por contenido.
- Los archivos externos al gestor y las copias modificadas manualmente en BuildPlanner no se borran al cambiar de build.
- Puedes renombrar o eliminar builds y mover, renombrar o eliminar variantes desde el menú de acciones. Las eliminaciones van a la papelera del gestor; desactiva las copias del juego cuando corresponda.
- Las builds archivadas en versiones anteriores vuelven a mostrarse en la biblioteca, sin borrar archivos ni metadatos.

## Configuración

Permite cambiar la carpeta BuildPlanner, el color y el idioma, guardar una copia de seguridad, limpiar archivos innecesarios y desinstalar. La actualización visual se abre desde **Actualizaciones** y conserva los datos de la biblioteca.

## Instalación

Si ya tienes el gestor, utiliza **Actualizaciones** (o `Actualizar.cmd`). Para una instalación nueva, usa el instalador Windows generado por GitHub Actions en el repositorio, si tienes permiso de acceso. El instalador incluye el ejecutable; para actualizar por el método integrado de desarrollo sí se necesita Python, Git y acceso al repositorio.

Para desarrollar: instala Python 3.11+ y ejecuta `Abrir.cmd` o `python app.pyw`. `Crear_EXE.cmd` genera el ejecutable. Ejecuta `python -m unittest -q` para comprobar la lógica; la prueba gráfica se ejecuta en GitHub Actions o con `POE2_UI_TEST=1`.

## English

Create a build, import its .build files or ZIP, and select **Activate build** to switch the managed copies in BuildPlanner. Use **Activate selection** for individual variants. **Add link** saves the original guide URL and **Open guide** opens it in your browser. Existing external files and modified copies are preserved. Settings includes folder, language, accent colors, backup, cleanup and uninstall.

Aplicación independiente, no afiliada con Grinding Gear Games.
