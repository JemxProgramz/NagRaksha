#!/usr/bin/env python3
"""
Deduplication script: removes corrupted files and duplicates (exact hash + near-duplicate check)
"""
import argparse
import hashlib
import os
import shutil
from pathlib import Path
from typing import Dict, List, Set, Tuple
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
        # Check if image is all zeros or all same value
        if np.std(img) < 1.0:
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
        img = cv2.resize(img, (hash_size + 1, hash_size), interpolation=cv2.INTER_AREA)
        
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
    
    # Convert hex to binary
    bin1 = bin(int(hash1, 16))[2:].zfill(len(hash1) * 4)
    bin2 = bin(int(hash2, 16))[2:].zfill(len(hash2) * 4)
    
    return sum(c1 != c2 for c1, c2 in zip(bin1, bin2))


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
    image_extensions = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif"}
    
    # Collect all image files
    all_files = []
    for ext in image_extensions:
        all_files.extend(root.rglob(f"*{ext}"))
        all_files.extend(root.rglob(f"*{ext.upper()}"))
    
    print(f"Scanning {len(all_files)} image files...")
    
    # Check for corruption
    corrupted = []
    file_hashes: Dict[str, List[Path]] = {}
    phashes: Dict[str, List[Path]] = {}
    
    for filepath in all_files:
        # Check corruption
        if is_corrupted_image(filepath):
            corrupted.append(filepath)
            continue
        
        # Compute exact hash
        file_hash = compute_hash(filepath)
        if file_hash:
            file_hashes.setdefault(file_hash, []).append(filepath)
        
        # Compute perceptual hash
        phash = perceptual_hash(filepath)
        if phash:
            phashes.setdefault(phash, []).append(filepath)
    
    # Find exact duplicates (same hash, multiple files)
    exact_dupes = {h: paths for h, paths in file_hashes.items() if len(paths) > 1}
    
    # Find near duplicates (similar perceptual hash)
    near_dupes = []
    phash_items = list(phashes.items())
    for i, (hash1, paths1) in enumerate(phash_items):
        for hash2, paths2 in phash_items[i+1:]:
            dist = hamming_distance(hash1, hash2)
            if dist <= hash_threshold:
                near_dupes.extend(paths1)
                near_dupes.extend(paths2)
    
    near_dupes = list(set(near_dupes))
    
    print(f"\nResults:")
    print(f"  Corrupted files: {len(corrupted)}")
    print(f"  Exact duplicate groups: {len(exact_dupes)}")
    print(f"  Near-duplicate files: {len(near_dupes)}")
    
    if dry_run:
        print("\nDRY RUN - no files removed. Use --apply to actually remove.")
        if corrupted:
            print("\nCorrupted files:")
            for f in corrupted[:10]:
                print(f"  {f}")
            if len(corrupted) > 10:
                print(f"  ... and {len(corrupted) - 10} more")
        if exact_dupes:
            print("\nExact duplicate groups (keeping first):")
            for h, paths in list(exact_dupes.items())[:5]:
                print(f"  Group {h[:8]}: {[str(p) for p in paths]}")
        return len(corrupted), sum(len(p)-1 for p in exact_dupes.values()), len(near_dupes)
    
    # Apply removals
    removed_corrupted = 0
    removed_exact = 0
    removed_near = 0
    
    if quarantine_dir:
        quarantine_dir.mkdir(parents=True, exist_ok=True)
    
    # Remove corrupted
    for f in corrupted:
        if quarantine_dir:
            dest = quarantine_dir / "corrupted" / f.relative_to(root)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(f), str(dest))
        else:
            f.unlink()
        removed_corrupted += 1
    
    # Remove exact duplicates (keep first)
    for paths in exact_dupes.values():
        for f in paths[1:]:
            if quarantine_dir:
                dest = quarantine_dir / "exact_dupes" / f.relative_to(root)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(f), str(dest))
            else:
                f.unlink()
            removed_exact += 1
    
    # Remove near duplicates (keep first encountered)
    seen_phashes = set()
    for f in all_files:
        phash = perceptual_hash(f)
        if phash and phash in seen_phashes:
            if quarantine_dir:
                dest = quarantine_dir / "near_dupes" / f.relative_to(root)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(f), str(dest))
            else:
                f.unlink()
            removed_near += 1
        elif phash:
            seen_phashes.add(phash)
    
    print(f"\nRemoved: {removed_corrupted} corrupted, {removed_exact} exact duplicates, {removed_near} near duplicates")
    return removed_corrupted, removed_exact, removed_near


def main():
    parser = argparse.ArgumentParser(description="Remove corrupted files and duplicates")
    parser.add_argument("root", help="Root directory to scan")
    parser.add_argument("--apply", action="store_true", help="Actually remove files (default: dry run)")
    parser.add_argument("--quarantine", help="Move removed files to quarantine directory instead of deleting")
    parser.add_argument("--hash-threshold", type=int, default=5, help="Hamming distance threshold for near-duplicates (default: 5)")
    args = parser.parse_args()
    
    root = Path(args.root)
    if not root.exists():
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