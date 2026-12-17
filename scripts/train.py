#!/usr/bin/env python3
"""
Training script: MobileNetV3-Small with frozen backbone, classification head fine-tuning.
Supports class weighting, temperature scaling, and TFLite export.
"""
import argparse
import json
import hashlib
from PIL import Image
from reporting import percent
from split import load_manifest, identities, disjoint
from manifest import GROUP_LABELS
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
        
        self.samples = load_manifest(manifest_path)
        if not self.samples:
            raise ValueError(f"Empty dataset: {manifest_path}")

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
        path = Path(sample["source"]) / sample["path"]
        if (path.anchor or ".." in path.parts or not sample["source"].strip()
                or not (self.images_root / path).resolve().is_relative_to(self.images_root.resolve())):
            raise ValueError(f"Invalid image path: {path}")
        img_path = self.images_root / path
        with img_path.open("rb") as f:
            if sample.get("sha256"):
                if hashlib.file_digest(f, "sha256").hexdigest() != sample["sha256"].strip().lower():
                    raise ValueError(f"Image hash mismatch: {img_path}")
                f.seek(0)
            with Image.open(f) as original:
                image = original.convert("RGB")

        if self.transform:
            image = self.transform(image)
        
        target = self.targets[idx]
        return image, target, sample["observation_id"], path.as_posix()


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


def create_model(num_classes: int, freeze_backbone: bool = True, pretrained: bool = True) -> nn.Module:
    """Create MobileNetV3-Small with custom classification head."""
    model = models.mobilenet_v3_small(weights=MobileNet_V3_Small_Weights.IMAGENET1K_V1 if pretrained else None)
    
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


def load_model(checkpoint_path, device):
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
    if checkpoint["class_labels"] != GROUP_LABELS:
        raise ValueError("Checkpoint label order differs from the manifest")
    model = create_model(NUM_CLASSES, pretrained=False)
    model.load_state_dict(checkpoint["model_state_dict"])
    return model.to(device).eval(), checkpoint


def class_metrics(targets, preds):
    indices = list(range(NUM_CLASSES))
    report = classification_report(targets, preds, labels=indices, target_names=GROUP_LABELS,
                                   output_dict=True, zero_division=0)
    for label in GROUP_LABELS:
        if not report[label]["support"]:
            report[label]["recall"] = None
    return {label: report[label] for label in GROUP_LABELS}, confusion_matrix(targets, preds, labels=indices)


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
    for images, targets, _, _ in pbar:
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
        for images, targets, obs_ids, _ in pbar:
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
    
    report, cm = class_metrics(all_targets, all_preds)
    venomous_total = int(cm[:-1].sum())
    vch_rate = float(cm[:-1, -1].sum()) / venomous_total * 100 if venomous_total else None

    metrics = {
        "loss": avg_loss,
        "accuracy": accuracy,
        "per_class": report,
        "confusion_matrix": cm.tolist(),
        "venomous_called_harmless_rate": vch_rate,
        "venomous_total": venomous_total
    }
    
    return avg_loss, accuracy, metrics


def format_vch(metrics):
    rate = metrics["venomous_called_harmless_rate"]
    return "unavailable" if rate is None else f"{rate:.2f}%"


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
    
    train_ids, val_ids, test_ids = [identities(dataset.samples)
                                   for dataset in (train_dataset, val_dataset, test_dataset)]
    if not disjoint(train_ids, val_ids, test_ids):
        parser.error("Overlapping observations or images across splits")
    if args.epochs < 1:
        parser.error("At least one epoch is required")

    # Class weights
    if set(train_dataset.targets) != set(range(NUM_CLASSES)):
        parser.error("Training requires examples from all seven classes")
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
    best_val_acc = -1.0
    best_metrics = None
    
    for epoch in range(1, args.epochs + 1):
        # Unfreeze backbone at specified epoch
        if epoch == args.unfreeze_epoch and args.freeze_backbone:
            print(f"\nUnfreezing backbone at epoch {epoch}")
            for param in model.features.parameters():
                param.requires_grad = True
            optimizer.param_groups[0]["lr"] = args.lr_backbone
        
        train_loss, train_acc = train_one_epoch(model, train_loader, criterion, optimizer, device, epoch)
        val_loss, val_acc, val_metrics = evaluate(model, val_loader, criterion, device, "Val")
        
        scheduler.step(val_acc)
        
        print(f"Epoch {epoch}: Train Loss={train_loss:.4f} Acc={train_acc:.2f}% | "
              f"Val Loss={val_loss:.4f} Acc={val_acc:.2f}% | "
              f"VCH Rate={format_vch(val_metrics)}")
        
        # Save best model
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_metrics = val_metrics
            torch.save({
                "epoch": epoch,
                "train_ids": train_ids, "val_ids": val_ids,
                "model_state_dict": model.state_dict(),
                "optimizer_state_dict": optimizer.state_dict(),
                "val_acc": val_acc,
                "val_metrics": val_metrics,
                "class_labels": GROUP_LABELS
            }, output_dir / "best_model.pth")
            print(f"  Saved best model (val_acc={val_acc:.2f}%)")
    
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
    print(f"Venomous-Called-Harmless Rate: {format_vch(test_metrics)}")
    print(f"Per-class recall:")
    for label in GROUP_LABELS:
        print(f"  {label}: {percent(test_metrics['per_class'][label]['recall'])}")
    
    from export_tflite import save_reference_io, export_tflite
    references = save_reference_io(model, output_dir, val_loader)
    if args.export_tflite:
        export_tflite(model, output_dir, references)

    print(f"\nAll outputs saved to {output_dir}/")


if __name__ == "__main__":
    main()
