#!/usr/bin/env python3
"""Descomprime los .zip que OSMTracker sube a la raiz del repositorio.

El autor se toma de quien subio el zip (segun git).
"""
import re
import subprocess
import unicodedata
import zipfile
from pathlib import Path

ALLOWED = {".gpx", ".jpg", ".jpeg", ".png", ".3gp", ".amr", ".m4a",
           ".mp3", ".wav", ".ogg"}


def safe_name(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9_-]+", "_", text).strip("_") or "captura"


def uploader(path):
    r = subprocess.run(
        ["git", "log", "--diff-filter=AM", "-1", "--format=%an", "--", path.name],
        capture_output=True, text=True)
    return r.stdout.strip()


def main():
    for zip_path in sorted(Path(".").glob("*.zip")):
        try:
            with zipfile.ZipFile(zip_path) as z:
                files = [i for i in z.infolist()
                         if not i.is_dir() and Path(i.filename).suffix.lower() in ALLOWED]
                if not any(i.filename.lower().endswith(".gpx") for i in files):
                    print(f"Se omite {zip_path}: no contiene GPX")
                    continue
                base = safe_name(zip_path.stem)
                dest = Path("data/raw") / base
                n = 1
                while dest.exists():
                    n += 1
                    dest = Path("data/raw") / f"{base}_{n}"
                dest.mkdir(parents=True)
                for i in files:
                    # solo el nombre del archivo: evita rutas fuera de la carpeta
                    (dest / Path(i.filename).name).write_bytes(z.read(i))
        except zipfile.BadZipFile:
            print(f"Se omite {zip_path}: no es un zip valido")
            continue
        author = uploader(zip_path)
        if author:
            (dest / "autor.txt").write_text(author + "\n", encoding="utf-8")
        zip_path.unlink()
        print(f"{zip_path} -> {dest}")


if __name__ == "__main__":
    main()
