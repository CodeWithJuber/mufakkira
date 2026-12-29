#!/usr/bin/env python3
"""Mufakkira CLI entry point — invoke with `python3 <path-to-this-file> <command>`.

Pure Python standard library. Always prints JSON to stdout (or raw Markdown/Mermaid
for `report --format markdown|mermaid`).
"""

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from mufakkira_pkg.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
