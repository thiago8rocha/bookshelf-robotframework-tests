import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ["base", "resources", "tests", "environment.resource"]
BASELINE = ROOT / "scripts" / "conventions-baseline.json"

# Robot keyword names ignore case, spaces and underscores, and may carry the library prefix.
SLEEP = re.compile(r"(?:^|\t| {2,})(?:builtin\.)?s_?l_?e_?e_?p(?=\t| {2,}|$)", re.IGNORECASE)


def robot_files():
    for source in SOURCES:
        path = ROOT / source
        if path.is_file():
            yield path
        elif path.is_dir():
            yield from (p for p in sorted(path.rglob("*")) if p.suffix in {".robot", ".resource"})


def main():
    allowed = json.loads(BASELINE.read_text())["no-sleep"]
    hits = {}
    for path in robot_files():
        key = path.relative_to(ROOT).as_posix()
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("#"):
                continue
            if SLEEP.search(line):
                hits.setdefault(key, []).append(f"{key}:{number}: {line.strip()}")

    failures = [
        f"{key}: {len(lines)} found, {allowed.get(key, 0)} allowed\n  " + "\n  ".join(lines)
        for key, lines in hits.items()
        if len(lines) > allowed.get(key, 0)
    ]
    stale = [
        f"{key}: {len(hits.get(key, []))} found, baseline allows {limit}; lower it"
        for key, limit in allowed.items()
        if len(hits.get(key, [])) < limit
    ]

    if stale:
        print("Baseline can be tightened:\n" + "\n".join(stale) + "\n")
    if failures:
        print("New Sleep calls break the AGENTS.md conventions; use Wait For Elements State:\n" + "\n".join(failures), file=sys.stderr)
        return 1
    print("Conventions check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
