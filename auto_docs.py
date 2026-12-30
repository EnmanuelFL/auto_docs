"""Organizador automático de archivos para la carpeta de Descargas.

Clasifica los archivos sueltos en subcarpetas según su extensión,
reclasifica archivos antiguos de ``Otros/``, ignora descargas en curso
y guarda un historial de cada ejecución en ``registro.log``.
"""

from datetime import datetime
from pathlib import Path
import shutil
import sys

CATEGORIES = {
    ".jpg": "Imagenes",
    ".jpeg": "Imagenes",
    ".png": "Imagenes",
    ".gif": "Imagenes",
    ".webp": "Imagenes",
    ".svg": "Imagenes",
    ".pdf": "Documentos",
    ".docx": "Documentos",
    ".doc": "Documentos",
    ".txt": "Documentos",
    ".xlsx": "Documentos",
    ".csv": "Documentos",
    ".pptx": "Documentos",
    ".zip": "Comprimidos",
    ".rar": "Comprimidos",
    ".7z": "Comprimidos",
    ".mp4": "Videos",
    ".mkv": "Videos",
    ".avi": "Videos",
    ".mov": "Videos",
    ".mp3": "Audio",
    ".wav": "Audio",
    ".flac": "Audio",
    ".exe": "Instaladores",
    ".msi": "Instaladores",
}

# Extensiones temporales de navegadores para no interrumpir descargas activas.
IGNORED_EXTENSIONS = {".crdownload", ".part", ".tmp", ".opdownload"}

# Archivos propios del sistema o del script que no deben moverse.
IGNORED_FILES = {"desktop.ini", "thumbs.db", ".ds_store", "registro.log"}


def write_log(log_path: Path, message: str):
    """Añade una línea con fecha y hora al archivo de historial."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with log_path.open("a", encoding="utf-8") as log_file:
        log_file.write(f"[{timestamp}] {message}\n")


def documents(base_folder: Path | None = None):
    """Organiza los archivos de ``base_folder`` (por defecto, Downloads)."""
    if base_folder is None:
        base_folder = Path.home() / "Downloads"

    if not base_folder.exists():
        print(f"La carpeta no existe: {base_folder}")
        return

    log_path = base_folder / "registro.log"
    movidos = 0
    omitidos = 0
    errores = 0

    files = [p for p in base_folder.iterdir() if p.is_file()]

    # También revisa Otros/ para reclasificar archivos si se añaden nuevas extensiones.
    otros_folder = base_folder / "Otros"
    if otros_folder.is_dir():
        files.extend(p for p in otros_folder.iterdir() if p.is_file())

    script_path = Path(__file__).resolve()
    for file in files:
        # Evita mover el propio script si se ejecuta dentro de la carpeta objetivo.
        if file.resolve() == script_path:
            continue

        ext = file.suffix.lower()

        if file.name.lower() in IGNORED_FILES or ext in IGNORED_EXTENSIONS:
            omitidos += 1
            continue

        folder_name = CATEGORIES.get(ext, "Otros")
        dest_folder = base_folder / folder_name

        # Si ya está en Otros/ y sigue sin categoría conocida, no lo toca ni renombra.
        if file.parent == dest_folder:
            continue

        dest_folder.mkdir(exist_ok=True)

        # Añade sufijo numérico (_1, _2...) para no sobrescribir archivos existentes.
        contador = 1
        dest_path = dest_folder / file.name
        while dest_path.exists():
            new_name = f"{file.stem}_{contador}{file.suffix}"
            dest_path = dest_folder / new_name
            contador += 1

        try:
            # shutil.move funciona incluso si origen y destino están en distintos discos.
            shutil.move(str(file), str(dest_path))
            movidos += 1
            msg = f"Movido: {file.name} -> {folder_name}/{dest_path.name}"
            print(msg)
            write_log(log_path, msg)
        except OSError as e:
            errores += 1
            msg = f"Error al mover {file.name}: {e}"
            print(msg)
            write_log(log_path, msg)

    resumen = f"Resumen -> Movidos: {movidos} | Omitidos: {omitidos} | Errores: {errores}"
    print(resumen)
    write_log(log_path, resumen)


if __name__ == "__main__":
    documents()
    # --auto omite la pausa para ejecuciones programadas en segundo plano.
    if "--auto" not in sys.argv:
        input("Presiona Enter para cerrar...")
