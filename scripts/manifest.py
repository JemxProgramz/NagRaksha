#!/usr/bin/env python3
"""
Manifest script: produces a CSV (path, source, licence, observation_id, group_label)
Scans image directories and creates a manifest for training data.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from dedup import image_files
from typing import Dict, List, Optional

# Group labels for the development pipeline
GROUP_LABELS = [
    "cobra_type",
    "krait_type",
    "russells_viper",
    "saw_scaled_viper",
    "pit_viper",
    "other_venomous",
    "not_a_snake"
]

# Source configurations: per-photo licences come from metadata
SOURCES = {
    "snake_clef_2023": {
        "path": "data/raw/snake_clef_2023",
        "group_field": "class_name"  # field in metadata to map to group
    },
    "india_biodiversity": {
        "path": "data/raw/india_biodiversity",
        "group_field": "species"
    },
    "wildlife_institute": {
        "path": "data/raw/wildlife_institute",
        "group_field": "label"
    }
}

# Mapping from source-specific labels to our group labels
LABEL_MAP = {
    # Cobra type
    "Naja naja": "cobra_type",
    "Naja kaouthia": "cobra_type",
    "Naja oxiana": "cobra_type",
    "cobra": "cobra_type",
    "indian_cobra": "cobra_type",
    "monocled_cobra": "cobra_type",
    # Krait type
    "Bungarus caeruleus": "krait_type",
    "Bungarus fasciatus": "krait_type",
    "common_krait": "krait_type",
    "banded_krait": "krait_type",
    # Russell's viper
    "Daboia russelii": "russells_viper",
    "russells_viper": "russells_viper",
    # Saw-scaled viper
    "Echis carinatus": "saw_scaled_viper",
    "saw_scaled_viper": "saw_scaled_viper",
    # Pit viper
    "Trimeresurus": "pit_viper",
    "Craspedocephalus": "pit_viper",
    "pit_viper": "pit_viper",
    "hump_nosed_viper": "pit_viper",
    # Other venomous
    "venomous": "other_venomous",
    # Non-snake
    "lizard": "not_a_snake",
    "legless_lizard": "not_a_snake",
    "rope": "not_a_snake",
    "worm": "not_a_snake",
    "not_snake": "not_a_snake"
}


LABEL_MAP = {key.casefold(): value for key, value in LABEL_MAP.items()}
LABEL_MAP.update({label: label for label in GROUP_LABELS})


def map_to_group(source_label: str) -> Optional[str]:
    return LABEL_MAP.get((source_label or "").strip().casefold())


def compute_file_hash(filepath: Path) -> str:
    """Compute SHA256 hash of a file."""
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def scan_source(source_name: str, config: Dict) -> List[Dict]:
    """Scan a single source directory and return manifest rows."""
    rows = []
    root = Path(config["path"]).resolve()
    
    if not root.exists():
        print(f"Warning: Source path {root} does not exist, skipping")
        return rows
    
    metadata = {}
    for file in sorted(root.iterdir()):
        if file.suffix.lower() not in {".csv", ".json"}:
            continue
        with file.open(encoding="utf-8-sig", newline="") as f:
            records = csv.DictReader(f) if file.suffix.lower() == ".csv" else json.load(f)
            if isinstance(records, dict):
                records = records.get("images", [])
            for record in records:
                name = record.get("file_name") or record.get("filename") or record.get("image")
                if not name:
                    continue
                key = Path(name.replace("\\", "/"))
                if key in metadata:
                    raise ValueError(f"Ambiguous metadata for {key}")
                metadata[key] = record

    for image in image_files(root):
        path = image.relative_to(root)
        meta = metadata.get(path, {})
        group = map_to_group(meta.get(config["group_field"]))
        obs_id = str(meta.get("observation_id") or meta.get("obs_id") or "").strip()
        licence = str(meta.get("licence") or meta.get("license") or "").strip()
        if not group or obs_id.lower() in {"", "nan", "none", "null"} or not licence:
            print(f"Skipping {path}: missing label, observation ID or licence")
            continue
        rows.append({
            "path": path.as_posix(), "source": source_name, "licence": licence,
            "observation_id": obs_id, "group_label": group, "sha256": compute_file_hash(image)
        })
    return rows


def main():
    parser = argparse.ArgumentParser(description="Generate manifest CSV from image sources")
    parser.add_argument("--output", "-o", default="data/manifest.csv", help="Output CSV path")
    parser.add_argument("--sources", nargs="+", choices=list(SOURCES.keys()), help="Sources to include")
    args = parser.parse_args()
    
    all_rows = []
    sources_to_process = args.sources if args.sources else list(SOURCES.keys())
    
    for source_name in sources_to_process:
        config = SOURCES[source_name]
        print(f"\nScanning {source_name}...")
        rows = scan_source(source_name, config)
        print(f"  Found {len(rows)} images")
        all_rows.extend(rows)
    
    if not all_rows:
        parser.error("No eligible photos. Existing manifest left unchanged.")
    # Write CSV
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["path", "source", "licence", "observation_id", "group_label", "sha256"])
        writer.writeheader()
        writer.writerows(all_rows)
    
    print(f"\nManifest written to {output_path}: {len(all_rows)} total rows")
    
    # Print group distribution
    from collections import Counter
    group_counts = Counter(r["group_label"] for r in all_rows)
    print("\nGroup distribution:")
    for group, count in sorted(group_counts.items()):
        print(f"  {group}: {count}")
    
    # Print source distribution
    source_counts = Counter(r["source"] for r in all_rows)
    print("\nSource distribution:")
    for source, count in sorted(source_counts.items()):
        print(f"  {source}: {count}")


if __name__ == "__main__":
    main()
