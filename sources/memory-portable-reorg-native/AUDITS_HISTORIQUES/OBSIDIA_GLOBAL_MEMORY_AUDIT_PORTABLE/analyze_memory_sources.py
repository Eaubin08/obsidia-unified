from pathlib import Path
from collections import defaultdict, Counter
import csv
import hashlib
import os
import re
from datetime import datetime

root = Path.home() / "Downloads" / "OBSIDIA_GLOBAL_MEMORY_AUDIT_PORTABLE"
source_report = root / "SOURCE_MATCHES.txt"
candidate_report = root / "CANDIDATE_FILES.txt"

output = root / "DEEP_ANALYSIS"
output.mkdir(exist_ok=True)

status = output / "STATUS.txt"

def log(message):
    with status.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now().isoformat()} {message}\n")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()

patterns = {
    "PHEROMONE": re.compile(
        r"pheromon|stigmerg|evaporat", re.I
    ),
    "SWARM": re.compile(
        r"fourmi|abeille|ant.colony|bee.colony|swarm", re.I
    ),
    "GRAPH_EXPLORATION": re.compile(
        r"graph.{0,35}(explor|travers|walk|search)|"
        r"(explor|travers|walk|search).{0,35}graph",
        re.I
    ),
    "PATH_REINFORCEMENT": re.compile(
        r"reinforc.{0,35}(path|edge|route|relation)|"
        r"(path|edge|route|relation).{0,35}reinforc",
        re.I
    ),
    "PATH_SELECTION": re.compile(
        r"shortest.path|best.path|path.scor|edge.weight",
        re.I
    ),
    "RELATIONAL_MEMORY": re.compile(
        r"relational.memory|memory.activation|"
        r"shared.proof|independent.proof",
        re.I
    ),
    "FRACTAL_MEMORY": re.compile(
        r"fractal.memory|memory.consolidation|arborescence",
        re.I
    ),
    "ARS_ARD": re.compile(
        r"ars.ard|OBSIDIA_TEMPORAL_ARS_ARD",
        re.I
    ),
}

records = defaultdict(lambda: {
    "matches": Counter(),
    "evidence": []
})

log("START")

current = None

with source_report.open("r", encoding="utf-8-sig", errors="replace") as f:
    for line in f:
        if line.startswith("===== "):
            current = line[6:].rsplit(" =====", 1)[0].strip()
            continue

        if not current:
            continue

        for category, pattern in patterns.items():
            if pattern.search(line):
                records[current]["matches"][category] += 1

                if len(records[current]["evidence"]) < 12:
                    records[current]["evidence"].append(
                        line.strip()[:300]
                    )

log(f"PARSED_FILES={len(records)}")

external_markers = [
    "site-packages",
    "node_modules",
    "graphiti_core",
    "donors_external",
    "agy__B15-openclaw",
    "outil__",
]

rows = []

for index, (name, data) in enumerate(records.items(), 1):

    normalized = name.replace("/", "\\").lower()
    basename = os.path.basename(normalized)

    external = any(x in normalized for x in external_markers)

    score = (
        data["matches"]["PHEROMONE"] * 8
        + data["matches"]["SWARM"] * 4
        + data["matches"]["GRAPH_EXPLORATION"] * 7
        + data["matches"]["PATH_REINFORCEMENT"] * 10
        + data["matches"]["PATH_SELECTION"] * 5
        + data["matches"]["RELATIONAL_MEMORY"] * 5
        + data["matches"]["FRACTAL_MEMORY"] * 3
        + data["matches"]["ARS_ARD"] * 5
    )

    if external:
        score -= 30

    if basename.endswith((".lean", ".json", ".yaml", ".yml")):
        source_kind = "FORMAL_OR_DATA"
    elif basename.startswith("test_") or "\\tests\\" in normalized:
        source_kind = "TEST"
    elif basename.endswith((".py", ".ts", ".js", ".rs", ".go", ".c", ".cpp")):
        source_kind = "EXECUTABLE_CANDIDATE"
    else:
        source_kind = "OTHER"

    rows.append({
        "path": name,
        "basename": basename,
        "score": score,
        "source_kind": source_kind,
        "external": external,
        "categories": "|".join(sorted(data["matches"])),
        "evidence": " | ".join(data["evidence"]),
        "sha256": "",
    })

rows.sort(key=lambda x: (-x["score"], x["path"]))

log("SCORING_COMPLETED")

# Empreintes des sources pertinentes, sans modifier les originaux.
# Les candidats sont limités à 8 000 pour maîtriser les lectures disque.
selected = [
    row for row in rows
    if not row["external"]
    and row["score"] > 0
    and row["source_kind"] in (
        "EXECUTABLE_CANDIDATE",
        "FORMAL_OR_DATA"
    )
][:8000]

for index, row in enumerate(selected, 1):
    try:
        if os.path.isfile(row["path"]):
            row["sha256"] = sha256(row["path"])
    except (OSError, PermissionError) as exc:
        row["sha256"] = "ERROR:" + type(exc).__name__

    if index % 500 == 0:
        log(f"HASHED={index}/{len(selected)}")

fields = [
    "path", "basename", "score", "source_kind",
    "external", "categories", "sha256", "evidence"
]

with (output / "RANKED_SOURCES.csv").open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

groups = defaultdict(list)

for row in selected:
    if row["sha256"] and not row["sha256"].startswith("ERROR:"):
        groups[(row["basename"], row["sha256"])].append(row)

with (output / "DEDUPLICATED_SOURCES.csv").open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.writer(f)
    writer.writerow([
        "basename", "sha256", "copies", "score",
        "categories", "representative_path"
    ])

    for (basename, digest), items in sorted(
        groups.items(),
        key=lambda x: -max(i["score"] for i in x[1])
    ):
        representative = max(items, key=lambda x: x["score"])

        writer.writerow([
            basename,
            digest,
            len(items),
            representative["score"],
            representative["categories"],
            representative["path"]
        ])

with (output / "PRIORITY_150.txt").open(
    "w", encoding="utf-8"
) as f:
    for row in [
        x for x in rows
        if not x["external"] and x["score"] > 0
    ][:150]:
        f.write(
            f"\nSCORE={row['score']} "
            f"TYPE={row['source_kind']}\n"
            f"PATH={row['path']}\n"
            f"CATEGORIES={row['categories']}\n"
            f"SHA256={row['sha256']}\n"
            f"EVIDENCE={row['evidence']}\n"
        )

log(f"TOTAL_RANKED={len(rows)}")
log(f"HASHED_FILES={len(selected)}")
log(f"UNIQUE_HASH_GROUPS={len(groups)}")
log("DEEP_ANALYSIS_COMPLETED")
