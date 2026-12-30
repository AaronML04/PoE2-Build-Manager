"""Collect redistribution notices from the exact Windows build environment."""
import importlib.metadata as metadata
from pathlib import Path
import sys

out = Path("THIRD_PARTY_NOTICES.txt")
parts = [
    "PoE II Build Manager — third-party notices\n"
    "Python, Tcl/Tk, tkinterdnd2 (including TkDND) and the PyInstaller "
    "bootloader retain their respective licenses.\n"
    "Python: https://docs.python.org/3/license.html\n"
    "Tcl/Tk: https://www.tcl.tk/software/tcltk/license.html\n"
    "tkinterdnd2: https://pypi.org/project/tkinterdnd2/\n"
    "TkDND: https://github.com/petasis/tkdnd\n"
    "PyInstaller: https://pyinstaller.org/en/stable/license.html\n"
    "Installer technology: https://jrsoftware.org/isinfo.php\n"
]
seen = set()

def append(path, label):
    path = Path(path)
    if path.is_file() and path.stat().st_size <= 2_000_000:
        data = path.read_text(encoding="utf-8", errors="replace")
        if data and data not in seen:
            seen.add(data)
            parts.append(f"\n--- {label} ---\n{data}\n")

def notice_name(path):
    name = Path(path).name.lower()
    return name.startswith(("license", "licence", "copying", "notice", "copyright"))

root = Path(sys.base_prefix)
append(root / "LICENSE.txt", "Python")
for path in (root / "tcl").rglob("*"):
    if notice_name(path):
        append(path, "Tcl/Tk: " + path.name)

for dist in metadata.distributions():
    name = dist.metadata.get("Name", "Unknown")
    for path in dist.files or []:
        if notice_name(path):
            append(dist.locate_file(path), f"{name} {dist.version}: {path}")
out.write_text("\n".join(parts), encoding="utf-8")
