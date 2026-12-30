"""Organizador automático de archivos para la carpeta de Descargas.

Este script recorre los archivos sueltos de una carpeta objetivo (por defecto,
``Downloads`` del usuario) y los mueve a subcarpetas según su extensión.

Características principales:
    - Clasificación por tipo (imágenes, documentos, comprimidos, videos, audio e instaladores).
    - Reclasificación automática de archivos que hubieran caído antes en ``Otros/``.
    - Protección contra descargas en curso (``.crdownload``, ``.part``, ``.tmp``, etc.).
    - Renombrado seguro con sufijos ``_1``, ``_2``... para no sobrescribir archivos.
    - Registro histórico de movimientos y errores en ``registro.log``.
    - Pausa interactiva al finalizar (desactivable pasando el flag ``--auto``).
"""

from datetime import datetime
from pathlib import Path
import shutil
import sys

# Mapeo de extensión (siempre en minúsculas y con punto) -> carpeta destino.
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

# Extensiones temporales creadas por navegadores mientras una descarga sigue activa.
IGNORED_EXTENSIONS = {".crdownload", ".part", ".tmp", ".opdownload"}

# Nombres exactos (en minúsculas) de archivos del sistema o del propio log que no se deben mover.
IGNORED_FILES = {"desktop.ini", "thumbs.db", ".ds_store", "registro.log"}


def write_log(log_path: Path, message: str):
    """Registra un evento con marca de tiempo en el archivo de historial.

    Args:
        log_path: Ruta completa al archivo ``registro.log``.
        message: Texto descriptivo del movimiento, error o resumen a guardar.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # Se abre en modo "a" (append) para conservar el historial de ejecuciones anteriores.
    with log_path.open("a", encoding="utf-8") as log_file:
        log_file.write(f"[{timestamp}] {message}\n")


def documents(base_folder: Path | None = None):
    """Organiza los archivos de ``base_folder`` clasificándolos en subcarpetas.

    Args:
        base_folder: Carpeta a ordenar. Si es ``None``, usa ``~/Downloads``.
    """
    # 1. Resolver carpeta objetivo y validar que exista antes de leerla.
    if base_folder is None:
        base_folder = Path.home() / "Downloads"

    if not base_folder.exists():
        print(f"La carpeta no existe: {base_folder}")
        return

    log_path = base_folder / "registro.log"

    # Contadores para mostrar el balance final al usuario y guardarlo en el log.
    movidos = 0
    omitidos = 0
    errores = 0

    # 2. Recopilar solo archivos (se ignoran carpetas como Imagenes/, Documentos/, etc.).
    files = [p for p in base_folder.iterdir() if p.is_file()]

    # También revisa Otros/ para reclasificar archivos si en el futuro se añaden nuevas extensiones.
    otros_folder = base_folder / "Otros"
    if otros_folder.is_dir():
        files.extend(p for p in otros_folder.iterdir() if p.is_file())

    # Ruta absoluta del propio script para evitar que se mueva a sí mismo.
    script_path = Path(__file__).resolve()

    # 3. Procesar cada archivo individualmente.
    for file in files:
        if file.resolve() == script_path:
            continue

        # Normalizar extensión a minúsculas para coincidir con CATEGORIES e IGNORED_EXTENSIONS.
        ext = file.suffix.lower()

        # Saltar descargas en curso y archivos internos del sistema o del historial.
        if file.name.lower() in IGNORED_FILES or ext in IGNORED_EXTENSIONS:
            omitidos += 1
            continue

        # Determinar carpeta destino (si la extensión no es conocida, va a "Otros").
        folder_name = CATEGORIES.get(ext, "Otros")
        dest_folder = base_folder / folder_name

        # Si el archivo ya estaba en Otros/ y sigue sin categoría, no lo toca ni renombra.
        if file.parent == dest_folder:
            continue

        # Crear la subcarpeta destino si todavía no existe.
        dest_folder.mkdir(exist_ok=True)

        # 4. Evitar colisiones: si ya existe un archivo con el mismo nombre, añade _1, _2...
        contador = 1
        dest_path = dest_folder / file.name
        while dest_path.exists():
            new_name = f"{file.stem}_{contador}{file.suffix}"
            dest_path = dest_folder / new_name
            contador += 1

        # 5. Mover el archivo de forma segura (un fallo aquí no detiene los demás archivos).
        try:
            # shutil.move soporta mover tanto en el mismo disco como entre unidades distintas.
            shutil.move(str(file), str(dest_path))
            movidos += 1
            msg = f"Movido: {file.name} -> {folder_name}/{dest_path.name}"
            print(msg)
            write_log(log_path, msg)
        except OSError as e:
            # Captura errores del sistema (ej. archivo abierto o bloqueado por otro programa).
            errores += 1
            msg = f"Error al mover {file.name}: {e}"
            print(msg)
            write_log(log_path, msg)

    # 6. Imprimir y guardar el resumen final de la ejecución.
    resumen = f"Resumen -> Movidos: {movidos} | Omitidos: {omitidos} | Errores: {errores}"
    print(resumen)
    write_log(log_path, resumen)


if __name__ == "__main__":
    documents()
    # Si se ejecuta manualmente (doble clic), pausa para poder leer el resumen;
    # en tareas programadas se pasa --auto para cerrar sin esperar teclado.
    if "--auto" not in sys.argv:
        input("Presiona Enter para cerrar...")
