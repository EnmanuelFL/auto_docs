from pathlib import Path

def documents(folders):
        files = [p for p in folders.iterdir() if p.is_file()]
        category = {
            ".jpg": "Imagenes",
            ".png": "Imagenes",
            ".pdf": "Documentos",
            ".docx": "Documentos"
        }
        moved = 0
        summary = {}
        for file in files:
            if file.name == Path(__file__).name:
                continue
            try:
                print(f"El archivo {file.name} es {file.suffix.lower()}")
                folder_name = category.get(file.suffix.lower(), "Otros")
                purpose_folder = folders / folder_name
                purpose_folder.mkdir(exist_ok=True)
                
                contador = 1
                purpose = purpose_folder / file.name
                while purpose.exists():
                    new_name = f"{file.stem}_{contador}{file.suffix}"
                    purpose = purpose_folder / new_name
                    contador += 1
                file.rename(purpose)
                moved += 1
                summary[folder_name] = summary.get(folder_name, 0) + 1
            except Exception as e:
                print(f"No se pudo mover {file.name}: {e}")
        for folder, amount in summary.items():
            print(f"{folder}: {amount}")

        print(f"Se han movido: {moved} archivos")

    
if __name__ == "__main__":
        documents(Path.home() / "Downloads")
        input("Presiona Enter para cerrar...")

