"""brody/__main__.py — Point d'entrée exécutable via `python -m brody`."""
from __future__ import annotations

import sys

from brody.runtime_cli import main

if __name__ == "__main__":
    sys.exit(main())
