#!/usr/bin/env python3
"""Pack a Kimi plugin directory into a .kplugin ZIP archive (pure stdlib).

Usage: python3 tools/pack_kplugin.py [bundle_dir]
Default bundle_dir: repository root containing kimi.plugin.json.
Excludes .git, __pycache__, .mufakkira, SQLite DBs and tests/docs/tools dev extras? No — keeps
only plugin payload paths (kimi.plugin.json, locales/, skills/, assets/, README.md) so .kplugin stays clean.
"""

import json
import os
import sys
import zipfile

ALLOWED_TOP = ("kimi.plugin.json", "locales", "skills", "assets", "README.md")


def main():
    root = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if not os.path.isfile(os.path.join(root, "kimi.plugin.json")):
        raise SystemExit(f"No kimi.plugin.json in {root}")
    out = root.rstrip(os.sep) + ".kplugin"
    files = []
    for top in ALLOWED_TOP:
        full = os.path.join(root, top)
        if not os.path.exists(full):
            continue
        if os.path.isfile(full):
            files.append((full, top))
        else:
            for r, dirs, fs in os.walk(full):
                dirs[:] = sorted(d for d in dirs if d != "__pycache__")
                for f in sorted(fs):
                    if f.endswith((".pyc", ".db", ".sqlite3")):
                        continue
                    p = os.path.join(r, f)
                    rel = os.path.relpath(p, root).replace(os.sep, "/")
                    files.append((p, rel))
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for src, arc in sorted(files, key=lambda x: x[1]):
            zf.write(src, arc)
    print(json.dumps({"packed": out, "files": len(files), "bytes": os.path.getsize(out)}))


if __name__ == "__main__":
    main()
