"""Interactive, reversible cleanup of the local test library."""
from manager import Manager

def main():
    m=Manager()
    print("RESTABLECER POE II BUILD MANAGER")
    print("Se guardara un respaldo de la biblioteca antes de vaciarla.")
    print("Biblioteca:",m.library)
    print("BuildPlanner:",m.game)
    print("Grupos:",len(m.groups()),"| Copias gestionadas:",m.active_count(),"| Externas:",len(m.existing_builds()))
    if input("Continuar con el restablecimiento? [s/N]: ").strip().lower()!="s":
        print("Cancelado.");return 0
    external=input("Guardar y retirar TAMBIEN todos los .build externos de BuildPlanner? [s/N]: ").strip().lower()=="s"
    backup,removed=m.reset_library(archive_external=external)
    print("Biblioteca vacia. Archivos retirados del juego:",len(removed))
    print("Respaldo recuperable:",backup)
    if m.game_builds():
        print("Todavia hay",len(m.game_builds()),"archivos .build en la carpeta del juego.")
    return 0

if __name__=="__main__":
    try:raise SystemExit(main())
    except (OSError,ValueError) as e:
        print("No se completo el restablecimiento:",e)
        raise SystemExit(1)
