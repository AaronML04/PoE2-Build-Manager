# Contributing / Cómo contribuir

[English](#english) | [Español](#español)

## English

Thank you for helping improve PoE II Build Manager! The project's focus is simple: organize local BuildPlanner files and switch builds safely.

### Where to start

- Read the [README](README.md), [architecture guide](docs/ARCHITECTURE.md) and [agent guidance](AGENTS.md).
- Search [existing issues](https://github.com/AaronML04/PoE2-Build-Manager/issues) before opening a new one. Use the bug or feature template.
- Discuss larger changes first, especially file deletion, activation, updates, installer behavior and new dependencies.
- For security concerns, follow [SECURITY.md](SECURITY.md), not a public bug report.

### Development workflow

1. Fork the repository, clone your fork and branch from `develop`.
2. Make a focused change. Follow the existing Python/Tkinter structure and avoid unnecessary dependencies.
3. Add a regression test when behavior changes. Use temporary folders rather than a real player's library or BuildPlanner.
4. Run `python -m unittest -q`. For UI changes on Windows with a desktop, use the graphical test described in the architecture guide. Report failures or skipped tests honestly.
5. Update English and Spanish UI text and documentation when needed.
6. Open a pull request targeting `develop` and complete the template.

AI assistance is welcome when used transparently. Review and understand your changes as far as possible, explain the assistance when relevant, and verify results. Never commit secrets, personal builds, backups, logs containing private data or generated installers.

By submitting contributions for inclusion, you agree that they may be distributed under the project's [MIT license](LICENSE). Respect third-party licenses and the [code of conduct](CODE_OF_CONDUCT.md). Releases and published installers are managed by the maintainer; do not replace them as part of a contribution.

## Español

¡Gracias por ayudar a mejorar PoE II Build Manager! El objetivo es sencillo: organizar archivos locales de BuildPlanner y cambiar de build de forma segura.

### Por dónde empezar

- Lee el [LEEME](LEEME.md), la [guía de arquitectura](docs/ARQUITECTURA.md) y las [directrices para agentes](AGENTS.md).
- Busca [incidencias existentes](https://github.com/AaronML04/PoE2-Build-Manager/issues) antes de abrir una nueva. Usa la plantilla de error o de sugerencia.
- Debate primero los cambios importantes, especialmente los relativos a borrados, activación, actualizaciones, instalador y nuevas dependencias.
- Para cuestiones de seguridad, sigue [SECURITY.md](SECURITY.md), no una incidencia pública.

### Flujo de desarrollo

1. Crea un fork, clónalo y crea una rama a partir de `develop`.
2. Realiza un cambio concreto. Respeta la estructura Python/Tkinter y evita dependencias innecesarias.
3. Añade una prueba de regresión cuando cambie el comportamiento. Usa carpetas temporales, nunca la biblioteca o BuildPlanner real de un jugador.
4. Ejecuta `python -m unittest -q`. Para cambios gráficos en Windows con escritorio, usa la prueba descrita en la guía de arquitectura. Indica los fallos o pruebas omitidas con honestidad.
5. Actualiza los textos de interfaz y documentación en inglés y español cuando sea necesario.
6. Abre una pull request hacia `develop` y completa la plantilla.

El uso de IA es bienvenido si se hace de forma transparente. Revisa y comprende los cambios en la medida de lo posible, explica la ayuda recibida cuando sea relevante y verifica los resultados. No subas secretos, builds personales, respaldos, registros con datos privados ni instaladores generados.

Al enviar contribuciones para su inclusión, aceptas que se distribuyan bajo la [licencia MIT](LICENSE). Respeta las licencias de terceros y el [código de conducta](CODE_OF_CONDUCT.md). Las versiones y los instaladores publicados los gestiona el responsable del proyecto; no los sustituyas como parte de una contribución.
