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
from torchvision import models
from torch.optim import LBFGS
from tqdm import tqdm
import sys
sys.path.insert(0, "scripts")
from train import SnakeDataset, get_transforms, GROUP_LABELS, LABEL_TO_IDX

class TemperatureScaler(nn.Module):
    """Single parameter temperature scaling."""
    def __init__(self):
        super().__init__()
        self.temperature = nn.Parameter(torch.ones(1) * 1.5)
    
    def forward(self, logits):
        return logits / self.temperature

def calibrate_temperature(model, val_loader, device, max_iter=50):
    """Calibrate temperature using NLL on validation set."""
    model.eval()
    
    # Collect all logits and targets
    all_logits = []
    all_targets = []
    
    with torch.no_grad():
        for images, targets, _ in tqdm(val_loader, desc="Collecting logits"):
            images = images.to(device)
            targets = targets.to(device)
            logits = model(images)
            all_logits.append(logits)
            all_targets.append(targets)
    
    all_logits = torch.cat(all_logits, dim=0)
    all_targets = torch.cat(all_targets, dim=0)
    
    # Optimize temperature
    scaler = TemperatureScaler().to(device)
    optimizer = LBFGS([scaler.temperature], lr=0.01, max_iter=max_iter)
    criterion = nn.CrossEntropyLoss()
    
    def eval_loss():
        optimizer.zero_grad()
        scaled_logits = scaler(all_logits)
        loss = criterion(scaled_logits, all_targets)
        loss.backward()
        return loss
    
    optimizer.step(eval_loss)
    
    optimal_temp = scaler.temperature.item()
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
    
    bin_boundaries = torch.linspace(0, 1, n_bins + 1)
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
    
    all_probs = []
    all_targets = []
    
    with torch.no_grad():
        for images, targets, _ in tqdm(val_loader, desc="Finding threshold"):
            images = images.to(device)
            logits = model(images)
            scaled_logits = logits / temperature
            probs = F.softmax(scaled_logits, dim=1)
            all_probs.append(probs)
            all_targets.append(targets)
    
    all_probs = torch.cat(all_probs, dim=0)
    all_targets = torch.cat(all_targets, dim=0)
    
    # VCH: venomous predicted as not_a_snake (index 6)
    NOT_A_SNAKE_IDX = 6
    VENOMOUS_IDX = list(range(6))
    
    max_probs, max_indices = all_probs.max(1)
    
    # Try thresholds from 0.1 to 0.9
    best_threshold = 0.5
    best_vch = 1.0
    
    for thresh in torch.linspace(0.1, 0.9, 81):
        # Apply reject: if max_prob < thresh, predict "unsure" (treated as not harmful)
        pred_with_reject = max_indices.clone()
        pred_with_reject[max_probs < thresh] = NOT_A_SNAKE_IDX  # Treat unsure as not_a_snake for safety
        
        # VCH rate
        venomous_mask = torch.isin(all_targets, torch.tensor(VENOMOUS_IDX, device=device))
        vch = (pred_with_reject[venomous_mask] == NOT_A_SNAKE_IDX).float().mean().item()
        
        # Coverage (fraction not rejected)
        coverage = (max_probs >= thresh).float().mean().item()
        
        if vch <= target_vch_rate and coverage > (max_probs >= best_threshold).float().mean().item():
            best_threshold = thresh.item()
            best_vch = vch
    
    print(f"Reject threshold: {best_threshold:.3f} (VCH={best_vch:.4f})")
    return best_threshold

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
    
    # Load model
    model = models.mobilenet_v3_small(weights=None)
    in_features = model.classifier[0].in_features
    model.classifier = nn.Sequential(
        nn.Linear(in_features, 1280),
        nn.Hardswish(inplace=True),
        nn.Dropout(p=0.2),
        nn.Linear(1280, len(GROUP_LABELS))
    )
    
    checkpoint = torch.load(args.checkpoint, map_location=device)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.to(device).eval()
    
    # Data
    val_dataset = SnakeDataset(
        Path(args.val_manifest), Path(args.images_root),
        get_transforms(is_train=False), is_train=False
    )
    val_loader = DataLoader(val_dataset, batch_size=args.batch_size, 
                          shuffle=False, num_workers=4)
    
    # Calibrate
    temperature, metrics = calibrate_temperature(model, val_loader, device)
    
    # Find reject threshold
    reject_thresh = find_reject_threshold(model, val_loader, device, temperature, args.target_vch)
    
    # Save calibration
    calibration = {
        "temperature": temperature,
        "reject_threshold": reject_thresh,
        "val_metrics": metrics,
        "target_vch_rate": args.target_vch,
        "group_labels": GROUP_LABELS
    }
    
    with open(args.output, "w") as f:
        json.dump(calibration, f, indent=2)
    
    print(f"\n✅ Calibration saved to {args.output}")
    print(f"  Temperature: {temperature:.4f}")
    print(f"  Reject threshold: {reject_thresh:.3f}")

if __name__ == "__main__":
    from pathlib import Path
    main()