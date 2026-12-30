# Auto Docs — Organizador automático de Descargas

Herramienta sencilla en Python para mantener ordenada tu carpeta de **Descargas** (`Downloads`) con un solo clic, sin borrar nada ni romper descargas que estén en curso.

---

## ¿Para qué sirve?

Con el tiempo, la carpeta de Descargas se llena de fotos, PDFs, instaladores y archivos comprimidos mezclados.  
**Auto Docs** revisa esa carpeta y coloca cada archivo dentro de su carpeta correspondiente:

| Carpeta que crea | Archivos que guarda dentro |
| :--- | :--- |
| **Imagenes** | `.jpg`, `.jpeg`, `.png`, `.gif`, `.webp`, `.svg` |
| **Documentos** | `.pdf`, `.docx`, `.doc`, `.txt`, `.xlsx`, `.csv`, `.pptx` |
| **Comprimidos** | `.zip`, `.rar`, `.7z` |
| **Videos** | `.mp4`, `.mkv`, `.avi`, `.mov` |
| **Audio** | `.mp3`, `.wav`, `.flac` |
| **Instaladores** | `.exe`, `.msi` |
| **Otros** | Cualquier otro tipo de archivo no incluido arriba |

Además:
- **No rompe descargas a medias:** ignora archivos temporales de navegadores (`.crdownload`, `.part`, `.tmp`, `.opdownload`).
- **No sobrescribe archivos:** si ya existe un archivo con el mismo nombre, añade `_1`, `_2`, etc.
- **Reclasifica `Otros/`:** si en una versión anterior cayó algún `.exe` o `.msi` en `Otros`, al volver a ejecutarlo lo mueve a `Instaladores`.
- **Guarda un historial:** anota todo lo que movió con fecha y hora en `Downloads/registro.log`.

---

## Qué necesitas antes de usarlo

Solo necesitas tener **Python 3** instalado en tu ordenador (no requiere instalar librerías externas):
1. Descárgalo desde [python.org](https://www.python.org/downloads/).
2. Al instalarlo en Windows, marca la casilla **"Add Python to PATH"**.

---

## Cómo usarlo (sin saber programar)

### Opción 1: Haciendo doble clic (la más fácil)
1. Haz doble clic sobre el archivo **`auto_docs.py`**.
2. Se abrirá una ventana negra mostrando qué archivos se movieron y un resumen final.
3. Pulsa **Enter** para cerrar la ventana.

### Opción 2: Desde la terminal (PowerShell o CMD)
Abre una terminal en la carpeta del proyecto y ejecuta:
```bash
py auto_docs.py
```

### Opción 3: Que se ejecute solo en Windows
Si quieres que Windows ordene tus descargas automáticamente todos los días (por ejemplo a las 20:00), ejecuta una vez en PowerShell:
```powershell
schtasks /create /tn "AutoDocsOrganizador" /tr "py \"RUTA\COMPLETA\auto_docs.py\" --auto" /sc daily /st 20:00
```
*(La opción `--auto` hace que no espere a que pulses Enter al terminar).*
