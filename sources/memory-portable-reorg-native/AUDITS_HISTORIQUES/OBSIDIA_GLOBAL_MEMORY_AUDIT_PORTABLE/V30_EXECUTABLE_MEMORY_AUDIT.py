from pathlib import Path
from collections import defaultdict
from datetime import datetime
import hashlib
import re
import csv

root = Path.home() / "Downloads" / "OBSIDIA_GLOBAL_MEMORY_AUDIT_PORTABLE"
input_file = root / "CANDIDATE_FILES.txt"
output = root / "V30_EXECUTABLE_MEMORY_AUDIT"
output.mkdir(exist_ok=True)

patterns = {
    "GRAPH_TRAVERSAL": r"\b(?:dfs|bfs|dijkstra|astar|a_star|shortest_path|find_paths|traverse_graph|graph_walk)\b",
    "PHEROMONE": r"pheromon|stigmerg|evaporation|pheromone_decay",
    "REINFORCEMENT": r"reinforc|edge_weight|path_weight|decay_rate|update_weight",
    "SWARM": r"ant_colony|bee_colony|fourmi|abeille|swarm",
    "ARS_ARD": r"\bars\b|\bard\b|arborescence|resonance",
    "FRACTAL_MEMORY": r"fractal|shared_proof|independent_proof|relation_graph",
    "MEMORY_ACTIVATION": r"memzum|memory_packet_required|memory_relevance_signal",
    "CONSOLIDATION": r"consolidat|forgetting|memory_decay|pruning",
}

compiled = {
    name: re.compile(pattern, re.IGNORECASE)
    for name, pattern in patterns.items()
}

code_ext = {
    ".py", ".ts", ".tsx", ".js", ".mjs",
    ".rs", ".go", ".c", ".cpp", ".lean"
}

excluded = (
    "node_modules", "site-packages",
    "venv", ".pytest", "__pycache__",
    "parallel_claude\\rapatriement\\corpus\\depots\\agy__",
)

definition = re.compile(
    r"^\s*(?:async\s+def|def|class|function|export\s+function|"
    r"export\s+class|pub\s+fn|fn|func|theorem|lemma)\s+",
    re.IGNORECASE
)

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            part = handle.read(1024 * 1024)
            if not part:
                break
            h.update(part)
    return h.hexdigest()

records = []
seen = {}
errors = 0

with input_file.open(encoding="utf-8-sig", errors="replace") as handle:
    paths = [line.strip() for line in handle if line.strip()]

for index, raw in enumerate(paths, 1):
    path = Path(raw)
    normalized = raw.lower().replace("/", "\\")

    if path.suffix.lower() not in code_ext:
        continue

    if any(x in normalized for x in excluded):
        continue

    try:
        if not path.is_file() or path.stat().st_size > 2_000_000:
            continue

        content = path.read_text(
            encoding="utf-8-sig", errors="replace"
        )

        lines = content.splitlines()
        matches = defaultdict(list)

        for number, line in enumerate(lines, 1):
            for category, pattern in compiled.items():
                if pattern.search(line):
                    matches[category].append(number)

        if not matches:
            continue

        sha = digest(path)

        if sha in seen:
            seen[sha]["copies"] += 1
            continue

        functions = []

        for number, line in enumerate(lines, 1):
            if definition.match(line):
                functions.append(
                    f"{number}: {line.strip()[:180]}"
                )

        executable = path.suffix.lower() != ".lean"

        categories = sorted(matches.keys())

        score = (
            15 * len(categories)
            + 5 * len(functions)
            + (20 if executable else 0)
            + (20 if "GRAPH_TRAVERSAL" in matches else 0)
            + (15 if "PHEROMONE" in matches else 0)
        )

        record = {
            "score": score,
            "sha256": sha,
            "copies": 1,
            "path": raw,
            "categories": "|".join(categories),
            "definitions": " | ".join(functions[:30]),
            "hits": sum(map(len, matches.values())),
            "candidate_executable": executable,
        }

        seen[sha] = record
        records.append(record)

    except (OSError, ValueError):
        errors += 1

records.sort(
    key=lambda x: (-x["score"], -x["hits"], x["path"])
)

fields = [
    "score", "sha256", "copies", "path",
    "categories", "definitions", "hits",
    "candidate_executable"
]

with (output / "V30_ALL_UNIQUE_CANDIDATES.csv").open(
    "w", newline="", encoding="utf-8-sig"
) as handle:
    writer = csv.DictWriter(handle, fieldnames=fields)
    writer.writeheader()
    writer.writerows(records)

with (output / "V30_PRIORITY_100.txt").open(
    "w", encoding="utf-8"
) as handle:
    for index, record in enumerate(records[:100], 1):
        handle.write(
            f"\n=== {index} SCORE={record['score']} ===\n"
            f"PATH={record['path']}\n"
            f"SHA256={record['sha256']}\n"
            f"COPIES={record['copies']}\n"
            f"CATEGORIES={record['categories']}\n"
            f"DEFINITIONS={record['definitions']}\n"
        )

with (output / "V30_STATUS.txt").open(
    "w", encoding="utf-8"
) as handle:
    handle.write(
        f"DATE={datetime.now().isoformat()}\n"
        f"INPUT_FILES={len(paths)}\n"
        f"UNIQUE_CANDIDATES={len(records)}\n"
        f"READ_ERRORS={errors}\n"
        "SOURCE_MUTATION=FALSE\n"
        "GIT_COMMIT=FALSE\n"
        "GIT_PUSH=FALSE\n"
        "KX108_AUTHORITY=UNCHANGED\n"
        "FREEZE=HOLD\n"
        "V30_SOURCE_INVENTORY_COMPLETED\n"
    )

print("V30_SOURCE_INVENTORY_COMPLETED")
print("UNIQUE_CANDIDATES=", len(records))
print("READ_ERRORS=", errors)
print("REPORT=", output)
