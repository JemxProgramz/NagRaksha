#!/usr/bin/env python3
"""
Manifest script: produces a CSV (path, source, licence, observation_id, group_label)
Scans image directories and creates a manifest for training data.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
from typing import Dict, List, Optional

# Group labels as agreed with faculty (Week 1)
GROUP_LABELS = [
    "cobra_type",
    "krait_type",
    "russells_viper",
    "saw_scaled_viper",
    "pit_viper",
    "other_venomous",
    "not_a_snake"
]

# Source configurations: map source name -> (root_path, licence)
SOURCES = {
    "snake_clef_2023": {
        "path": "data/raw/snake_clef_2023",
        "licence": "CC-BY-4.0",
        "group_field": "class_name"  # field in metadata to map to group
    },
    "india_biodiversity": {
        "path": "data/raw/india_biodiversity",
        "licence": "CC-BY-4.0",
        "group_field": "species"
    },
    "wildlife_institute": {
        "path": "data/raw/wildlife_institute",
        "licence": "Custom (research use)",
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


def map_to_group(source_label: str) -> Optional[str]:
    """Map a source-specific label to our standard group label."""
    source_label_lower = source_label.lower().strip()
    
    # Direct match
    if source_label in LABEL_MAP:
        return LABEL_MAP[source_label]
    if source_label_lower in LABEL_MAP:
        return LABEL_MAP[source_label_lower]
    
    # Partial match for genus/species
    for key, group in LABEL_MAP.items():
        if key.lower() in source_label_lower or source_label_lower in key.lower():
            return group
    
    return None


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
    root = Path(config["path"])
    
    if not root.exists():
        print(f"Warning: Source path {root} does not exist, skipping")
        return rows
    
    # Look for metadata file (CSV or JSON)
    metadata = {}
    for meta_file in root.glob("*.csv"):
        try:
            import pandas as pd
            df = pd.read_csv(meta_file)
            for _, row in df.iterrows():
                # Assume columns: file_name, label, observation_id
                file_name = row.get("file_name") or row.get("filename") or row.get("image")
                label = row.get("label") or row.get("class") or row.get("species")
                obs_id = row.get("observation_id") or row.get("id") or row.get("obs_id")
                if file_name:
                    metadata[file_name] = {"label": label, "observation_id": obs_id}
            print(f"Loaded metadata from {meta_file}: {len(metadata)} entries")
            break
        except Exception as e:
            print(f"Could not load CSV metadata: {e}")
    
    for meta_file in root.glob("*.json"):
        try:
            with open(meta_file) as f:
                data = json.load(f)
            # Handle different JSON structures
            if isinstance(data, list):
                for item in data:
                    file_name = item.get("file_name") or item.get("filename")
                    label = item.get("label") or item.get("class")
                    obs_id = item.get("observation_id") or item.get("id")
                    if file_name:
                        metadata[file_name] = {"label": label, "observation_id": obs_id}
            elif isinstance(data, dict) and "images" in data:
                for item in data["images"]:
                    file_name = item.get("file_name")
                    label = item.get("label")
                    obs_id = item.get("observation_id")
                    if file_name:
                        metadata[file_name] = {"label": label, "observation_id": obs_id}
            print(f"Loaded metadata from {meta_file}: {len(metadata)} entries")
            break
        except Exception as e:
            print(f"Could not load JSON metadata: {e}")
    
    # Scan image files
    image_extensions = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff"}
    for img_path in root.rglob("*"):
        if img_path.suffix.lower() not in image_extensions:
            continue
        
        rel_path = img_path.relative_to(root)
        file_name = img_path.name
        
        # Get metadata
        meta = metadata.get(file_name, {})
        label = meta.get("label", "")
        obs_id = meta.get("observation_id", f"{source_name}_{hashlib.md5(str(rel_path).encode()).hexdigest()[:8]}")
        
        # Map to group
        group = map_to_group(label) if label else None
        if not group:
            # Try parent directory name
            group = map_to_group(img_path.parent.name)
        
        if not group:
            print(f"Warning: Could not determine group for {rel_path} (label: {label}), skipping")
            continue
        
        rows.append({
            "path": str(rel_path),
            "source": source_name,
            "licence": config["licence"],
            "observation_id": str(obs_id),
            "group_label": group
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
    
    # Write CSV
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["path", "source", "licence", "observation_id", "group_label"])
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