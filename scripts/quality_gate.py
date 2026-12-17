#!/usr/bin/env python3
"""
Quality gate: blur detection (Laplacian variance) + exposure/color checks.
Calibrates thresholds on real photos, outputs JSON for Kotlin port.
"""
import argparse
import json
import cv2
from dedup import image_files
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple


def laplacian_variance(image: np.ndarray) -> float:
    """Compute Laplacian variance (blur metric). Higher = sharper."""
    h, w = image.shape[:2]
    scale = min(1, 512 / max(h, w))
    if scale < 1:
        image = cv2.resize(image, (max(1, int(w*scale)), max(1, int(h*scale))))
    if min(image.shape[:2]) < 3:
        return 0.0
    gray = image.astype(np.float64)
    if gray.ndim == 3:
        gray = gray @ [0.114, 0.587, 0.299]
    return float(cv2.Laplacian(gray, cv2.CV_64F)[1:-1, 1:-1].var())


def exposure_score(image: np.ndarray) -> float:
    """Compute exposure quality (0-1). Penalizes over/under exposure."""
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    
    hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
    hist = hist.flatten() / hist.sum()
    
    # Penalize pixels at extremes (0 and 255)
    over_exposed = hist[250:].sum()
    under_exposed = hist[:6].sum()
    
    # Good exposure: centered histogram
    mean_brightness = (hist * np.arange(256)).sum() / 255.0
    ideal_mean = 0.5
    brightness_penalty = abs(mean_brightness - ideal_mean)
    
    score = 1.0 - (over_exposed + under_exposed + brightness_penalty)
    return max(0.0, min(1.0, score))


def color_balance_score(image: np.ndarray) -> float:
    """Check color balance (gray world assumption)."""
    if len(image.shape) != 3:
        return 1.0
    
    b, g, r = cv2.split(image)
    mean_b, mean_g, mean_r = b.mean(), g.mean(), r.mean()
    
    # Ideally, means should be similar (gray world)
    max_diff = max(abs(mean_r - mean_g), abs(mean_g - mean_b), abs(mean_b - mean_r))
    max_possible = 255
    
    score = 1.0 - (max_diff / max_possible)
    return max(0.0, min(1.0, score))


def snake_visibility_score(image: np.ndarray) -> float:
    """
    Heuristic: check if image has snake-like patterns (edges, texture).
    Not a real detector, just a proxy for "something is there".
    """
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    
    # Edge density
    edges = cv2.Canny(gray, 50, 150)
    edge_density = edges.sum() / (edges.shape[0] * edges.shape[1] * 255)
    
    # Texture (local binary pattern approximation)
    # Use standard deviation of local patches
    h, w = gray.shape
    patch_size = 16
    patch_vars = []
    for y in range(0, h - patch_size, patch_size):
        for x in range(0, w - patch_size, patch_size):
            patch = gray[y:y+patch_size, x:x+patch_size]
            patch_vars.append(patch.var())
    
    texture_score = np.mean(patch_vars) / 1000.0 if patch_vars else 0
    texture_score = min(1.0, texture_score)
    
    return (edge_density * 0.5 + texture_score * 0.5)


def analyze_image(image_path: Path) -> Dict:
    """Analyze a single image, return all quality metrics."""
    image = cv2.imread(str(image_path))
    if image is None:
        return {"error": "Could not read image", "path": str(image_path)}
    
    h, w = image.shape[:2]
    
    blur = laplacian_variance(image)
    exposure = exposure_score(image)
    color = color_balance_score(image)
    visibility = snake_visibility_score(image)
    
    return {
        "path": str(image_path),
        "width": w,
        "height": h,
        "blur_laplacian_var": blur,
        "exposure_score": exposure,
        "color_balance_score": color,
        "snake_visibility_score": visibility,
        "overall_quality": (exposure + color + visibility) / 3.0
    }


def calibrate_thresholds(images_dir: Path, n_samples: int = 100) -> Dict:
    """Analyze n_samples images and suggest thresholds."""
    all_images = image_files(images_dir)
    # Sample randomly
    import random
    random.Random(42).shuffle(all_images)
    sample_images = all_images[:n_samples]
    
    print(f"Analyzing {len(sample_images)} images...")
    
    results = []
    for img_path in sample_images:
        result = analyze_image(img_path)
        if "error" not in result:
            results.append(result)
    
    if not results:
        return {"error": "No valid images found"}
    
    # Compute statistics
    blur_values = [r["blur_laplacian_var"] for r in results]
    exposure_values = [r["exposure_score"] for r in results]
    color_values = [r["color_balance_score"] for r in results]
    visibility_values = [r["snake_visibility_score"] for r in results]
    
    def stats(vals: List[float], name: str) -> Dict:
        return {
            "mean": float(np.mean(vals)),
            "median": float(np.median(vals)),
            "std": float(np.std(vals)),
            "min": float(np.min(vals)),
            "max": float(np.max(vals)),
            "p10": float(np.percentile(vals, 10)),
            "p15": float(np.percentile(vals, 15)),
            "p25": float(np.percentile(vals, 25)),
            "p50": float(np.percentile(vals, 50)),
            "p75": float(np.percentile(vals, 75)),
            "p90": float(np.percentile(vals, 90)),
        }
    
    stats_dict = {
        "n_analyzed": len(results),
        "blur": stats(blur_values, "blur"),
        "exposure": stats(exposure_values, "exposure"),
        "color_balance": stats(color_values, "color"),
        "visibility": stats(visibility_values, "visibility"),
    }
    
    # Suggest thresholds (conservative: reject bottom 10-15%)
    stats_dict["suggested_thresholds"] = {
        "blur_min": stats_dict["blur"]["p15"],  # Reject bottom 15% blurriest
        "exposure_min": 0.3,  # Fixed reasonable threshold
        "color_balance_min": 0.3,
        "visibility_min": 0.1,
        "overall_min": 0.35
    }
    
    # Kotlin-friendly integer thresholds (Laplacian variance * 1000 for integer math)
    stats_dict["kotlin_thresholds"] = {
        "blur_threshold_low": int(stats_dict["suggested_thresholds"]["blur_min"] * 1000),
        "blur_threshold_high": int(stats_dict["blur"]["p50"] * 1000),  # "Good" threshold
        "note": "Laplacian variance multiplied by 1000 for integer math in Kotlin"
    }
    
    return stats_dict


def main():
    parser = argparse.ArgumentParser(description="Quality gate calibration")
    parser.add_argument("--images-dir", required=True, help="Directory with images to analyze")
    parser.add_argument("--output", default="quality_gate_calibration.json", help="Output JSON")
    parser.add_argument("--samples", type=int, default=100, help="Number of images to sample")
    args = parser.parse_args()
    
    images_dir = Path(args.images_dir)
    if not images_dir.exists():
        print(f"Error: {images_dir} does not exist")
        return 1
    
    results = calibrate_thresholds(images_dir, args.samples)
    
    if "error" in results:
        print(f"Error: {results['error']}")
        return 1
    
    # Save calibration
    with open(args.output, "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\nCalibration saved to {args.output}")
    print(f"\nSuggested Kotlin thresholds:")
    print(f"  blur_threshold_low (retake): {results['kotlin_thresholds']['blur_threshold_low']} (var * 1000)")
    print(f"  blur_threshold_high (good): {results['kotlin_thresholds']['blur_threshold_high']} (var * 1000)")
    
    return 0


if __name__ == "__main__":
    exit(main())