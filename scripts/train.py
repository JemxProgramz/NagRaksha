#!/usr/bin/env python3
"""
Training script: MobileNetV3-Small with frozen backbone, classification head fine-tuning.
Supports class weighting, temperature scaling, and TFLite export.
"""
import argparse
import json
import os
import random
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset, WeightedRandomSampler
from torchvision import models, transforms
from torchvision.models import MobileNet_V3_Small_Weights
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.utils.class_weight import compute_class_weight
from tqdm import tqdm

# Group labels (must match manifest)
GROUP_LABELS = [
    "cobra_type",
    "krait_type",
    "russells_viper",
    "saw_scaled_viper",
    "pit_viper",
    "other_venomous",
    "not_a_snake"
]

LABEL_TO_IDX = {label: i for i, label in enumerate(GROUP_LABELS)}
IDX_TO_LABEL = {i: label for i, label in enumerate(GROUP_LABELS)}
NUM_CLASSES = len(GROUP_LABELS)


class SnakeDataset(Dataset):
    """Dataset loading from manifest CSV."""
    
    def __init__(
        self,
        manifest_path: Path,
        images_root: Path,
        transform=None,
        is_train: bool = True
    ):
        self.images_root = images_root
        self.transform = transform
        self.is_train = is_train
        
        # Load manifest
        import csv
        self.samples = []
        with open(manifest_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                self.samples.append({
                    "path": row["path"],
                    "group_label": row["group_label"],
                    "observation_id": row["observation_id"],
                    "source": row["source"]
                })
        
        # Map labels to indices
        self.targets = [LABEL_TO_IDX[s["group_label"]] for s in self.samples]
        
        print(f"Loaded {len(self.samples)} samples from {manifest_path}")
        print(f"Class distribution: {self.get_class_distribution()}")
    
    def get_class_distribution(self) -> Dict[str, int]:
        from collections import Counter
        return dict(Counter(s["group_label"] for s in self.samples))
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        sample = self.samples[idx]
        img_path = self.images_root / sample["path"]
        
        # Load image
        from PIL import Image
        try:
            image = Image.open(img_path).convert("RGB")
        except Exception as e:
            print(f"Error loading {img_path}: {e}")
            # Return a blank image
            image = Image.new("RGB", (224, 224), color="gray")
        
        if self.transform:
            image = self.transform(image)
        
        target = self.targets[idx]
        return image, target, sample["observation_id"]


def get_transforms(is_train: bool, img_size: int = 224):
    """Get data transforms with augmentation for training."""
    if is_train:
        return transforms.Compose([
            transforms.Resize((img_size + 32, img_size + 32)),
            transforms.RandomCrop(img_size),
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.RandomRotation(degrees=15),
            transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.1),
            transforms.RandomAffine(degrees=0, translate=(0.1, 0.1), scale=(0.9, 1.1)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])
    else:
        return transforms.Compose([
            transforms.Resize((img_size, img_size)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])


def create_model(num_classes: int, freeze_backbone: bool = True) -> nn.Module:
    """Create MobileNetV3-Small with custom classification head."""
    model = models.mobilenet_v3_small(weights=MobileNet_V3_Small_Weights.IMAGENET1K_V1)
    
    if freeze_backbone:
        for param in model.features.parameters():
            param.requires_grad = False
    
    # Replace classifier
    in_features = model.classifier[0].in_features
    model.classifier = nn.Sequential(
        nn.Linear(in_features, 1280),
        nn.Hardswish(inplace=True),
        nn.Dropout(p=0.2),
        nn.Linear(1280, num_classes)
    )
    
    return model


def train_one_epoch(
    model: nn.Module,
    loader: DataLoader,
    criterion: nn.Module,
    optimizer: optim.Optimizer,
    device: torch.device,
    epoch: int
) -> Tuple[float, float]:
    """Train for one epoch."""
    model.train()
    total_loss = 0.0
    correct = 0
    total = 0
    
    pbar = tqdm(loader, desc=f"Epoch {epoch} [Train]")
    for images, targets, _ in pbar:
        images = images.to(device)
        targets = targets.to(device)
        
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, targets)
        loss.backward()
        optimizer.step()
        
        total_loss += loss.item() * images.size(0)
        _, predicted = outputs.max(1)
        correct += predicted.eq(targets).sum().item()
        total += targets.size(0)
        
        pbar.set_postfix({"loss": loss.item(), "acc": 100. * correct / total})
    
    return total_loss / total, 100. * correct / total


def evaluate(
    model: nn.Module,
    loader: DataLoader,
    criterion: nn.Module,
    device: torch.device,
    split_name: str = "Val"
) -> Tuple[float, float, Dict]:
    """Evaluate model on a split."""
    model.eval()
    total_loss = 0.0
    correct = 0
    total = 0
    all_preds = []
    all_targets = []
    all_obs_ids = []
    
    with torch.no_grad():
        pbar = tqdm(loader, desc=f"[{split_name}]")
        for images, targets, obs_ids in pbar:
            images = images.to(device)
            targets = targets.to(device)
            
            outputs = model(images)
            loss = criterion(outputs, targets)
            
            total_loss += loss.item() * images.size(0)
            _, predicted = outputs.max(1)
            correct += predicted.eq(targets).sum().item()
            total += targets.size(0)
            
            all_preds.extend(predicted.cpu().numpy())
            all_targets.extend(targets.cpu().numpy())
            all_obs_ids.extend(obs_ids)
            
            pbar.set_postfix({"loss": loss.item(), "acc": 100. * correct / total})
    
    avg_loss = total_loss / total
    accuracy = 100. * correct / total
    
    # Per-class metrics
    report = classification_report(
        all_targets, all_preds,
        target_names=GROUP_LABELS,
        output_dict=True,
        zero_division=0
    )
    
    # Confusion matrix
    cm = confusion_matrix(all_targets, all_preds)
    
    # Venomous-called-harmless rate (critical safety metric)
    # Venomous groups: 0-5, Not-a-snake: 6
    venomous_indices = list(range(6))
    vch_rate = 0
    venomous_total = 0
    for true_label in venomous_indices:
        venomous_total += sum(1 for t in all_targets if t == true_label)
        vch_rate += sum(1 for t, p in zip(all_targets, all_preds) if t == true_label and p == 6)
    
    vch_rate = vch_rate / venomous_total * 100 if venomous_total > 0 else 0
    
    metrics = {
        "loss": avg_loss,
        "accuracy": accuracy,
        "per_class": {GROUP_LABELS[i]: report[GROUP_LABELS[i]] for i in range(NUM_CLASSES)},
        "confusion_matrix": cm.tolist(),
        "venomous_called_harmless_rate": vch_rate,
        "venomous_total": venomous_total
    }
    
    return avg_loss, accuracy, metrics


def export_tflite(model: nn.Module, output_path: Path, input_shape: Tuple = (1, 3, 224, 224)):
    """Export model to TFLite (FP32)."""
    model.eval()
    dummy_input = torch.randn(*input_shape)
    
    # Export to ONNX first
    onnx_path = output_path.with_suffix(".onnx")
    torch.onnx.export(
        model,
        dummy_input,
        onnx_path,
        input_names=["input"],
        output_names=["output"],
        dynamic_axes={"input": {0: "batch"}, "output": {0: "batch"}},
        opset_version=13
    )
    
    # Convert ONNX to TFLite using tf2onnx + tflite
    # This is a placeholder - actual conversion would use tf.lite.TFLiteConverter
    print(f"ONNX exported to {onnx_path}")
    print(f"To convert to TFLite, run:")
    print(f"  python -m tf2onnx.convert --input {onnx_path} --output {output_path.with_suffix('.onnx.tf')} --opset 13")
    print(f"  Then use TensorFlow Lite converter")
    
    # Save PyTorch model for reference
    torch.save(model.state_dict(), output_path.with_suffix(".pth"))
    print(f"PyTorch weights saved to {output_path.with_suffix('.pth')}")


def save_reference_outputs(model: nn.Module, loader: DataLoader, output_path: Path, n_samples: int = 20):
    """Save reference inputs/outputs for Kotlin comparison."""
    model.eval()
    device = next(model.parameters()).device
    
    references = []
    with torch.no_grad():
        for images, targets, obs_ids in loader:
            for i in range(min(len(images), n_samples - len(references))):
                img = images[i:i+1].to(device)
                out = model(img).cpu().numpy()[0]
                references.append({
                    "observation_id": obs_ids[i],
                    "input": img[0].cpu().numpy().tolist(),  # [C, H, W]
                    "output": out.tolist(),
                    "target": targets[i].item()
                })
            if len(references) >= n_samples:
                break
    
    with open(output_path, "w") as f:
        json.dump(references, f, indent=2)
    print(f"Saved {len(references)} reference inputs/outputs to {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Train snake classification model")
    parser.add_argument("--train-manifest", default="data/splits/train.csv")
    parser.add_argument("--val-manifest", default="data/splits/val.csv")
    parser.add_argument("--test-manifest", default="data/splits/test.csv")
    parser.add_argument("--images-root", default="data/raw", help="Root directory containing source image folders")
    parser.add_argument("--output-dir", default="models/exp1", help="Output directory for models and logs")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--lr-backbone", type=float, default=1e-5, help="LR for unfrozen backbone layers")
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument("--freeze-backbone", action="store_true", default=True)
    parser.add_argument("--unfreeze-epoch", type=int, default=10, help="Epoch to unfreeze backbone")
    parser.add_argument("--class-weighting", action="store_true", default=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--num-workers", type=int, default=4)
    parser.add_argument("--export-tflite", action="store_true")
    args = parser.parse_args()
    
    # Set seeds
    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    random.seed(args.seed)
    torch.backends.cudnn.deterministic = True
    
    # Device
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    # Output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Transforms
    train_transform = get_transforms(is_train=True)
    val_transform = get_transforms(is_train=False)
    
    # Datasets
    images_root = Path(args.images_root)
    train_dataset = SnakeDataset(Path(args.train_manifest), images_root, train_transform, is_train=True)
    val_dataset = SnakeDataset(Path(args.val_manifest), images_root, val_transform, is_train=False)
    test_dataset = SnakeDataset(Path(args.test_manifest), images_root, val_transform, is_train=False)
    
    # Class weights
    if args.class_weighting:
        class_weights = compute_class_weight(
            class_weight="balanced",
            classes=np.arange(NUM_CLASSES),
            y=train_dataset.targets
        )
        class_weights = torch.FloatTensor(class_weights).to(device)
        print(f"Class weights: {class_weights}")
    else:
        class_weights = None
    
    # Sampler for balanced training
    if args.class_weighting:
        sample_weights = [class_weights[t].item() for t in train_dataset.targets]
        sampler = WeightedRandomSampler(sample_weights, len(sample_weights), replacement=True)
        train_loader = DataLoader(
            train_dataset, batch_size=args.batch_size, sampler=sampler,
            num_workers=args.num_workers, pin_memory=True
        )
    else:
        train_loader = DataLoader(
            train_dataset, batch_size=args.batch_size, shuffle=True,
            num_workers=args.num_workers, pin_memory=True
        )
    
    val_loader = DataLoader(
        val_dataset, batch_size=args.batch_size, shuffle=False,
        num_workers=args.num_workers, pin_memory=True
    )
    test_loader = DataLoader(
        test_dataset, batch_size=args.batch_size, shuffle=False,
        num_workers=args.num_workers, pin_memory=True
    )
    
    # Model
    model = create_model(NUM_CLASSES, freeze_backbone=args.freeze_backbone).to(device)
    print(f"Model: {sum(p.numel() for p in model.parameters())} params, "
          f"{sum(p.numel() for p in model.parameters() if p.requires_grad)} trainable")
    
    # Loss and optimizer
    criterion = nn.CrossEntropyLoss(weight=class_weights)
    optimizer = optim.AdamW([
        {"params": model.classifier.parameters(), "lr": args.lr},
        {"params": model.features.parameters(), "lr": args.lr_backbone}
    ], weight_decay=args.weight_decay)
    
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="max", patience=3, factor=0.5)
    
    # Training loop
    best_val_acc = 0.0
    best_metrics = None
    
    for epoch in range(1, args.epochs + 1):
        # Unfreeze backbone at specified epoch
        if epoch == args.unfreeze_epoch and args.freeze_backbone:
            print(f"\nUnfreezing backbone at epoch {epoch}")
            for param in model.features.parameters():
                param.requires_grad = True
            # Recreate optimizer with all params
            optimizer = optim.AdamW(model.parameters(), lr=args.lr_backbone, weight_decay=args.weight_decay)
        
        train_loss, train_acc = train_one_epoch(model, train_loader, criterion, optimizer, device, epoch)
        val_loss, val_acc, val_metrics = evaluate(model, val_loader, criterion, device, "Val")
        
        scheduler.step(val_acc)
        
        print(f"Epoch {epoch}: Train Loss={train_loss:.4f} Acc={train_acc:.2f}% | "
              f"Val Loss={val_loss:.4f} Acc={val_acc:.2f}% | "
              f"VCH Rate={val_metrics['venomous_called_harmless_rate']:.2f}%")
        
        # Save best model
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_metrics = val_metrics
            torch.save({
                "epoch": epoch,
                "model_state_dict": model.state_dict(),
                "optimizer_state_dict": optimizer.state_dict(),
                "val_acc": val_acc,
                "val_metrics": val_metrics,
                "class_labels": GROUP_LABELS
            }, output_dir / "best_model.pth")
            print(f"  ✓ Saved best model (val_acc={val_acc:.2f}%)")
    
    # Final evaluation on test set
    print("\n=== Final Test Evaluation ===")
    checkpoint = torch.load(output_dir / "best_model.pth")
    model.load_state_dict(checkpoint["model_state_dict"])
    test_loss, test_acc, test_metrics = evaluate(model, test_loader, criterion, device, "Test")
    
    # Save metrics
    all_metrics = {
        "best_epoch": checkpoint["epoch"],
        "best_val_acc": best_val_acc,
        "val_metrics": best_metrics,
        "test_metrics": test_metrics,
        "class_labels": GROUP_LABELS
    }
    
    with open(output_dir / "metrics.json", "w") as f:
        json.dump(all_metrics, f, indent=2)
    
    print(f"\nTest Accuracy: {test_acc:.2f}%")
    print(f"Venomous-Called-Harmless Rate: {test_metrics['venomous_called_harmless_rate']:.2f}%")
    print(f"Per-class recall:")
    for label in GROUP_LABELS:
        print(f"  {label}: {test_metrics['per_class'][label]['recall']:.3f}")
    
    # Export reference outputs for Kotlin comparison
    save_reference_outputs(model, test_loader, output_dir / "reference_outputs.json", n_samples=20)
    
    # Export TFLite
    if args.export_tflite:
        export_tflite(model, output_dir / "model.tflite")
    
    print(f"\nAll outputs saved to {output_dir}/")


if __name__ == "__main__":
    main()