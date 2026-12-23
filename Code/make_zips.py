"""Builds the zip files that App Lab imports. Run again after changing any code:

    py make_zips.py
"""
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP = {"tests", "data", ".cache", "__pycache__"}     # PC-only files, and files that belong to the board

for app in ("hardware-test", "hawkins-terminal"):
    out = HERE / f"{app}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted((HERE / app).rglob("*")):
            rel = f.relative_to(HERE)
            if f.is_file() and not SKIP & set(rel.parts):
                z.write(f, rel.as_posix())
                print(rel.as_posix())
    print("->", out, "\n")
