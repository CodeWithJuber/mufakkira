#!/usr/bin/env python3
"""Pack the Mufakkira custom plugin bundle into a .kplugin zip (stdlib only).

Usage: python3 tools/pack_kplugin.py [plugin_dir] [output.kplugin]
"""
import json
import pathlib
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
ALLOWED_TOP = ("kimi.plugin.json", "locales", "skills", "assets", "README.md")


def main():
    src = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT
    dst = pathlib.Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else ROOT / "mufakkira.kplugin"
    files = []
    for item in sorted(src.rglob("*")):
        if not item.is_file():
            continue
        rel = item.relative_to(src)
        if rel.parts[0] not in ALLOWED_TOP:
            continue
        if "__pycache__" in rel.parts or item.suffix in (".pyc", ".pyo", ".db", ".sqlite3"):
            continue
        files.append((rel.as_posix(), item))
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, path in files:
            zf.write(path, arcname=name)
    print(json.dumps({"packed": str(dst), "files": len(files), "bytes": dst.stat().st_size}))


if __name__ == "__main__":
    main()
