#!/usr/bin/env python3
"""
Temperature scaling calibration on validation set.
Finds optimal temperature to calibrate model confidence.
"""
import argparse
import json
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader
from pathlib import Path
import math
import hashlib
from split import identities
from torch.optim import LBFGS
from tqdm import tqdm
from train import SnakeDataset, get_transforms, GROUP_LABELS, load_model

class TemperatureScaler(nn.Module):
    """Single parameter temperature scaling."""
    def __init__(self):
        super().__init__()
        self.log_temperature = nn.Parameter(torch.zeros(1))
    
    def forward(self, logits):
        return logits / self.log_temperature.exp()

def calibrate_temperature(model, val_loader, device, max_iter=50):
    """Calibrate temperature using NLL on validation set."""
    model.eval()
    
    # Collect all logits and targets
    all_logits = []
    all_targets = []
    
    with torch.no_grad():
        for images, targets, _, _ in tqdm(val_loader, desc="Collecting logits"):
            images = images.to(device)
            targets = targets.to(device)
            logits = model(images)
            all_logits.append(logits)
            all_targets.append(targets)
    
    all_logits = torch.cat(all_logits, dim=0)
    all_targets = torch.cat(all_targets, dim=0)
    
    # Optimize temperature
    scaler = TemperatureScaler().to(device)
    optimizer = LBFGS([scaler.log_temperature], lr=0.01, max_iter=max_iter)
    criterion = nn.CrossEntropyLoss()
    
    def eval_loss():
        optimizer.zero_grad()
        scaled_logits = scaler(all_logits)
        loss = criterion(scaled_logits, all_targets)
        loss.backward()
        return loss
    
    optimizer.step(eval_loss)
    
    optimal_temp = scaler.log_temperature.exp().item()
    print(f"Optimal temperature: {optimal_temp:.4f}")
    
    # Evaluate calibration
    with torch.no_grad():
        scaled_logits = scaler(all_logits)
        probs = F.softmax(scaled_logits, dim=1)
        _, preds = probs.max(1)
        acc = (preds == all_targets).float().mean().item()
        nll = criterion(scaled_logits, all_targets).item()
        
        # ECE (Expected Calibration Error)
        ece = compute_ece(probs, all_targets)
    
    print(f"Calibrated - Acc: {acc:.4f}, NLL: {nll:.4f}, ECE: {ece:.4f}")
    
    return optimal_temp, {"accuracy": acc, "nll": nll, "ece": ece}

def compute_ece(probs, targets, n_bins=15):
    """Expected Calibration Error."""
    confidences, predictions = probs.max(1)
    accuracies = (predictions == targets).float()
    
    bin_boundaries = torch.linspace(0, 1, n_bins + 1, device=probs.device)
    bin_lowers = bin_boundaries[:-1]
    bin_uppers = bin_boundaries[1:]
    
    ece = 0.0
    for bin_lower, bin_upper in zip(bin_lowers, bin_uppers):
        in_bin = (confidences > bin_lower) & (confidences <= bin_upper)
        prop_in_bin = in_bin.float().mean()
        if prop_in_bin > 0:
            accuracy_in_bin = accuracies[in_bin].mean()
            avg_confidence_in_bin = confidences[in_bin].mean()
            ece += torch.abs(avg_confidence_in_bin - accuracy_in_bin) * prop_in_bin
    
    return ece.item()

def find_reject_threshold(model, val_loader, device, temperature, target_vch_rate=0.01):
    """Find reject threshold to achieve target VCH rate on validation set."""
    model.eval()
    
    if not math.isfinite(temperature) or temperature <= 0 or not 0 <= target_vch_rate <= 1:
        raise ValueError("Invalid temperature or target VCH rate")
    all_probs = []
    all_targets = []
    
    with torch.no_grad():
        for images, targets, _, _ in tqdm(val_loader, desc="Finding threshold"):
            images = images.to(device)
            logits = model(images)
            scaled_logits = logits / temperature
            probs = F.softmax(scaled_logits, dim=1)
            all_probs.append(probs)
            all_targets.append(targets.to(device))

    if not all_probs:
        raise ValueError("No validation samples for threshold selection")
    confidence, prediction = torch.cat(all_probs).max(1)
    negative = GROUP_LABELS.index("not_a_snake")
    venomous = torch.cat(all_targets) != negative
    if not venomous.any() or not confidence.isfinite().all():
        raise ValueError("Threshold needs finite scores and venomous validation examples")

    # First feasible cutoff maximizes coverage. Abstentions never count as negative predictions.
    wrong = venomous & (prediction == negative)
    for percent in range(10, 91):
        threshold = percent / 100
        accepted = confidence >= threshold
        rate = (wrong & accepted).sum().item() / venomous.sum().item()
        if rate <= target_vch_rate and (accepted & venomous).any():
            print(f"Reject threshold: {threshold:.2f}, VCH={rate:.4f}, coverage={accepted.float().mean().item():.3f}")
            return threshold
    raise ValueError("No feasible threshold for target VCH rate")

def main():
    parser = argparse.ArgumentParser(description="Calibrate temperature scaling")
    parser.add_argument("--checkpoint", required=True, help="Model checkpoint")
    parser.add_argument("--val-manifest", required=True, help="Validation manifest")
    parser.add_argument("--images-root", required=True, help="Image root")
    parser.add_argument("--output", default="calibration.json", help="Output JSON")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--target-vch", type=float, default=0.01, help="Target VCH rate")
    args = parser.parse_args()
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    model, checkpoint = load_model(args.checkpoint, device)

    # Data
    val_dataset = SnakeDataset(
        Path(args.val_manifest), Path(args.images_root),
        get_transforms(is_train=False), is_train=False
    )
    if identities(val_dataset.samples) != checkpoint.get("val_ids"):
        parser.error("Calibration requires the original validation split recorded at training")
    val_loader = DataLoader(val_dataset, batch_size=args.batch_size)
    
    # Calibrate
    temperature, metrics = calibrate_temperature(model, val_loader, device)
    
    # Find reject threshold
    reject_thresh = find_reject_threshold(model, val_loader, device, temperature, args.target_vch)
    
    # Save calibration
    calibration = {
        "checkpoint_sha256": hashlib.sha256(Path(args.checkpoint).read_bytes()).hexdigest(),
        "temperature": temperature,
        "reject_threshold": reject_thresh,
        "val_metrics": metrics,
        "target_vch_rate": args.target_vch,
        "group_labels": GROUP_LABELS
    }
    
    with open(args.output, "w") as f:
        json.dump(calibration, f, indent=2)
    
    print(f"\nCalibration saved to {args.output}")
    print(f"  Temperature: {temperature:.4f}")
    print(f"  Reject threshold: {reject_thresh:.3f}")

if __name__ == "__main__":
    main()
