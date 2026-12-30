# Developer guide and architecture — v2.2

**English** | [Español](ARQUITECTURA.md) | [Project README](../README.md)

This document describes the actual v2.2 implementation. The aim is to make the code approachable for a new contributor, not to expose every helper as a supported public API.

## 1. Scope and technology

PoE II Build Manager is a Windows desktop utility written in Python. Its job is to organize files used by the game's BuildPlanner and switch between sets of builds without manually copying files. It does not calculate character damage, automate gameplay, access game memory, or require an account or database server. Guide links launch the external website in the user's browser.

- **Python 3.11+**: application logic, filesystem operations, JSON, ZIP, SHA-256, subprocesses and tests.
- **Tkinter / ttk**: desktop UI. Optional `tkinterdnd2` enables file drag-and-drop; the file picker remains available without it.
- **PyInstaller**: packages the application as a standalone windowed EXE.
- **Inno Setup 6**: packages the EXE and associated files into a per-user Windows installer.
- **GitHub Actions**: tests, builds and publishes the release.

## 2. Repository map

| File | Responsibility |
| --- | --- |
| [app.pyw](../app.pyw) | Entry point, `App(tk.Tk)`, widgets, dialogs, callbacks, localization, theming, browser links and worker coordination. |
| [manager.py](../manager.py) | `Manager` domain logic: filesystem library, config, imports, activation, metadata, backups. Also contains update, cleanup, uninstall and installer helpers outside the class. |
| [test_manager.py](../test_manager.py) | Unit, integration and graphical smoke tests using `unittest`, temporary directories and mocks. |
| [reset_data.py](../reset_data.py) | Interactive reset utility; creates a recovery snapshot through `Manager.reset_library()`. |
| [Abrir.cmd](../Abrir.cmd) | Launches the compiled executable if present, otherwise the Python UI. |
| [Crear_EXE.cmd](../Crear_EXE.cmd) | Creates an isolated temporary virtual environment, installs build dependencies, compiles the EXE and installs it into the project directory. |
| [Actualizar.cmd](../Actualizar.cmd) | Older command-line update fallback; checks requirements, clones develop, runs tests, copies application files and recompiles. |
| [Restablecer.cmd](../Restablecer.cmd) | Checks that the manager is closed and launches the interactive reset utility. |
| [collect_licenses.py](../collect_licenses.py) | Collects license notices from the Python build environment into `THIRD_PARTY_NOTICES.txt`. |
| [app.ico](../app.ico) | Application and installer icon. |
| [windows-installer.yml](../.github/workflows/windows-installer.yml) | Windows build, tests, artifact upload and main-branch release publication. |
| [.gitignore](../.gitignore) | Excludes generated/local files from version control. |
| [README.md](../README.md), [LEEME.md](../LEEME.md), [LICENSE](../LICENSE) | User documentation in two languages and MIT license. |
| `docs/` | Technical documentation for contributors. |

There is no backend service or ORM. The code has two main modules rather than a formal MVC framework.

## 3. Runtime architecture

```mermaid
flowchart TD
    User[User] --> UI["app.pyw · App"]
    UI --> M["manager.py · Manager"]
    M --> C["config.json"]
    M --> L["Biblioteca · original build files"]
    M --> G["Game BuildPlanner · active copies"]
    M --> B["Backups / trash"]
    UI --> Browser["Default browser"]
    UI --> W["Updater and cleanup workers"]
    W --> I["Application installation files"]
```

`App.__init__()` creates the manager, loads preferences, configures Tkinter, chooses the initial group and calls `render()`. The main UI is derived from the manager state:

- `render()`: builds the interface, including the group tree, variant list, controls and settings access.
- `refresh_groups()`, `refresh()`, `refresh_files()`, `refresh_footer()`: update group selection, list and active/external counts after changes.
- `l(es, en)` and `apply_palette(theme)`: inline language strings and color themes. There is no separate translation file.
- `safely(fn)` and dialog helpers such as `modal_window()` and `notice()`: surface operation errors and confirmations.
- Long-running update/check and cleanup operations coordinate through threads, queues and Tkinter's `after()`; keep widget changes on the GUI thread.

UI callbacks should call the manager and refresh the view; do not duplicate filesystem rules inside a widget.

## 4. Data model and locations

Default Windows paths (the game folder is configurable, and Windows may redirect Documents):

```text
%LOCALAPPDATA%/Programs/PoE2BuildManager/   Installer-managed executables and source files
%LOCALAPPDATA%/PoE2BuildManager/            User data, separate from installation
    config.json
    Biblioteca/
        My build/
            Act 1.build
            Endgame.build
    Papelera/                             Removed library files/groups, created as needed
    Respaldo BuildPlanner/                Optional archived external files
    Restablecimientos/                    Reset recovery snapshots
Documents/My Games/Path of Exile 2/BuildPlanner/
    My build - Act 1.build                Manager-created copy
    external.build                       Not owned by manager
```

`Manager(base=None)` accepts a custom data directory for tests. `default_game()` looks up Windows' Documents folder in the registry, falling back to the home Documents path. `set_game()` requires a folder named BuildPlanner, independent of the library.

The JSON state has schema version 6. Important keys:

| Key | Meaning |
| --- | --- |
| `schema`, `game` | Schema version and configured game folder. |
| `managed` | Per resolved game directory, a mapping from generated destination filename to `hash`, `group` and `source`. |
| `preferences` | UI settings, e.g. language and theme. |
| `build_metadata` | Per group guide link and retained legacy metadata. |
| `recent_groups`, `favorites`, `archived_groups`, `assistant`, `integrations` | History and compatibility data; not all are exposed by the v2.2 UI. |

Groups are directories, not database records. Group identifiers are relative slash-separated paths. `add_group()`, `group_path()`, `builds()` and `build()` create or resolve them. `rename_group()`, `move_build()` and `rename()` update associated references; removals move library content to the trash, not directly to permanent deletion. Active copies are separate and may remain until deactivation (the UI can deactivate as part of removal).

`Manager.save()` uses `atomic_write()`: write to a temporary file in the same directory and replace the destination with `os.replace()`. This reduces partially written JSON files. It does not make an entire multi-file operation transactional or provide multi-process locking.

The migration in `Manager.__init__()` removes only empty standard folders from very old schemas and retains populated/custom groups. New libraries start empty. Do not discard unknown legacy keys when changing preferences or guide links.

## 5. Import: from file to library

UI: `App.import_files()` (file picker) or `on_drop()` → `import_paths()` → `Manager.import_files()`.

1. Resolve the destination group and hash existing variants using `fingerprint()` (SHA-256).
2. Accept standalone .build files or ZIPs. ZIP import considers only .build entries, uses their final filename, and never extracts the entire archive onto disk.
3. Enforce limits: 25 MiB per file, 150 MiB total declared uncompressed build data per ZIP, and at most 500 build entries per ZIP.
4. `_import_data()` hashes bytes, skips identical content already in that group, and records skipped names in `last_duplicates`. `_unique()` generates a noncolliding filename (case-insensitive).
5. `atomic_write()` saves the bytes into the library; the original input remains unchanged.

`clean_name()` rejects invalid Windows path characters/reserved names; `linked()` detects symbolic links and, when supported, junctions. `library_duplicates()` can locate identical content across groups, but import deduplication is per group.

The normal importer treats .build content as opaque bytes. `read_build()` optionally interprets the experimental V1 JSON format for legacy helpers and sorting; it is not a comprehensive game-format validator. Do not rewrite an unknown format or infer unsupported game data.

**Import from game:** `existing_builds()` lists external or no-longer-matching files; `import_existing()` copies selected originals. Its optional archive mode first verifies the library copy and backup with SHA-256 before removing the explicitly selected game original.

## 6. Switching builds: ownership and safety

```mermaid
flowchart TD
    A["Select group / variants"] --> B["App.activate(all_group)"]
    B --> C["Manager.activate(group, names)"]
    C --> D["Read all selected source bytes"]
    D --> E["deactivate(): remove only matching managed copies"]
    E --> F["Hash remaining BuildPlanner files"]
    F --> G{"Identical content already present?"}
    G -- Yes --> H["Skip copy"]
    G -- No --> I["Write new unique root-level filename"]
    I --> J["Save ownership record"]
    H --> K["Refresh active / external status"]
    J --> K
```

The game folder is flat: nested library group names are flattened into generated filenames. The source library files never move during activation.

- `_manifest()` scopes ownership to the resolved game folder.
- `_matches(name, record)` checks that the file exists, is not a link and still has the recorded hash.
- `deactivate()` removes only matching managed copies. A user-edited copy stays on disk and loses its manager ownership record. Other external files stay untouched.
- `activate()` replaces the previously managed selection, not the whole game folder. It skips any matching content that already exists, including external copies, creates unique names using exclusive file creation, and records each created copy.
- `active_statuses()` distinguishes active (matching owned content), external (identical external content) and inactive variants. `managed_groups()` and `active_count()` are used for UI indicators.

Example: library contains groups A and B; BuildPlanner already contains an external file. Activate A, then B: A's unchanged managed copies are removed, B's files are copied, the external file remains. If the external file already contains identical bytes to a requested variant, it is not duplicated.

A failed activation can leave a partial new selection after deactivation; unlike the executable updater, activation is not a full rollback transaction. Test this area carefully when altering copy/delete behavior.

## 7. Guide links, settings and compatibility

`App.edit_guide()` calls `Manager.set_guide()`. The latter changes only the guide field in `build_metadata`, preserving older data. `safe_guide_url()` accepts valid HTTP(S) URLs without embedded credentials; `App.open_guide()` uses the default browser. The UI does not scrape Mobalytics/Maxroll or calculate builds.

`preference()` and `set_preference()` handle application settings; search and ordering use `search_key()`, `filter_files()`, `sorted_builds()` and related helpers. Older profile/progression, assistant, analysis, profile-export and integration functions are still present and covered by tests. They are compatibility code, not features of the simplified main interface; do not remove them blindly or describe them as visible v2.2 features.

## 8. Backup, cleanup, update and uninstall

- **Backup:** `Manager.backup()` writes a ZIP of library builds plus `_manager_metadata.json`. This is a manual export, not a complete disk image or automatic restore mechanism.
- **Reset:** `reset_library()` creates a dated snapshot containing config, library and verified selected game copies before clearing the library. External game originals are included only after explicit opt-in in the reset script.
- **Cleanup:** `clean_generated_files()` removes recognized generated artifacts, not arbitrary folders. `clean_redundant_archives()` rechecks hashes against existing library copies before removing duplicates from trash/archive; reset snapshots are excluded.
- **Update:** `check_update()` compares `.installed-revision` with the remote develop HEAD via Git. `perform_update()` waits for the application process, clones into temporary staging, verifies the expected revision, runs tests, recompiles and calls `install_update_files()`. The latter only replaces `UPDATE_FILES` plus supported notices and revision marker, keeping rollback copies until successful. `visual_update()` reports progress through the GUI. The built-in updater requires Python and Git, tracks commits rather than release tags, and can detect documentation-only commits.
- **Legacy update:** `Actualizar.cmd` is a separate older fallback and copies files before rebuilding; its behavior is not the same rollback flow as the visual updater.
- **Uninstall:** `App.uninstall()` requires the installed EXE and Python, asks for explicit confirmation and launches a separate worker. `uninstall_app()` validates the installation and dedicated data folder, removes unchanged recorded game copies and removes app data/known files while preserving unrelated files. The Inno Setup native uninstaller handles installed files/shortcuts and is distinct from this data-removal feature. Back up needed builds before full data removal.

Never call the custom uninstaller or reset against a real user directory during development tests.

## 9. Development setup and isolated example

From a Windows PowerShell terminal with Python 3.11+ (including Tkinter) and Git:

```powershell
git clone https://github.com/AaronML04/PoE2-Build-Manager.git
cd PoE2-Build-Manager
git switch develop
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install tkinterdnd2
.\.venv\Scripts\python.exe -m unittest -q
```

To explore manager logic without touching real user data, save this example as a temporary test script in the project directory and run it using the virtual environment:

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

This uses dummy bytes to test file management, not a valid playable build. For GUI development use disposable local data and a separate BuildPlanner folder; the default UI uses actual user settings. For automated UI testing, use the test below, which injects a temporary Manager.

## 10. Tests and contribution workflow

```powershell
python -m unittest -q
python -m unittest -v test_manager.SimplifiedLibraryTests
$env:POE2_UI_TEST = "1"
python -m unittest -v test_manager.SimpleUITests
Remove-Item Env:POE2_UI_TEST
```

The graphical smoke test needs a desktop display; it is opt-in locally and enabled in GitHub Actions. If a display is unavailable it can skip. Test coverage includes:

- Import/switch flows, content deduplication, ZIP path handling, naming and legacy migration.
- External/modified file preservation, backups, reset, cleanup and uninstall refusal cases.
- Update rollback, incomplete staging, failed test/build behavior and changed remote revisions.
- GUI group selection, guide opening, activation, language switching and hidden legacy UI.

For a contribution: fork the repository, branch from develop, keep the change focused, add a regression test, update the English and Spanish documentation as needed, and submit a pull request. Never commit personal library data, backup ZIPs or generated binaries. Keep business logic testable without Tkinter.

When touching filesystem code, include cases for collisions, modified files, links/junctions, interrupted operations and paths outside the manager. Avoid adding new destructive behavior without clear UI confirmation and ownership validation.

## 11. Build and release process

- Run `Crear_EXE.cmd` on Windows to compile the local executable using an isolated temporary environment. It uses `manager.py --install-exe` to replace the executable.
- The CI workflow tests with Python 3.12, installs dependencies, collects licenses, compiles PyInstaller and calls `python manager.py --build-installer . .\release` with Inno Setup available.
- `installer_script()` generates the Inno Setup configuration; `build_installer()` stages allowlisted files and writes the versioned setup executable.
- The main branch publish job uploads the installer and SHA-256 file to [GitHub Releases](https://github.com/AaronML04/PoE2-Build-Manager/releases). The current workflow explicitly targets v2.2 and will not overwrite an existing release. develop builds artifacts for testing only.
- For a future release, keep `APP_VERSION`, UI version display, installer/artifact names, workflow tag and download links in both README files consistent. Test the installer on a clean Windows profile before publishing. The current installer is not code-signed.

Documentation in this directory is for the source repository and is not included in the v2.2 installer/update file allowlist.

See [LICENSE](../LICENSE) for the MIT terms. Third-party dependencies retain their respective licenses.
