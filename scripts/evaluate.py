#!/usr/bin/env python3
"""
Evaluation script: runs held-out test set, slices by hard case/resolution,
reports venomous-called-harmless rate with uncertainty, failure gallery.
"""
import argparse
import json
from pathlib import Path
import numpy as np
import torch
from torch.utils.data import DataLoader
from tqdm import tqdm
from train import GROUP_LABELS, SnakeDataset, get_transforms, class_metrics, load_model
from split import identities, disjoint
from reporting import percent, format_vch

NOT_A_SNAKE_IDX = GROUP_LABELS.index("not_a_snake")
VENOMOUS_IDX = set(range(NOT_A_SNAKE_IDX))


def evaluate_model(model, loader, device, dataset_name="Test"):
    model.eval()
    all_preds = []
    all_targets = []
    all_obs_ids = []
    all_paths = []
    
    with torch.no_grad():
        for images, targets, obs_ids, paths in tqdm(loader, desc=dataset_name):
            images = images.to(device)
            targets = targets.to(device)
            outputs = model(images)
            _, predicted = outputs.max(1)
            
            all_preds.extend(predicted.cpu().numpy())
            all_targets.extend(targets.cpu().numpy())
            all_obs_ids.extend(obs_ids)
            all_paths.extend(paths)
    
    return all_preds, all_targets, all_obs_ids, all_paths

def compute_vch_rate(targets, preds):
    """Venomous-called-harmless rate with Wilson confidence interval."""
    venomous_total = sum(1 for t in targets if t in VENOMOUS_IDX)
    vch_count = sum(1 for t, p in zip(targets, preds) if t in VENOMOUS_IDX and p == NOT_A_SNAKE_IDX)
    
    if venomous_total == 0:
        return {"rate": None, "count": 0, "total": 0, "ci_low": None, "ci_high": None}
    
    rate = vch_count / venomous_total
    # Wilson score interval
    z = 1.96  # 95% CI
    denom = 1 + z**2 / venomous_total
    centre = (rate + z**2 / (2 * venomous_total)) / denom
    half = (z * np.sqrt(rate * (1 - rate) / venomous_total + z**2 / (4 * venomous_total**2))) / denom
    
    return {
        "rate": rate,
        "count": vch_count,
        "total": venomous_total,
        "ci_low": max(0, centre - half),
        "ci_high": min(1, centre + half)
    }

def slice_by_resolution(paths, targets, preds, obs_ids):
    """Slice results by image resolution (from filename or EXIF)."""
    # Try to extract resolution from path/filename
    slices = {"5MP": [], "8MP": [], "12MP": [], "48MP": [], "unknown": []}
    
    for path, t, p, o in zip(paths, targets, preds, obs_ids):
        # Heuristic: check filename for resolution markers
        path_lower = path.lower()
        assigned = False
        for mp in ["5mp", "8mp", "12mp", "48mp"]:
            if mp in path_lower:
                slices[mp.upper()].append((t, p, o))
                assigned = True
                break
        if not assigned:
            slices["unknown"].append((t, p, o))
    
    results = {}
    for name, items in slices.items():
        if items:
            t, p, o = zip(*items)
            vch = compute_vch_rate(t, p)
            results[name] = {
                "count": len(items),
                "accuracy": np.mean(np.array(t) == np.array(p)),
                "vch_rate": vch
            }
    return results

def slice_by_hard_case(paths, targets, preds, obs_ids, hard_case_labels):
    """Slice by hard case category if labels provided."""
    if not hard_case_labels:
        return {}
    
    slices = {}
    for path, t, p, o in zip(paths, targets, preds, obs_ids):
        case = hard_case_labels.get(path, "unknown")
        if case not in slices:
            slices[case] = []
        slices[case].append((t, p, o))
    
    results = {}
    for name, items in slices.items():
        if items:
            t, p, o = zip(*items)
            vch = compute_vch_rate(t, p)
            results[name] = {
                "count": len(items),
                "accuracy": np.mean(np.array(t) == np.array(p)),
                "vch_rate": vch
            }
    return results

def failure_gallery(paths, targets, preds, obs_ids, output_dir, max_per_class=5):
    """Save failure cases for manual review."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    failures = []
    for path, t, p, o in zip(paths, targets, preds, obs_ids):
        if t != p:
            failures.append({
                "path": path,
                "true": GROUP_LABELS[t],
                "pred": GROUP_LABELS[p],
                "obs_id": o
            })
    
    # Group by true class
    by_true = {}
    for f in failures:
        by_true.setdefault(f["true"], []).append(f)
    
    gallery = {}
    for true_class, items in by_true.items():
        gallery[true_class] = items[:max_per_class]
    
    with open(output_dir / "failure_gallery.json", "w") as f:
        json.dump(gallery, f, indent=2)
    
    print(f"Failure gallery saved: {len(failures)} total failures")
    return gallery

def main():
    parser = argparse.ArgumentParser(description="Evaluate model on test set")
    parser.add_argument("--model", required=True, help="Path to best_model.pth")
    parser.add_argument("--test-manifest", required=True, help="Test manifest CSV")
    parser.add_argument("--images-root", required=True, help="Root image directory")
    parser.add_argument("--output-dir", required=True, help="Output directory")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--hard-case-labels", help="JSON mapping path->hard_case")
    args = parser.parse_args()
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")
    
    model, checkpoint = load_model(args.model, device)
    test_dataset = SnakeDataset(
        Path(args.test_manifest),
        Path(args.images_root),
        get_transforms(is_train=False),
        is_train=False
    )
    
    if not checkpoint.get("train_ids") or not checkpoint.get("val_ids"):
        parser.error("Checkpoint lacks split provenance. Retrain before evaluation.")
    if not disjoint(checkpoint["train_ids"], checkpoint["val_ids"], identities(test_dataset.samples)):
        parser.error("Evaluation data overlaps training or validation")
    test_loader = DataLoader(test_dataset, batch_size=args.batch_size)
    
    # Evaluate
    preds, targets, obs_ids, paths = evaluate_model(model, test_loader, device, "Test")
    
    # Overall metrics
    from sklearn.metrics import accuracy_score
    acc = accuracy_score(targets, preds)
    report, cm = class_metrics(targets, preds)
    vch = compute_vch_rate(targets, preds)
    
    print(f"\n=== OVERALL RESULTS ===")
    print(f"Accuracy: {acc:.4f}")
    print(f"VCH: {format_vch(vch)}")
    print(f"\nPer-class recall:")
    for label in GROUP_LABELS:
        print(f"  {label}: {percent(report[label]['recall'])}")
    
    # Resolution slices
    res_slices = slice_by_resolution(paths, targets, preds, obs_ids)
    print(f"\n=== BY RESOLUTION ===")
    for name, metrics in res_slices.items():
        print(f"  {name}: n={metrics['count']}, acc={metrics['accuracy']:.4f}, "
              f"VCH={percent(metrics['vch_rate']['rate'])}")
    
    # Hard case slices
    hard_labels = {}
    if args.hard_case_labels:
        with open(args.hard_case_labels) as f:
            hard_labels = json.load(f)
    hard_slices = slice_by_hard_case(paths, targets, preds, obs_ids, hard_labels)
    print(f"\n=== BY HARD CASE ===")
    for name, metrics in hard_slices.items():
        print(f"  {name}: n={metrics['count']}, acc={metrics['accuracy']:.4f}, "
              f"VCH={percent(metrics['vch_rate']['rate'])}")
    
    # Failure gallery
    failure_gallery(paths, targets, preds, obs_ids, Path(args.output_dir))
    
    # Save all results
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    results = {
        "overall": {
            "accuracy": float(acc),
            "vch_rate": vch,
            "per_class": report,
            "confusion_matrix": cm.tolist()
        },
        "by_resolution": res_slices,
        "by_hard_case": hard_slices,
        "group_labels": GROUP_LABELS
    }
    
    with open(output_dir / "evaluation_results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\nResults saved to {output_dir}/evaluation_results.json")

if __name__ == "__main__":
    main()
