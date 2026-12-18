"""Install UWG in its active virtual environment and provision the small spaCy pipelines."""
from __future__ import annotations
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

if sys.prefix == sys.base_prefix:
    raise SystemExit("Refusing global install. Activate the UWG .venv and rerun with its Python.")

def run(*args: str) -> None:
    subprocess.run([sys.executable, *args], check=True, cwd=ROOT)

print(f"UWG interpreter: {sys.executable}")
run("-m", "pip", "install", "-r", "requirements-runtime.lock")
run("-m", "pip", "install", "-r", "requirements-dev.lock")
run("-m", "pip", "install", "-e", ".")
for model in ("en_core_web_sm", "fr_core_news_sm"):
    run("-m", "spacy", "download", model)
run("-m", "pip", "check")
