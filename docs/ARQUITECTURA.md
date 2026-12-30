# Guía de desarrollo y arquitectura — v2.2

[English](ARCHITECTURE.md) | **Español** | [README del proyecto](../LEEME.md)

Esta guía describe la implementación real de la versión 2.2. Está pensada para que un desarrollador nuevo pueda entender el proyecto y contribuir; no todas las funciones auxiliares constituyen una API pública estable.

## 1. Objetivo y tecnologías

PoE II Build Manager es una aplicación de escritorio para Windows escrita en Python. Organiza los archivos del BuildPlanner del juego y permite cambiar entre builds sin copiar archivos manualmente. No calcula el daño de personajes, automatiza el juego ni accede a su memoria. Tampoco necesita una cuenta ni un servidor de base de datos. Los enlaces de guías se abren en el navegador del usuario.

- **Python 3.11+**: lógica, operaciones de archivos, JSON, ZIP, SHA-256, procesos y pruebas.
- **Tkinter / ttk**: interfaz de escritorio. La dependencia opcional `tkinterdnd2` permite arrastrar archivos; el selector de archivos funciona sin ella.
- **PyInstaller**: empaqueta la aplicación en un EXE autónomo sin consola.
- **Inno Setup 6**: genera el instalador de Windows por usuario.
- **GitHub Actions**: ejecuta pruebas, compila y publica versiones.

## 2. Estructura del repositorio

| Archivo | Responsabilidad |
| --- | --- |
| [app.pyw](../app.pyw) | Punto de entrada, clase `App(tk.Tk)`, interfaz, diálogos, eventos, idiomas, temas, enlaces y coordinación de tareas. |
| [manager.py](../manager.py) | Clase `Manager`: biblioteca, configuración, importación, activación, metadatos y respaldos. Fuera de la clase contiene funciones de actualización, limpieza, desinstalación e instalador. |
| [test_manager.py](../test_manager.py) | Pruebas unitarias, de integración y de interfaz con `unittest`, carpetas temporales y mocks. |
| [reset_data.py](../reset_data.py) | Restablecimiento interactivo con respaldo recuperable mediante `Manager.reset_library()`. |
| [Abrir.cmd](../Abrir.cmd) | Abre el ejecutable si existe o, en su defecto, la interfaz Python. |
| [Crear_EXE.cmd](../Crear_EXE.cmd) | Crea un entorno virtual temporal aislado, instala dependencias de compilación, genera el EXE y lo instala en el directorio del proyecto. |
| [Actualizar.cmd](../Actualizar.cmd) | Alternativa de actualización antigua por consola: comprueba requisitos, clona develop, ejecuta pruebas, copia archivos y recompila. |
| [Restablecer.cmd](../Restablecer.cmd) | Comprueba que el gestor esté cerrado y ejecuta el restablecimiento interactivo. |
| [collect_licenses.py](../collect_licenses.py) | Recopila avisos de licencia de las dependencias del entorno de compilación en `THIRD_PARTY_NOTICES.txt`. |
| [app.ico](../app.ico) | Icono de la aplicación y del instalador. |
| [windows-installer.yml](../.github/workflows/windows-installer.yml) | Compilación en Windows, pruebas, artefactos y publicación desde main. |
| [.gitignore](../.gitignore) | Excluye del control de versiones archivos generados o locales. |
| [README.md](../README.md), [LEEME.md](../LEEME.md), [LICENSE](../LICENSE) | Documentación de usuario en los dos idiomas y licencia MIT. |
| `docs/` | Documentación técnica para colaboradores. |

No hay un backend de red ni un ORM. Son dos módulos principales; no se trata de un framework MVC formal.

## 3. Arquitectura en ejecución

```mermaid
flowchart TD
    User[Usuario] --> UI["app.pyw · App"]
    UI --> M["manager.py · Manager"]
    M --> C["config.json"]
    M --> L["Biblioteca · archivos originales"]
    M --> G["BuildPlanner del juego · copias activas"]
    M --> B["Respaldos / papelera"]
    UI --> Browser["Navegador predeterminado"]
    UI --> W["Tareas de actualización y limpieza"]
    W --> I["Archivos de instalación"]
```

`App.__init__()` crea el gestor, carga preferencias, configura Tkinter, selecciona el grupo inicial y llama a `render()`. La interfaz refleja el estado del gestor:

- `render()`: construye el árbol de builds, lista de variantes, controles y acceso a configuración.
- `refresh_groups()`, `refresh()`, `refresh_files()`, `refresh_footer()`: actualizan la selección, la lista y los contadores de archivos activos y externos.
- `l(es, en)` y `apply_palette(theme)`: textos bilingües y temas de color. No hay un archivo de traducción independiente.
- `safely(fn)` y diálogos como `modal_window()` y `notice()`: muestran errores y confirmaciones.
- Las comprobaciones de actualización y la limpieza coordinan hilos, colas y `after()` de Tkinter. Los widgets se deben actualizar desde el hilo de la interfaz.

Los eventos de la interfaz deben llamar al gestor y refrescar la vista; no dupliques las reglas de archivos en un botón.

## 4. Modelo de datos y rutas

Rutas por defecto en Windows (la carpeta de juego es configurable y Windows puede redirigir Documentos):

```text
%LOCALAPPDATA%/Programs/PoE2BuildManager/   Ejecutables y archivos instalados
%LOCALAPPDATA%/PoE2BuildManager/            Datos del usuario, separados de la instalación
    config.json
    Biblioteca/
        Mi build/
            Act 1.build
            Endgame.build
    Papelera/                             Archivos/grupos retirados, si existen
    Respaldo BuildPlanner/                Respaldos opcionales de archivos externos
    Restablecimientos/                    Instantáneas de recuperación
Documents/My Games/Path of Exile 2/BuildPlanner/
    Mi build - Act 1.build                Copia creada por el gestor
    external.build                       Archivo ajeno al gestor
```

`Manager(base=None)` permite configurar un directorio de datos alternativo para pruebas. `default_game()` consulta el registro de Windows para localizar Documentos y usa la ruta del usuario como alternativa. `set_game()` exige una carpeta llamada BuildPlanner e independiente de la biblioteca.

El estado JSON tiene versión de esquema 6:

| Clave | Significado |
| --- | --- |
| `schema`, `game` | Versión del esquema y carpeta de juego configurada. |
| `managed` | Por cada ruta resuelta del juego, asocia el nombre de la copia generada con `hash`, `group` y `source`. |
| `preferences` | Preferencias de interfaz, como idioma y tema. |
| `build_metadata` | Enlace de la guía por grupo y metadatos antiguos conservados. |
| `recent_groups`, `favorites`, `archived_groups`, `assistant`, `integrations` | Historial y datos de compatibilidad; no todos se muestran en la interfaz v2.2. |

Los grupos son carpetas, no registros de una base de datos. Sus identificadores son rutas relativas separadas por barras. `add_group()`, `group_path()`, `builds()` y `build()` permiten crearlos o acceder a ellos. `rename_group()`, `move_build()` y `rename()` actualizan las referencias relacionadas. Las eliminaciones de biblioteca mueven contenido a la papelera, en lugar de borrarlo definitivamente. Las copias activas son independientes y pueden permanecer hasta la desactivación (la interfaz puede desactivarlas durante la eliminación).

`Manager.save()` utiliza `atomic_write()`: escribe un archivo temporal en el mismo directorio y sustituye el destino con `os.replace()`. Reduce el riesgo de escribir un JSON incompleto, pero no convierte una operación de varios archivos en una transacción completa ni proporciona bloqueo entre procesos.

La migración de `Manager.__init__()` elimina únicamente las antiguas carpetas estándar vacías cuando corresponde y conserva grupos personalizados o con contenido. Una biblioteca nueva empieza vacía. No descartes claves antiguas desconocidas al cambiar las preferencias o los enlaces.

## 5. Importación de archivos

Interfaz: `App.import_files()` (selector) o `on_drop()` → `import_paths()` → `Manager.import_files()`.

1. Localiza el grupo de destino y calcula la huella SHA-256 de sus variantes existentes con `fingerprint()`.
2. Admite archivos .build y ZIP. Solo considera las entradas .build del ZIP y toma su nombre final; no extrae todo el archivo a disco.
3. Aplica límites: 25 MiB por archivo, 150 MiB de datos descomprimidos declarados por ZIP y un máximo de 500 entradas .build.
4. `_import_data()` comprueba el contenido, omite los duplicados del mismo grupo y guarda sus nombres en `last_duplicates`. `_unique()` genera un nombre que no colisiona, sin distinguir mayúsculas.
5. `atomic_write()` guarda los bytes en la biblioteca sin modificar el archivo de entrada.

`clean_name()` rechaza caracteres de ruta y nombres reservados de Windows. `linked()` detecta enlaces simbólicos y, cuando está soportado, junctions. `library_duplicates()` permite detectar contenido idéntico entre grupos, pero la importación deduplica dentro del grupo de destino.

La importación normal trata el contenido .build como bytes sin interpretarlos. `read_build()` interpreta opcionalmente el formato experimental JSON V1 para funciones antiguas y ordenación; no es un validador completo del formato del juego. No reescribas formatos desconocidos ni infieras datos que el archivo no proporciona.

**Desde juego:** `existing_builds()` lista archivos externos o que ya no coinciden con la copia gestionada; `import_existing()` copia los originales seleccionados. Su opción de respaldar y retirar verifica con SHA-256 tanto la copia de biblioteca como el respaldo antes de eliminar el original del juego seleccionado expresamente.

## 6. Activación y protección de archivos

```mermaid
flowchart TD
    A["Seleccionar grupo / variantes"] --> B["App.activate(all_group)"]
    B --> C["Manager.activate(group, names)"]
    C --> D["Leer bytes de los originales seleccionados"]
    D --> E["deactivate(): retirar copias gestionadas sin cambios"]
    E --> F["Calcular hashes de archivos restantes"]
    F --> G{"¿Contenido idéntico presente?"}
    G -- Sí --> H["Omitir copia"]
    G -- No --> I["Escribir nombre único en la raíz"]
    I --> J["Guardar registro de propiedad"]
    H --> K["Actualizar estado activo / externo"]
    J --> K
```

El directorio del juego es plano: los nombres de grupos anidados se incorporan al nombre del archivo generado. Los originales de la biblioteca no se mueven durante la activación.

- `_manifest()` delimita la propiedad de las copias a la ruta resuelta del juego.
- `_matches(name, record)` comprueba que el archivo existe, no es un enlace y conserva el hash registrado.
- `deactivate()` retira solo copias gestionadas coincidentes. Si el usuario modificó una copia, permanece en disco y deja de estar registrada como propiedad del gestor. Los archivos externos no se eliminan.
- `activate()` sustituye la selección gestionada anterior, no todo el directorio del juego. Omite contenido idéntico ya presente (incluidos archivos externos), crea nombres únicos mediante apertura exclusiva y registra cada copia.
- `active_statuses()` distingue variantes activas (contenido gestionado coincidente), externas (contenido idéntico no gestionado) e inactivas. `managed_groups()` y `active_count()` alimentan los indicadores de la interfaz.

Ejemplo: la biblioteca tiene los grupos A y B y BuildPlanner ya contiene un archivo externo. Si se activa A y después B, las copias gestionadas de A sin cambios se retiran, se copian las de B y el archivo externo permanece. Si el contenido de ese archivo coincide con una variante solicitada, no se duplica.

Un error de activación puede dejar una nueva selección incompleta después de desactivar la anterior. A diferencia del actualizador del ejecutable, activar builds no es una transacción con reversión completa. Conviene probar bien cualquier modificación de la lógica de copiado y borrado.

## 7. Guías, configuración y compatibilidad

`App.edit_guide()` llama a `Manager.set_guide()`, que cambia solo el enlace dentro de `build_metadata`, preservando datos anteriores. `safe_guide_url()` acepta URL HTTP(S) válidas sin credenciales incrustadas. `App.open_guide()` abre el navegador predeterminado. La interfaz no extrae el contenido de Mobalytics/Maxroll ni calcula builds.

`preference()` y `set_preference()` gestionan las preferencias. La búsqueda y ordenación usan `search_key()`, `filter_files()`, `sorted_builds()` y otras funciones auxiliares. Las funciones antiguas de perfiles, progreso, asistente, análisis, exportación de perfiles e integraciones siguen presentes y tienen pruebas. Son código de compatibilidad, no funcionalidades visibles de la interfaz simplificada v2.2. No las elimines sin revisar sus usos y pruebas.

## 8. Respaldos, limpieza, actualización y desinstalación

- **Respaldos:** `Manager.backup()` genera un ZIP de las builds de biblioteca y `_manager_metadata.json`. Es una exportación manual, no una imagen completa de disco ni una restauración automática.
- **Restablecimiento:** `reset_library()` crea una instantánea fechada con configuración, biblioteca y copias seleccionadas del juego verificadas antes de vaciar la biblioteca. Los archivos externos se incluyen únicamente tras una confirmación específica en el script.
- **Limpieza:** `clean_generated_files()` retira artefactos generados reconocibles, no carpetas arbitrarias. `clean_redundant_archives()` vuelve a comparar hashes antes de retirar archivos duplicados de papelera o respaldo; excluye las instantáneas de restablecimiento.
- **Actualización:** `check_update()` compara `.installed-revision` con HEAD de develop mediante Git. `perform_update()` espera el cierre de la aplicación, clona en una carpeta temporal, verifica la revisión esperada, ejecuta pruebas, recompila y llama a `install_update_files()`. Esta función sustituye únicamente los archivos de `UPDATE_FILES`, avisos admitidos y marcador de revisión; mantiene copias para reversión hasta que finaliza correctamente. `visual_update()` muestra el progreso. El método integrado requiere Python y Git, sigue commits en vez de etiquetas de versión y puede detectar incluso cambios de documentación.
- **Actualización antigua:** `Actualizar.cmd` es un mecanismo aparte que copia archivos antes de recompilar; no implementa la misma reversión que el actualizador visual.
- **Desinstalación:** `App.uninstall()` requiere el EXE instalado y Python, pide confirmación explícita y lanza un proceso auxiliar. `uninstall_app()` valida la instalación y la carpeta de datos, elimina copias gestionadas del juego que no han cambiado y retira datos/archivos propios sin eliminar archivos ajenos. El desinstalador nativo de Inno Setup gestiona archivos instalados y accesos directos, y es distinto del método de eliminación de datos. Guarda un respaldo antes de eliminar datos que necesites.

No ejecutes el desinstalador personalizado ni el restablecimiento sobre carpetas reales de usuario durante las pruebas.

## 9. Preparar el entorno y ejemplo aislado

Desde PowerShell en Windows, con Git y Python 3.11+ (con Tkinter):

```powershell
git clone https://github.com/AaronML04/PoE2-Build-Manager.git
cd PoE2-Build-Manager
git switch develop
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install tkinterdnd2
.\.venv\Scripts\python.exe -m unittest -q
```

Para entender la lógica del gestor sin tocar datos reales, guarda el siguiente ejemplo como script de prueba temporal en el directorio del proyecto y ejecútalo con el entorno virtual:

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from manager import Manager

with TemporaryDirectory() as tmp:
    root = Path(tmp).resolve()
    manager = Manager(root / "data")
    game = root / "BuildPlanner"
    game.mkdir()
    manager.set_game(game)

    group = manager.add_group("Demo")
    source = root / "Act 1.build"
    source.write_bytes(b"test fixture, not a playable build")
    manager.import_files(group, [source])
    manager.activate(group, [source.name])
    assert manager.active_count() == 1
    manager.deactivate()
    assert manager.active_count() == 0
    assert (manager.group_path(group) / source.name).is_file()
```

El contenido del archivo es ficticio, únicamente para probar la gestión de archivos; no es una build jugable. Para desarrollo gráfico, utiliza datos de prueba y una carpeta BuildPlanner separada. La interfaz normal utiliza la configuración real del usuario. La prueba gráfica automatizada del apartado siguiente inyecta un Manager temporal.

## 10. Pruebas y contribuciones

```powershell
python -m unittest -q
python -m unittest -v test_manager.SimplifiedLibraryTests
$env:POE2_UI_TEST = "1"
python -m unittest -v test_manager.SimpleUITests
Remove-Item Env:POE2_UI_TEST
```

La prueba gráfica requiere un escritorio; se activa opcionalmente en local y está habilitada en GitHub Actions. Si no hay pantalla disponible puede omitirse. Las pruebas cubren:

- Importación y cambio de builds, deduplicación, rutas de ZIP, nombres y migraciones antiguas.
- Conservación de archivos externos/modificados, respaldos, restablecimiento, limpieza y condiciones de rechazo de la desinstalación.
- Reversión de actualizaciones, preparación incompleta, errores de pruebas/compilación y cambios de revisión remota.
- Selección de grupos y variantes, enlaces de guías, activación, idioma y ausencia de la antigua interfaz.

Para colaborar: crea un fork, una rama a partir de develop, realiza un cambio concreto, añade una prueba de regresión, actualiza la documentación en ambos idiomas cuando proceda y abre una pull request. No subas tus builds personales, ZIP de respaldo ni binarios generados. Mantén la lógica de negocio comprobable sin Tkinter.

Si modificas operaciones de archivos, contempla colisiones, archivos modificados, enlaces/junctions, interrupciones y destinos ajenos al gestor. No introduzcas operaciones destructivas sin validar la propiedad y pedir confirmación clara en la interfaz.

## 11. Compilación y publicación

- Ejecuta `Crear_EXE.cmd` en Windows para compilar el EXE local en un entorno temporal aislado. Utiliza `manager.py --install-exe` para sustituir el ejecutable.
- El workflow ejecuta pruebas con Python 3.12, instala dependencias, recopila licencias, compila con PyInstaller y llama a `python manager.py --build-installer . .\release` con Inno Setup disponible.
- `installer_script()` genera la configuración de Inno Setup; `build_installer()` prepara los archivos permitidos y genera el instalador versionado.
- El trabajo de publicación de main sube el instalador y el archivo SHA-256 a [GitHub Releases](https://github.com/AaronML04/PoE2-Build-Manager/releases). El workflow actual está configurado explícitamente para v2.2 y no sobrescribe una release existente. develop solo genera artefactos de prueba.
- Para una nueva versión, mantén sincronizados `APP_VERSION`, la versión mostrada por la interfaz, nombres del instalador y artefactos, etiqueta del workflow y enlaces de descarga de los dos README. Prueba el instalador en un perfil limpio de Windows antes de publicarlo. El instalador actual no tiene firma digital.

Esta documentación está destinada al repositorio de código fuente y no forma parte de la lista de archivos del instalador/actualizador v2.2.

Consulta [LICENSE](../LICENSE) para las condiciones de la licencia MIT. Las dependencias mantienen sus respectivas licencias.
