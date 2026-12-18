
from pathlib import Path
import hashlib
import json

root = Path(__file__).resolve().parent

manifest = json.loads(
    (root / "PORTABLE_RUNTIME_MANIFEST.json").read_text(
        encoding="utf-8"
    )
)

missing = []
divergent = []
verified = 0

for row in manifest["files"]:

    path = root / row["path"]

    if not path.resolve().is_relative_to(root):

        raise RuntimeError("MANIFEST_PATH_ESCAPE")

    if not path.is_file():

        missing.append(row["path"])
        continue

    h = hashlib.sha256()

    with path.open("rb") as stream:

        for chunk in iter(
            lambda: stream.read(1024 * 1024),
            b"",
        ):

            h.update(chunk)

    if h.hexdigest() != row["sha256"]:

        divergent.append(row["path"])
        continue

    verified += 1

print("PORTABLE_FILES_VERIFIED=" + str(verified))
print("PORTABLE_FILES_MISSING=" + str(len(missing)))
print("PORTABLE_FILES_DIVERGENT=" + str(len(divergent)))

for path in missing:
    print("MISSING=" + path)

for path in divergent:
    print("DIVERGENT=" + path)

print("FUNCTIONAL_RUNTIME_VALIDATION=NOT_PERFORMED")
print("FREEZE=HOLD")

raise SystemExit(1 if missing or divergent else 0)
