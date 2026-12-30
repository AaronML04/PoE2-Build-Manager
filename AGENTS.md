# AGENTS.md — PoE II Build Manager

Repository guidance for AI coding agents and human contributors. Apply these conventions within the scope of the requested task.

## Understand the project first

- Read [README.md](README.md) for user-facing behavior and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for implementation details. Spanish documentation is in [LEEME.md](LEEME.md) and [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md).
- Inspect the actual code and relevant tests before changing behavior. If documentation and implementation disagree, investigate and update the documentation where appropriate.
- This is a lightweight Windows desktop file manager for Path of Exile 2 BuildPlanner. Its purpose is to import, organize, activate and deactivate builds, optionally opening the original guide URL.
- Keep the interface simple. Avoid reintroducing unnecessary build analysis, progression systems, assistants or unrelated tools without an explicit request.

## Project structure and conventions

- `app.pyw`: Tkinter/ttk interface, dialogs, language strings, themes and callbacks.
- `manager.py`: filesystem and configuration logic, `Manager`, import/activation, safety checks, backups, update and installer helpers.
- `test_manager.py`: unittest regression tests and an opt-in graphical smoke test.
- `*.cmd`: Windows launcher, compiler, update and reset scripts.
- `.github/workflows/windows-installer.yml`: Windows tests, build artifacts and release automation.
- Python 3.11+; CI uses Python 3.12. Prefer the standard library, existing helpers, and small focused changes over architectural rewrites or new dependencies.
- Keep business logic testable without Tkinter. Refresh the UI after manager operations; keep Tkinter widget changes on the GUI thread.
- Preserve English and Spanish UI text via the existing `l(es, en)` convention, and keep both documentation languages synchronized when behavior changes.
- Legacy profile, progression, analysis and integration helpers may still support compatibility. Verify callers, state migrations and tests before removing them.

## Filesystem and user-data safety

- Treat user data as separate from application files. The default library/configuration lives under `%LOCALAPPDATA%/PoE2BuildManager`; the game uses a separately configured BuildPlanner folder.
- Keep imported original builds unchanged. Activation writes copies to BuildPlanner; deactivation may remove only files registered in the current folder's ownership manifest whose content still matches the recorded SHA-256.
- Preserve external builds, modified copies, unrelated files, backups and unknown metadata unless the user specifically authorizes an appropriate data operation.
- Keep content-based duplicate checks, safe filenames, ZIP size/entry limits, path validation, exclusivity checks, and existing symbolic-link/junction safeguards. Never extract arbitrary archive paths or recursively delete the game directory.
- Retain atomic configuration writes, safe schema migration and update rollback. Do not silently weaken these safeguards or widen updater/uninstaller destination allowlists.
- Treat external guide URLs and build/ZIP contents as untrusted data. Do not execute embedded content; continue using HTTP(S) URL validation and the user's default browser.
- Use isolated temporary data directories and a fake folder named BuildPlanner in automated tests. Never test destructive operations against a real user's library or game files.
- Do not commit credentials, private paths, personal builds, local configuration, backup archives or generated binaries.

## Development and validation

- Install Python with Tkinter. On Windows, install optional drag-and-drop support with `python -m pip install tkinterdnd2`. See the developer guide for isolated setup.
- Run `python -m unittest -q` after code changes. Add focused regression tests for changed behavior.
- For GUI changes, run the desktop smoke test when a display is available:
  `$env:POE2_UI_TEST = "1"; python -m unittest -v test_manager.SimpleUITests` (PowerShell).
  Clear the variable afterwards with `Remove-Item Env:POE2_UI_TEST`.
- Test file collisions, duplicate content, modified managed copies, external files, invalid paths, interrupted operations and failed updates when relevant.
- Report which checks actually ran, failures, skipped tests, environment limitations and any assumptions. Do not claim that Windows installer or GUI behavior was validated on a headless/non-Windows environment.
- Documentation-only changes can be checked for accurate code references, valid links, consistent translations and runnable examples instead of unnecessarily rebuilding the executable.

## Contributions, licensing and releases

- Keep diffs scoped to the requested change. Read existing changes and avoid reverting unrelated contributor work. Prefer a feature branch based on `develop` and a pull request.
- Do not publish a release, move a release tag, replace published assets, perform a destructive migration, or push to shared branches as part of routine development without the relevant user's authorization.
- Preserve the MIT license and copyright notice for AaronML04. Third-party dependencies retain their respective licenses; do not imply endorsement by Grinding Gear Games.
- Use `Crear_EXE.cmd` for local Windows builds. Inno Setup 6 and the workflow generate the installer. See the architecture guide for the release process and its build-specific requirements.
- For an authorized release, keep APP_VERSION, UI version, artifact/installer names, workflow tag and both README download links consistent. Verify the installer and checksum before publication; do not overwrite an existing version.
- Built-in development updates currently track the `develop` commit rather than release tags and require Python/Git. A normal published installer does not require either for basic use. Preserve this distinction in documentation until the implementation changes.

Finish by explaining the change, validation and any limitations in a concise summary.
