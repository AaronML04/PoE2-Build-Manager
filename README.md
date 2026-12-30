# PoE II Build Manager

**English** | [Español](LEEME.md)

Free, open-source Windows utility for organizing **Path of Exile 2** Build Planner files. Import your builds, keep their variants together, and switch between builds without manually moving files.

[![Download for Windows](https://img.shields.io/badge/DOWNLOAD-WINDOWS-9a783c?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/AaronML04/PoE2-Build-Manager/releases/download/v2.2/PoE2BuildManager-Setup-2.2.exe)

[![MIT License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Windows](https://img.shields.io/badge/Platform-Windows-blue)](https://github.com/AaronML04/PoE2-Build-Manager/releases)

## Installation

1. Click **Download for Windows** to download the installer directly.
2. Run `PoE2BuildManager-Setup-2.2.exe`.
3. Follow the setup wizard and open the application. In **Settings**, make sure the BuildPlanner folder matches your game installation.

You do not need Python or Git to use the installer. The installer is not digitally code-signed; verify the download source and the published SHA-256 checksum before running it.

[View all releases](https://github.com/AaronML04/PoE2-Build-Manager/releases)

### First launch and antivirus warnings

Because the installer is new and unsigned, Microsoft Defender SmartScreen may show a low-reputation download warning. This is not the same as a malware detection. Always download from this repository's [official Releases](https://github.com/AaronML04/PoE2-Build-Manager/releases) and verify the installer against the accompanying SHA-256 checksum.

The first launch may take longer while antivirus software scans the executable and the bundled Python files extracted by PyInstaller. In some cases, this may be associated with the error `Failed to start embedded python interpreter!`. If this happens:

1. Wait for the antivirus scan to finish, then try opening the application again.
2. If the error persists, check your antivirus protection history and verify the installer checksum. Do not ignore a malware detection or disable security protections.
3. If you still cannot launch the app, [report an issue](https://github.com/AaronML04/PoE2-Build-Manager/issues) with your Windows version, antivirus name and exact error message, without sharing personal information.

Python does not need to be installed separately to launch the installed application.

## How it works

1. **Create a build:** create a group named after your guide.
2. **Import files:** select a `.build` file or ZIP, drag and drop files into the window, or import files already in the game using the in-game import option.
3. **Activate build:** copy its variants into BuildPlanner. You can also activate only selected variants or deactivate managed copies.

The library keeps the original files, skips duplicates by content, and preserves external files and manually modified copies in BuildPlanner.

### Guides and settings

- Save a guide URL (for example, Mobalytics) and open it directly from the application.
- Rename, move or delete variants in your library.
- Configure the BuildPlanner folder, language and colors; create backups and clean temporary files.

## Updates

Download a newer version from **Releases**. The built-in development update method requires Python, Git and access to the repository. We recommend backing up your library before updating.

## Development

[Developer guide and architecture](docs/ARCHITECTURE.md) — source files, data model, build activation, safe testing and contribution workflow.

Requirements: Python 3.11+ and Windows for the interface and installer.

```powershell
git clone https://github.com/AaronML04/PoE2-Build-Manager.git
cd PoE2-Build-Manager
python -m pip install tkinterdnd2
python app.pyw
python -m unittest -q
```

`Crear_EXE.cmd` builds the executable. The installer is built with PyInstaller and Inno Setup 6 through GitHub Actions.

## License and credits

Original code is licensed under the [MIT License](LICENSE). Copyright © 2026 **AaronML04**. Dependencies retain their respective licenses; their notices are included in the installer.

Independent community project, not affiliated with or endorsed by Grinding Gear Games. Path of Exile and its trademarks belong to their respective owners.

Found a bug? [Open an issue](https://github.com/AaronML04/PoE2-Build-Manager/issues).
