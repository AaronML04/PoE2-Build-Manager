# PoE II Build Manager

[English](README.md) | **Español**

Gestor gratuito y de código abierto para organizar las builds del Build Planner de **Path of Exile 2** en Windows. Importa tus guías, guarda sus variantes y cambia de build sin mover archivos manualmente.

[![Descargar para Windows](https://img.shields.io/badge/DESCARGAR-WINDOWS-9a783c?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/AaronML04/PoE2-Build-Manager/releases/download/v2.2/PoE2BuildManager-Setup-2.2.exe)

[![Licencia MIT](https://img.shields.io/badge/Licencia-MIT-green)](LICENSE)
[![Windows](https://img.shields.io/badge/Plataforma-Windows-blue)](https://github.com/AaronML04/PoE2-Build-Manager/releases)

## Instalación

1. Pulsa **Descargar para Windows** para descargar el instalador directamente.
2. Ejecuta el archivo `PoE2BuildManager-Setup-2.2.exe`.
3. Sigue el asistente de instalación y abre la aplicación. Comprueba en **Configuración** que la carpeta BuildPlanner corresponde a tu juego.

No necesitas instalar Python ni Git para utilizar el instalador. El instalador no dispone de firma digital de código; comprueba el origen de la descarga y el SHA-256 publicado antes de ejecutarlo.

[Ver todas las versiones](https://github.com/AaronML04/PoE2-Build-Manager/releases)

### Primer arranque y avisos del antivirus

Como el instalador es nuevo y no está firmado digitalmente, Microsoft Defender SmartScreen puede mostrar un aviso de baja reputación. Esto no equivale a una detección de malware. Descarga siempre desde las [versiones oficiales del repositorio](https://github.com/AaronML04/PoE2-Build-Manager/releases) y verifica el instalador con el archivo SHA-256 que lo acompaña.

El primer arranque puede tardar más mientras el antivirus analiza el ejecutable y los archivos de Python que PyInstaller extrae temporalmente. En algunos casos, esto podría estar relacionado con el error `Failed to start embedded python interpreter!`. Si aparece:

1. Espera a que termine el análisis del antivirus y vuelve a intentar abrir la aplicación.
2. Si el error persiste, revisa el historial de protección de tu antivirus y verifica el SHA-256 del instalador. No ignores una detección de malware ni desactives las protecciones de seguridad.
3. Si sigue sin abrirse, [comunica la incidencia](https://github.com/AaronML04/PoE2-Build-Manager/issues) indicando tu versión de Windows, el antivirus y el mensaje de error exacto, sin compartir información personal.

No es necesario instalar Python por separado para abrir la aplicación instalada.

## Cómo funciona

1. **Crear build:** crea un grupo con el nombre de tu guía.
2. **Importar archivos:** selecciona un archivo `.build` o un ZIP, arrástralo a la ventana o importa archivos que ya estén en el juego con **Desde juego**.
3. **Activar build:** coloca sus variantes en el BuildPlanner. También puedes activar una selección de variantes o desactivarlas.

La biblioteca conserva los archivos originales, evita duplicados por contenido y respeta los archivos externos al gestor y las copias modificadas manualmente en BuildPlanner.

### Guías y configuración

- Guarda el enlace de una guía (por ejemplo, Mobalytics) y ábrela desde la aplicación.
- Renombra, mueve o elimina las variantes de tu biblioteca.
- Configura la ruta de BuildPlanner, idioma y colores; crea copias de seguridad y limpia archivos temporales.

## Actualizaciones

Puedes descargar una versión nueva desde **Releases**. La actualización integrada de desarrollo requiere Python, Git y acceso al repositorio. Antes de actualizar, es recomendable crear una copia de seguridad de la biblioteca.

## Desarrollo

[Guía de desarrollo y arquitectura](docs/ARQUITECTURA.md) — archivos del proyecto, modelo de datos, activación de builds, pruebas seguras y cómo contribuir.

Requisitos: Python 3.11+ y Windows para la interfaz y el instalador.

```powershell
git clone https://github.com/AaronML04/PoE2-Build-Manager.git
cd PoE2-Build-Manager
python -m pip install tkinterdnd2
python app.pyw
python -m unittest -q
```

`Crear_EXE.cmd` genera el ejecutable. El instalador se compila con PyInstaller e Inno Setup 6 mediante GitHub Actions.


## Licencia y créditos

Código propio bajo [licencia MIT](LICENSE). Copyright © 2026 **AaronML04**. Las dependencias mantienen sus propias licencias; sus avisos se incluyen en el instalador.

Proyecto independiente de la comunidad, no afiliado ni respaldado por Grinding Gear Games. Path of Exile y sus marcas pertenecen a sus respectivos titulares.

¿Has encontrado un error? [Abre una incidencia](https://github.com/AaronML04/PoE2-Build-Manager/issues).
