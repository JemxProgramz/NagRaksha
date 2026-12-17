#!/usr/bin/env python3
"""
Split script: observation-level 70/15/15 split with assertion that no observation appears in two splits.
"""
import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple


def load_manifest(manifest_path: Path) -> List[Dict]:
    """Load manifest CSV."""
    rows = []
    with open(manifest_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


def save_manifest(rows: List[Dict], output_path: Path, fields: list[str]):
    """Save manifest CSV."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = output_path.with_suffix(".tmp")
    with open(temp_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    temp_path.replace(output_path)


def split_by_observation(
    rows: List[Dict],
    train_ratio: float = 0.7,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    seed: int = 42
) -> Tuple[List[Dict], List[Dict], List[Dict]]:
    """
    Split data by observation_id to ensure no observation appears in multiple splits.
    """
    ratios = train_ratio, val_ratio, test_ratio
    if not all(0 < ratio < 1 for ratio in ratios) or abs(sum(ratios) - 1.0) >= 1e-6:
        raise ValueError("All three ratios must be positive and sum to 1.0.")
    if not rows:
        raise ValueError("Manifest contains no image rows.")
    
    # Group by observation_id
    obs_to_rows: Dict[str, List[Dict]] = defaultdict(list)
    for row in rows:
        obs_id = (row.get("observation_id") or "").strip()
        if not obs_id or obs_id.lower() in {"none", "null", "nan"}:
            raise ValueError(f"Missing observation ID for {row.get('path', '<unknown path>')}.")
        row["observation_id"] = obs_id
        obs_to_rows[obs_id].append(row)
    
    print(f"Total observations: {len(obs_to_rows)}")
    print(f"Total images: {len(rows)}")
    
    # Get unique observation IDs
    obs_ids = sorted(obs_to_rows)
    
    # Shuffle with fixed seed
    random.Random(seed).shuffle(obs_ids)
    
    # Calculate split sizes
    n_total = len(obs_ids)
    n_train = int(n_total * train_ratio)
    n_val = int(n_total * val_ratio)
    # Test gets the remainder
    if min(n_train, n_val, n_total - n_train - n_val) == 0:
        raise ValueError("Too few observations for three nonempty splits at these ratios.")
    
    train_obs = set(obs_ids[:n_train])
    val_obs = set(obs_ids[n_train:n_train + n_val])
    test_obs = set(obs_ids[n_train + n_val:])
    
    # Verify no overlap
    assert train_obs.isdisjoint(val_obs), "Train and val overlap!"
    assert train_obs.isdisjoint(test_obs), "Train and test overlap!"
    assert val_obs.isdisjoint(test_obs), "Val and test overlap!"
    
    # Assign rows to splits
    train_rows = []
    val_rows = []
    test_rows = []
    
    for row in rows:
        obs_id = row["observation_id"]
        if obs_id in train_obs:
            train_rows.append(row)
        elif obs_id in val_obs:
            val_rows.append(row)
        elif obs_id in test_obs:
            test_rows.append(row)
        else:
            raise ValueError(f"Observation {obs_id} not assigned to any split")
    
    print(f"\nSplit sizes:")
    print(f"  Train: {len(train_obs)} observations, {len(train_rows)} images ({len(train_rows)/len(rows)*100:.1f}%)")
    print(f"  Val:   {len(val_obs)} observations, {len(val_rows)} images ({len(val_rows)/len(rows)*100:.1f}%)")
    print(f"  Test:  {len(test_obs)} observations, {len(test_rows)} images ({len(test_rows)/len(rows)*100:.1f}%)")
    
    return train_rows, val_rows, test_rows


def identities(rows):
    ids = set()
    hashes = set()
    for row in rows:
        obs = (row.get("observation_id") or "").strip()
        digest = (row.get("sha256") or "").strip().lower()
        if obs.lower() in {"", "nan", "none", "null"} or len(digest) != 64 or any(
                c not in "0123456789abcdef" for c in digest):
            raise ValueError(f"Missing observation ID or SHA256 for {row.get('path')}")
        ids.add(obs)
        hashes.add(digest)
    return {"observation_id": sorted(ids), "sha256": sorted(hashes)}


def disjoint(*groups):
    valid = True
    for field in ("observation_id", "sha256"):
        seen = set()
        for group in groups:
            overlap = seen.intersection(group[field])
            if overlap:
                print(f"ERROR: {len(overlap)} shared {field} values across datasets")
                valid = False
            seen.update(group[field])
    return valid


def verify_splits(train_rows, val_rows, test_rows):
    return disjoint(*(identities(rows) for rows in (train_rows, val_rows, test_rows)))


def print_group_distribution(rows: List[Dict], split_name: str):
    """Print group label distribution for a split."""
    groups = Counter(r["group_label"] for r in rows)
    print(f"\n{split_name} group distribution:")
    for group, count in sorted(groups.items()):
        print(f"  {group}: {count}")


def main():
    parser = argparse.ArgumentParser(description="Create observation-level train/val/test split")
    parser.add_argument("--manifest", "-m", default="data/manifest.csv", help="Input manifest CSV")
    parser.add_argument("--output-dir", "-o", default="data/splits", help="Output directory")
    parser.add_argument("--train-ratio", type=float, default=0.7, help="Train ratio")
    parser.add_argument("--val-ratio", type=float, default=0.15, help="Val ratio")
    parser.add_argument("--test-ratio", type=float, default=0.15, help="Test ratio")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--exclude-manifest", type=Path, action="append", default=[],
                        help="Exclude observations and exact images from another cohort before splitting")
    args = parser.parse_args()
    
    manifest_path = Path(args.manifest)
    output_dir = Path(args.output_dir)
    
    # Load manifest
    print(f"Loading manifest from {manifest_path}...")
    rows = load_manifest(manifest_path)
    print(f"Loaded {len(rows)} rows")
    
    # Exclude whole observations, including other photos of a shared image.
    try:
        excluded = identities([r for file in args.exclude_manifest for r in load_manifest(file)])
        excluded_hashes = set(excluded["sha256"])
        excluded_ids = set(excluded["observation_id"])
        excluded_ids.update(r["observation_id"].strip() for r in rows
                            if r.get("sha256", "").strip().lower() in excluded_hashes)
        rows = [r for r in rows if r["observation_id"].strip() not in excluded_ids]
        identities(rows)
        train_rows, val_rows, test_rows = split_by_observation(
            rows, train_ratio=args.train_ratio, val_ratio=args.val_ratio,
            test_ratio=args.test_ratio, seed=args.seed
        )
    except ValueError as error:
        parser.error(str(error))
    
    # Verify
    if not verify_splits(train_rows, val_rows, test_rows):
        print("ERROR: Split verification failed!")
        return 1
    
    # Print group distributions
    print_group_distribution(train_rows, "Train")
    print_group_distribution(val_rows, "Val")
    print_group_distribution(test_rows, "Test")
    
    # Save splits
    fields = list(rows[0])
    save_manifest(train_rows, output_dir / "train.csv", fields)
    save_manifest(val_rows, output_dir / "val.csv", fields)
    save_manifest(test_rows, output_dir / "test.csv", fields)
    
    # Save summary
    summary = {
        "seed": args.seed,
        "ratios": {
            "train": args.train_ratio,
            "val": args.val_ratio,
            "test": args.test_ratio
        },
        "counts": {
            "train": {"observations": len(set(r["observation_id"] for r in train_rows)), "images": len(train_rows)},
            "val": {"observations": len(set(r["observation_id"] for r in val_rows)), "images": len(val_rows)},
            "test": {"observations": len(set(r["observation_id"] for r in test_rows)), "images": len(test_rows)}
        },
        "group_distribution": {
            "train": dict(Counter(r["group_label"] for r in train_rows)),
            "val": dict(Counter(r["group_label"] for r in val_rows)),
            "test": dict(Counter(r["group_label"] for r in test_rows))
        }
    }
    
    with open(output_dir / "split_summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    
    print(f"\nSplits saved to {output_dir}/")
    print(f"  train.csv, val.csv, test.csv")
    print(f"  split_summary.json")
    
    return 0


if __name__ == "__main__":
    exit(main())
