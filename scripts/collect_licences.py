"""Count recorded per-image licences without claiming independent verification."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("data/manifest.csv"))
    parser.add_argument("--output", type=Path, default=Path("data_licences.json"))
    args = parser.parse_args()
    counts = defaultdict(Counter)
    with args.manifest.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            source, licence = row["source"].strip(), row["licence"].strip()
            if not source or not licence:
                parser.error("Missing source or licence")
            counts[source][licence] += 1
    if not counts:
        parser.error("Empty manifest")
    sources = {name: {"licences": licences, "count": sum(licences.values())}
               for name, licences in counts.items()}
    args.output.write_text(json.dumps({"sources": sources}, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
