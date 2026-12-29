# PoE II Build Manager · 2.1

## V2.1 — Grimforge

- Nueva interfaz de fantasía oscura: tonos carbón y bronce, ilustración original integrada sin descargas, navegación lateral, biblioteca independiente, portada y acciones principales visibles.
- Variantes en tarjetas horizontales y lista, panel de progreso adaptativo (se oculta al reducir la ventana), estado real de activación y avisos de formato visibles.
- Guía rápida integrada en Herramientas, en la navegación y en la biblioteca vacía: siete tutoriales breves en español e inglés, con navegación y accesos a las funciones.
- Se mantienen los datos, formatos de perfil, preferencias, integraciones y actualizador de V2.0. No se incluyen builds de ejemplo en la biblioteca del usuario.
- Las pruebas de interfaz se ejecutan en GitHub Actions (o con POE2_UI_TEST=1); las actualizaciones normales no abren ventanas de prueba.

## Versión 2.0 — Biblioteca y asistente de juego

- Orden por progresión: actos, niveles explícitos, endgame y nombres naturales. No se inventan los niveles de cada acto.
- Comparación de dos variantes por habilidades, soportes, equipo y pasivas; avisos estructurales de formato antes de activar (no garantizan compatibilidad con el parche del juego).
- Archivo de builds sin borrarlas ni desactivarlas; restauración desde el filtro Archivo.
- Asistente con nivel manual, lista de habilidades, soportes y equipo de la guía, objetivos marcables y progreso persistente por variante. Modo compacto siempre visible opcional. No lee la memoria ni el inventario del juego.
- Exportar/importar un perfil ZIP con sus archivos, ficha, portada, notas, favoritos, enlaces y objetivos; crea una build nueva sin sobrescribir. Exporta los archivos propios del perfil elegido, no sus subcarpetas. La copia de seguridad global sigue disponible.
- Herramientas de guías: búsqueda de Mobalytics/Maxroll, enlace de guía, revisión manual del parche, importación de enlaces HTTPS directos .build/.zip y comprobación del hash remoto sin sustituir archivos. Las páginas de guía se abren en el navegador para usar la exportación oficial; no se usa una API no documentada. Path of Building: abrir el programa, copiar el código/enlace e importar su exportación al Build Planner. También se ofrece acceso a las suscripciones oficiales.
- Instalador opcional para Windows por usuario (Inno Setup 6), sin permisos de administrador, con accesos directos y desinstalador nativo. Puede generarse desde Herramientas si se dispone de ISCC.exe, o mediante el flujo de compilación de GitHub Actions.
- Actualizador visual existente: mantiene la biblioteca e instala archivos en la carpeta actual, sin otro ZIP.

Validación: 66 pruebas automatizadas superadas. La interfaz, el juego y la instalación real deben revisarse en Windows.

## Novedades 1.4.2 — Interfaz y actualizador visual

- Diseño oscuro renovado: cabecera compacta, biblioteca lateral enmarcada, ficha principal con franja de acento y progreso visible, tarjetas con estados diferenciados, selección y acceso directo a la ficha.
- Diálogos propios rediseñados, con encabezado, zonas de contenido, botones consistentes y confirmaciones destructivas diferenciadas. Configuración desplazable y acciones de cierre/desinstalación siempre visibles. Los selectores nativos de archivo y carpeta siguen siendo de Windows.
- El botón Actualizar app inicia una **ventana de actualización independiente**, sin consola CMD visible. Muestra las cinco fases reales de preparación, descarga, pruebas, compilación e instalación. El indicador se mueve durante cada fase; no inventa un porcentaje de descarga o compilación.
- Los comandos se ejecutan sin consola y sus mensajes quedan en **Ver detalles**. Si hay un error, se muestra el diagnóstico y se conserva la biblioteca; se mantiene la instalación por etapas y restauración previa ante fallos de reemplazo. La ventana se cierra y abre el gestor tras una actualización exitosa.
- La primera actualización desde 1.4.1 (o anterior) todavía utiliza el actualizador anterior con consola. A partir de 1.4.2 las actualizaciones iniciadas dentro de la app son visuales. Actualizar.cmd continúa disponible como respaldo manual y mantiene su consola.
- Si Python o Git necesitan autenticación o instalación, pueden aparecer sus propios diálogos del sistema. Se conserva la configuración y las builds, incluida la desinstalación de 1.4.1.



## Novedad 1.4.1 — Desinstalación completa

- **Configuración → Desinstalar y borrar datos** solicita confirmar y escribir DESINSTALAR (UNINSTALL en inglés). El proceso se ejecuta en una consola aparte después de cerrar el EXE.
- Borra los archivos identificados del gestor y su carpeta dedicada %LOCALAPPDATA%\PoE2BuildManager, incluida la biblioteca, notas, portadas, configuración, papelera, respaldos internos y progreso. Retira también las copias de BuildPlanner registradas por el gestor cuyo contenido no ha cambiado.
- No borra el juego, otros archivos personales de la carpeta de instalación, builds externas o modificadas, ni ZIP exportados manualmente. Nunca elimina carpetas enlazadas; si detecta un problema lo indica y conserva los archivos afectados.
- Requiere el EXE instalado junto a manager.py y Python disponible (los mismos requisitos de actualización). No elimina Python, Git ni el repositorio de GitHub.
- Esta acción es irreversible para los datos internos; utiliza la copia de seguridad antes si quieres conservarlos.



## Novedades 1.4 — Personalización y almacenamiento

- Barra de progreso en la ficha principal y en **Mi progreso**; las etapas siguen siendo manuales.
- Portada PNG personalizada desde **Detalles → Mi progreso**. Máximo 1 MB y 2048 × 2048; se conserva en config.json, junto con el resto de datos personales, sin crear carpetas de imágenes.
- Emblemas originales de categorías para habilidades y soportes. Se eligen según los identificadores del archivo y no son los iconos oficiales del juego.
- Historial de las últimas 30 builds activadas y orden **Último uso**. La ficha muestra la última activación registrada.
- Cuatro temas de acento: dorado, esmeralda, violeta y carmesí, desde **Configuración**.
- **Configuración → Almacenamiento → Limpiar archivos innecesarios** elimina los artefactos de compilación identificados y, tras confirmar, únicamente las copias .build de Papelera/Respaldo BuildPlanner que siguen existiendo en la biblioteca con los mismos bytes.
- El EXE limpia automáticamente artefactos antiguos identificados al arrancar: .buildenv de PyInstaller, build/PoE2BuildManager, .spec generado, .pyc del gestor, un EXE duplicado idéntico en dist y temporales de compilación/actualización propios de más de 24 horas. No borra otras carpetas TEMP ni carpetas enlazadas.
- Crear_EXE.cmd ahora usa un entorno de compilación desechable bajo TEMP, incluido el entorno virtual y los caches de pip/PyInstaller. Conserva el EXE anterior hasta que el nuevo se haya construido.
- Conserva PoE2BuildManager.exe, los archivos de código y scripts de actualización, app.ico y .installed-revision. Los datos reales permanecen en %LOCALAPPDATA%\PoE2BuildManager. No se eliminan configuraciones, builds únicas, ZIP de respaldo de usuario, instantáneas de Restablecimientos ni carpetas de recuperación de actualizaciones incompletas.
- La limpieza completa se ejecuta en tu Windows cuando abres la V1.4 y pulsas el botón de almacenamiento, no desde GitHub.



## Novedades 1.3.1 — Actualizaciones integradas

- Al abrir la app en Windows, se comprueba en segundo plano si cambia la revisión de la rama `develop` del repositorio privado. No se descargan ni instalan cambios sin confirmación.
- Si hay una revisión nueva, aparece **Actualizar app** en dorado. Pulsa y confirma: la aplicación se cierra, descarga el código, ejecuta las pruebas, construye el EXE en una carpeta temporal e instala los archivos. Si todo va bien, intenta abrir el EXE actualizado.
- El botón **Actualizaciones** permite comprobar manualmente. Se necesita conexión, Git for Windows, Python y la sesión de GitHub con acceso a AaronML04/PoE2-Build-Manager. Conserva los archivos de instalación (incluido manager.py).
- La revisión se registra solamente al terminar una instalación correcta. Si falla el reemplazo de archivos, se intenta restaurar la copia anterior. No se modifica la biblioteca ni la configuración de usuario.
- Si la consulta no puede autenticarse, utiliza `Actualizar.cmd` como respaldo. Para pasar de la 1.3 a la 1.3.1, ejecútalo una última vez; no hace falta descargar otro ZIP.



## Novedades 1.3

- Pulsa **Detalles** o haz doble clic en un archivo para consultar su ficha. El selector permite cambiar de variante.
- Lectura JSON del formato .build V1: nombre, autor, descripción, clase/ascendencia (si constan), habilidades, soportes, pasivas, equipo y niveles explícitos. Los identificadores internos se muestran tal cual; no se calculan DPS ni estadísticas. Los archivos incompatibles siguen pudiendo gestionarse.
- En **Mi progreso**, añade notas, etiquetas separadas por comas, icono personalizado y marca las etapas Acto 1–4, Preparar endgame y Endgame. El progreso es manual.
- Pega el enlace de una guía de Mobalytics, Maxroll u otra web. El botón **Abrir guía** abre el navegador; si el archivo declara un enlace web, se detecta automáticamente. El enlace manual tiene prioridad. No se descargan builds ni se consultan webs automáticamente.
- Ordena por nombre, fecha de modificación de la carpeta/archivos o etapas completadas. Busca también por etiquetas.
- Las preferencias personales se guardan en config.json, separadas de los .build originales. El ZIP de respaldo incluye _manager_metadata.json (respaldo de notas, etiquetas, iconos, enlaces, progreso y favoritos; su restauración es manual).
- Compatible con la biblioteca existente; no necesitas reinstalar ni eliminar tus builds.



Gestor de escritorio independiente para organizar y activar archivos `.build` de Path of Exile 2.

## Novedades visuales 1.2.1

- Estado inicial centrado y sin controles deshabilitados innecesarios. Los filtros y las acciones se muestran cuando hay contenido.
- Diálogos personalizados oscuros para crear, renombrar, confirmar y notificar, con vista previa del icono al introducir el nombre. Los selectores de archivo y carpeta siguen siendo de Windows.
- Acciones de archivos agrupadas, contador de selección y barras de desplazamiento discretas que se ocultan cuando no hacen falta.
- Tamaño inicial ajustado a la pantalla; la barra inferior se reserva antes de mostrar la zona de trabajo.


- Diseño negro y dorado, iconos originales integrados que se eligen según el nombre de la build, biblioteca lateral plegable.
- Vista de tarjetas y lista, con selección de varios archivos. En tarjetas, pulsa cada una para marcarla; en lista, usa Ctrl o Mayús.
- Busca builds y archivos por nombre, sin distinguir acentos ni mayúsculas. Filtra por favoritos o estado activo, externo e inactivo.
- Marca una build con la estrella: los favoritos se conservan al reiniciar y al renombrar. La vista y el idioma (Español/English) también se guardan.
- Activar build activa todos los archivos de la build elegida, incluso si hay un filtro visual; Activar selección actúa solo sobre los seleccionados.
- Arrastra archivos .build y ZIP sobre la zona de archivos. Se importan en la build seleccionada, sin activación automática. Para ejecutar desde código fuente con esta función, instala `python -m pip install tkinterdnd2`. El script Crear_EXE instala y empaqueta esa dependencia. Si no está disponible, los botones de importación siguen funcionando.
- El idioma se aplica a la interfaz y los diálogos principales; algunos errores técnicos del sistema pueden aparecer en castellano.

## Funciones anteriores

- Biblioteca vacía al instalar; un botón Crear build y nombres personalizados.
- Renombrado y eliminación de builds, conservando las subcarpetas de instalaciones anteriores.
- Migración que quita solo las categorías predeterminadas vacías; conserva las personalizadas y las que contienen archivos.
- Mover builds entre carpetas y detectar contenido idéntico mediante SHA-256.
- Importación asistida de archivos existentes en BuildPlanner, con selección y respaldo opcional antes de retirarlos.
- Evita crear duplicados al activar builds; conserva los archivos externos.
- Indicadores de builds activas y externas; botón Actualizar.
- Compatibilidad con la biblioteca y configuración de la versión 1.0.

## Actualizar sin ZIP

Guarda `Actualizar.cmd` junto a la aplicación. Ciérrala y ejecuta el script para descargar el código de la rama develop, probarlo y regenerar el EXE. Necesitas Git for Windows, Python, Internet y acceso al repositorio privado AaronML04. No se toca la biblioteca. Ejecuta `Restablecer.cmd` para vaciar la biblioteca con respaldo; permite retirar los .build externos del juego tras confirmación.

## Uso en Windows

1. Instala Python 3 con Tkinter.
2. Descarga o clona el repositorio. Para probar la versión 1.1, usa la rama `develop`.
3. Ejecuta `python app.pyw` desde una terminal (o `Abrir.cmd` si no existe un ejecutable anterior).
4. Pulsa Crear build, ponle un nombre e importa sus archivos. Selecciona después los que quieras activar.

Para generar un ejecutable portátil, ejecuta `Crear_EXE.cmd` con Internet la primera vez. Si actualizas desde la V1.0, cierra el ejecutable antiguo y vuelve a generarlo; la biblioteca permanece en `%LOCALAPPDATA%\PoE2BuildManager`.

## Desarrollo

`app.pyw`: interfaz. `manager.py`: lógica de archivos. `test_manager.py`: pruebas. Ejecuta `python -m unittest -v`.
Consulta [LEEME.md](LEEME.md) para más detalles.

Proyecto no oficial e independiente de Grinding Gear Games. No incluye archivos ni credenciales personales.
