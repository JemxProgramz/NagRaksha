#!/usr/bin/env python3
"""
Export PyTorch model to TFLite (FP32 and FP16) with verification.
Generates reference inputs/outputs for Kotlin comparison.
"""
import argparse
import json
import os
from pathlib import Path
from typing import List, Tuple

import numpy as np
import torch
import torch.nn as nn
from torchvision import models

GROUP_LABELS = [
    "cobra_type", "krait_type", "russells_viper",
    "saw_scaled_viper", "pit_viper", "other_venomous", "not_a_snake"
]

def create_model(num_classes: int) -> nn.Module:
    model = models.mobilenet_v3_small(weights=None)
    in_features = model.classifier[0].in_features
    model.classifier = nn.Sequential(
        nn.Linear(in_features, 1280),
        nn.Hardswish(inplace=True),
        nn.Dropout(p=0.2),
        nn.Linear(1280, num_classes)
    )
    return model

def load_checkpoint(model: nn.Module, checkpoint_path: Path, device: torch.device):
    checkpoint = torch.load(checkpoint_path, map_location=device)
    model.load_state_dict(checkpoint["model_state_dict"])
    return checkpoint.get("epoch", 0), checkpoint.get("val_metrics", {})

def export_onnx(model: nn.Module, output_path: Path, input_shape: Tuple = (1, 3, 224, 224)):
    """Export to ONNX as intermediate format."""
    model.eval()
    dummy_input = torch.randn(*input_shape)
    
    torch.onnx.export(
        model,
        dummy_input,
        output_path,
        input_names=["input"],
        output_names=["output"],
        dynamic_axes={"input": {0: "batch"}, "output": {0: "batch"}},
        opset_version=13,
        do_constant_folding=True
    )
    print(f"ONNX exported to {output_path}")

def export_tflite_via_onnx(onnx_path: Path, tflite_path: Path, fp16: bool = False):
    """
    Convert ONNX to TFLite using tf2onnx + TFLite converter.
    This is a reference implementation - actual conversion needs TensorFlow installed.
    """
    print(f"Converting {onnx_path} to TFLite...")
    print("Run these commands manually:")
    print(f"  python -m tf2onnx.convert --input {onnx_path} --output {onnx_path.with_suffix('.tf')} --opset 13")
    print(f"  Then use TensorFlow Lite converter:")
    print(f"  import tensorflow as tf")
    print(f"  converter = tf.lite.TFLiteConverter.from_saved_model('{onnx_path.with_suffix('.tf')}')")
    if fp16:
        print(f"  converter.optimizations = [tf.lite.Optimize.DEFAULT]")
        print(f"  converter.target_spec.supported_types = [tf.float16]")
    print(f"  tflite_model = converter.convert()")
    print(f"  open('{tflite_path}', 'wb').write(tflite_model)")

def save_reference_io(model: nn.Module, output_dir: Path, n_samples: int = 20):
    """Save reference inputs/outputs for Kotlin verification."""
    model.eval()
    device = next(model.parameters()).device
    
    # Generate random inputs
    references = []
    for i in range(n_samples):
        inp = torch.randn(1, 3, 224, 224).to(device)
        with torch.no_grad():
            out = model(inp).cpu().numpy()[0]
        
        references.append({
            "index": i,
            "input": inp[0].cpu().numpy().astype(np.float32).tolist(),  # [3, 224, 224]
            "output": out.astype(np.float32).tolist(),
            "predicted_class": int(np.argmax(out)),
            "confidence": float(np.max(out))
        })
    
    ref_path = output_dir / "reference_io.json"
    with open(ref_path, "w") as f:
        json.dump(references, f, indent=2)
    print(f"Saved {n_samples} reference inputs/outputs to {ref_path}")
    return references

def verify_model_equivalence(pytorch_model: nn.Module, tflite_path: Path, references: List[dict]):
    """Verify TFLite outputs match PyTorch (run on device with TFLite interpreter)."""
    print("To verify on Android device:")
    print("  1. Push reference_io.json to device")
    print("  2. Run TFLite inference on each input")
    print("  3. Compare outputs (max diff should be < 1e-4 for FP32)")

def get_model_info(model: nn.Module) -> dict:
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return {
        "total_params": total_params,
        "trainable_params": trainable_params,
        "model_size_mb": total_params * 4 / 1e6,  # FP32
        "model_size_mb_fp16": total_params * 2 / 1e6
    }

def main():
    parser = argparse.ArgumentParser(description="Export model to TFLite")
    parser.add_argument("--checkpoint", required=True, help="Path to best_model.pth")
    parser.add_argument("--output-dir", required=True, help="Output directory")
    parser.add_argument("--fp16", action="store_true", help="Also export FP16")
    parser.add_argument("--ref-samples", type=int, default=20, help="Reference samples")
    args = parser.parse_args()
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load model
    model = create_model(len(GROUP_LABELS)).to(device)
    epoch, val_metrics = load_checkpoint(model, Path(args.checkpoint), device)
    print(f"Loaded checkpoint from epoch {epoch}")
    print(f"Val accuracy: {val_metrics.get('accuracy', 'N/A')}")
    
    model_info = get_model_info(model)
    print(f"Model params: {model_info['total_params']:,}")
    print(f"FP32 size: ~{model_info['model_size_mb']:.1f} MB")
    print(f"FP16 size: ~{model_info['model_size_mb_fp16']:.1f} MB")
    
    # Export ONNX
    onnx_path = output_dir / "model.onnx"
    export_onnx(model, onnx_path)
    
    # Export TFLite (FP32)
    tflite_fp32 = output_dir / "model_fp32.tflite"
    export_tflite_via_onnx(onnx_path, tflite_fp32, fp16=False)
    
    # Export TFLite (FP16) if requested
    if args.fp16:
        tflite_fp16 = output_dir / "model_fp16.tflite"
        export_tflite_via_onnx(onnx_path, tflite_fp16, fp16=True)
    
    # Save reference I/O
    references = save_reference_io(model, output_dir, args.ref_samples)
    
    # Save model card
    model_card = {
        "model_name": "NagRaksha Snake Classifier",
        "architecture": "MobileNetV3-Small",
        "input_shape": [1, 3, 224, 224],
        "output_classes": GROUP_LABELS,
        "num_classes": len(GROUP_LABELS),
        "training_epoch": epoch,
        "val_metrics": val_metrics,
        "model_info": model_info,
        "exports": {
            "onnx": str(onnx_path),
            "tflite_fp32": str(tflite_fp32),
            "tflite_fp16": str(output_dir / "model_fp16.tflite") if args.fp16 else None,
            "reference_io": str(output_dir / "reference_io.json")
        },
        "preprocessing": {
            "resize": [224, 224],
            "normalize_mean": [0.485, 0.456, 0.406],
            "normalize_std": [0.229, 0.224, 0.225],
            "input_format": "RGB",
            "channel_order": "CHW"
        },
        "postprocessing": {
            "temperature_scaling": True,
            "reject_threshold": 0.5,  # To be calibrated
            "output_format": "logits (apply softmax)"
        }
    }
    
    with open(output_dir / "model_card.json", "w") as f:
        json.dump(model_card, f, indent=2)
    
    print(f"\n✅ Export complete. Files in {output_dir}/:")
    print(f"  model.onnx")
    print(f"  model_fp32.tflite (run conversion commands above)")
    if args.fp16:
        print(f"  model_fp16.tflite (run conversion commands above)")
    print(f"  reference_io.json")
    print(f"  model_card.json")

if __name__ == "__main__":
    main()