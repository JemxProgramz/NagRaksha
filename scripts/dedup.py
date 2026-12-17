#!/usr/bin/env python3
"""
Deduplication script: removes corrupted files and duplicates (exact hash + near-duplicate check)
"""
import argparse
import hashlib
import shutil
from pathlib import Path
from typing import Tuple
import sys

try:
    import cv2
    import numpy as np
    HAS_OPENCV = True
except ImportError:
    HAS_OPENCV = False
    print("Warning: OpenCV not available, near-duplicate detection disabled")


def compute_hash(filepath: Path) -> str:
    """Compute SHA256 hash of a file."""
    sha256 = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return ""


def is_corrupted_image(filepath: Path) -> bool:
    """Check if an image file is corrupted/unreadable."""
    if not HAS_OPENCV:
        # Basic check: file exists and has size > 0
        return not filepath.exists() or filepath.stat().st_size == 0
    
    try:
        img = cv2.imread(str(filepath))
        if img is None:
            return True
        if img.size == 0:
            return True
        return False
    except Exception:
        return True


def perceptual_hash(filepath: Path, hash_size: int = 8) -> str:
    """Compute perceptual hash (pHash) for near-duplicate detection."""
    if not HAS_OPENCV:
        return ""
    
    try:
        img = cv2.imread(str(filepath), cv2.IMREAD_GRAYSCALE)
        if img is None:
            return ""
        
        # Resize to hash_size x hash_size
        img = cv2.resize(img, (hash_size * 4, hash_size * 4), interpolation=cv2.INTER_AREA)
        
        # Compute DCT
        img = np.float32(img)
        dct = cv2.dct(img)
        
        # Take top-left hash_size x hash_size
        dct_low = dct[:hash_size, :hash_size]
        
        # Median as threshold
        median = np.median(dct_low)
        
        # Create hash
        diff = dct_low > median
        hash_bits = diff.flatten()
        hash_int = 0
        for bit in hash_bits:
            hash_int = (hash_int << 1) | int(bit)
        
        return format(hash_int, '0{}x'.format(hash_size * hash_size // 4))
    except Exception:
        return ""


def hamming_distance(hash1: str, hash2: str) -> int:
    """Compute Hamming distance between two hex hashes."""
    if len(hash1) != len(hash2):
        return float('inf')
    
    return (int(hash1, 16) ^ int(hash2, 16)).bit_count()


def image_files(root: Path):
    root = root.resolve()
    extensions = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif"}
    return sorted(p for p in root.rglob("*") if p.suffix.lower() in extensions
                  and p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root))


def find_duplicates(
    root: Path,
    hash_threshold: int = 5,  # Hamming distance threshold for near-duplicates
    dry_run: bool = True,
    quarantine_dir: Path = None
) -> Tuple[int, int, int]:
    """
    Find and optionally remove corrupted files and duplicates.
    Returns: (corrupted_count, exact_dup_count, near_dup_count)
    """
    root = root.resolve()
    quarantine = (quarantine_dir or root.with_name(root.name + "-quarantine")).resolve()
    if quarantine.is_relative_to(root):
        raise ValueError("Quarantine must be outside the image tree.")
    if not 0 <= hash_threshold <= 64:
        raise ValueError("Hash threshold must be between 0 and 64.")

    plan = {"corrupted": [], "exact_dupes": [], "near_dupes": []}
    hashes = set()
    retained = []
    for path in image_files(root):
        if is_corrupted_image(path):
            plan["corrupted"].append(path)
            continue
        digest = compute_hash(path)
        if not digest:
            raise OSError(f"Cannot hash {path}")
        if digest in hashes:
            plan["exact_dupes"].append(path)
            continue
        hashes.add(digest)
        fingerprint = perceptual_hash(path)
        if fingerprint:
            if any(hamming_distance(fingerprint, other) <= hash_threshold for other in retained):
                plan["near_dupes"].append(path)
            else:
                retained.append(fingerprint)

    moves = []
    for reason, paths in plan.items():
        print(f"{reason}: {len(paths)}")
        for path in paths:
            dest = quarantine / reason / path.relative_to(root)
            print(f"  {path} -> {dest}")
            if dest.exists() or dest.is_symlink() or not dest.resolve().is_relative_to(quarantine):
                raise FileExistsError(f"Unsafe quarantine destination: {dest}")
            moves.append((path, dest))
    if not dry_run:
        for path, dest in moves:
            dest.parent.mkdir(parents=True, exist_ok=True)
            # Exclusive creation prevents overwriting an earlier quarantine run.
            with path.open("rb") as source, dest.open("xb") as target:
                shutil.copyfileobj(source, target)
            shutil.copystat(path, dest)
            if not (digest := compute_hash(dest)) or digest != compute_hash(path):
                raise OSError(f"Quarantine verification failed for {path}")
            path.unlink()
    return tuple(len(paths) for paths in plan.values())


def main():
    parser = argparse.ArgumentParser(description="Remove corrupted files and duplicates")
    parser.add_argument("root", help="Root directory to scan")
    parser.add_argument("--apply", action="store_true", help="Quarantine files (default: dry run)")
    parser.add_argument("--quarantine", help="Destination outside root (default: sibling ROOT-quarantine)")
    parser.add_argument("--hash-threshold", type=int, default=5, help="Hamming distance threshold for near-duplicates (default: 5)")
    args = parser.parse_args()
    
    root = Path(args.root)
    if not root.is_dir():
        print(f"Error: {root} does not exist")
        sys.exit(1)
    
    quarantine = Path(args.quarantine) if args.quarantine else None
    
    find_duplicates(
        root,
        hash_threshold=args.hash_threshold,
        dry_run=not args.apply,
        quarantine_dir=quarantine
    )


if __name__ == "__main__":
    main()