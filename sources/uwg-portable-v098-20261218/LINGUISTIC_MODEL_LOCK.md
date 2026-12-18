# UWG linguistic models V0.17

Installed only in `.venv`; models are not bundled with UWG source.

- English: `en_core_web_sm==3.8.0`
- French: `fr_core_news_sm==3.8.0`
- spaCy runtime: `3.8.18`

Provision in the isolated environment with `.venv\Scripts\python.exe scripts\prepare_environment.py` (Windows) or `.venv/bin/python scripts/prepare_environment.py` (POSIX). spaCy documents the supported pipelines and installation procedure at https://spacy.io/usage/models/, with language-specific model catalogs at https://spacy.io/models/en and https://spacy.io/models/fr. Review model package licenses and upstream terms before redistribution. The UWG reports distinguish parser-generated candidates from verified semantic facts.
