#!/usr/bin/env python3
"""
Compare Python (PyTorch) and Kotlin (TFLite) outputs on reference images.
Run on Android device via ADB or in Python with TFLite runtime.
"""
import argparse
import json
import numpy as np
from pathlib import Path
from typing import List, Dict

def load_references(ref_path: Path) -> List[Dict]:
    with open(ref_path) as f:
        return json.load(f)

def compare_outputs(pytorch_outputs: List[Dict], tflite_outputs: List[Dict]):
    """Compare PyTorch and TFLite outputs."""
    print(f"{'Idx':<4} {'Max Diff':<10} {'Mean Diff':<10} {'Class Match':<12} {'Conf Diff':<10}")
    print("-" * 50)
    
    all_match = True
    max_diffs = []
    
    for pt, tf in zip(pytorch_outputs, tflite_outputs):
        pt_out = np.array(pt["output"], dtype=np.float32)
        tf_out = np.array(tf["output"], dtype=np.float32)
        
        diff = np.abs(pt_out - tf_out)
        max_diff = diff.max()
        mean_diff = diff.mean()
        
        pt_class = pt["predicted_class"]
        tf_class = tf["predicted_class"]
        class_match = "✓" if pt_class == tf_class else "✗"
        if pt_class != tf_class:
            all_match = False
        
        conf_diff = abs(pt["confidence"] - tf["confidence"])
        
        max_diffs.append(max_diff)
        print(f"{pt['index']:<4} {max_diff:<10.6f} {mean_diff:<10.6f} {class_match:<12} {conf_diff:<10.6f}")
    
    print("-" * 50)
    print(f"Overall max diff: {max(max_diffs):.6f}")
    print(f"Overall mean diff: {np.mean(max_diffs):.6f}")
    print(f"Class match: {'All ✓' if all_match else 'Mismatch ✗'}")
    
    return all_match, max_diffs

def compare_on_device_via_adb(ref_path: Path, tflite_model: Path, device_serial: str = None):
    """
    Push reference inputs to device, run TFLite inference, pull outputs.
    This is a reference implementation - requires adb and TFLite benchmark tool.
    """
    import subprocess
    
    adb_cmd = ["adb"]
    if device_serial:
        adb_cmd.extend(["-s", device_serial])
    
    # Push reference file
    print("Pushing reference inputs to device...")
    subprocess.run(adb_cmd + ["push", str(ref_path), "/sdcard/reference_io.json"], check=True)
    
    # Push model
    print("Pushing TFLite model...")
    subprocess.run(adb_cmd + ["push", str(tflite_model), "/sdcard/model.tflite"], check=True)
    
    # Run benchmark tool (if available)
    # adb shell /data/local/tmp/benchmark_model --graph=/sdcard/model.tflite --input_layer=input --input_layer_type=0 --input_layer_shape=1,224,224,3 --input_file=/sdcard/reference_inputs.bin --output_file=/sdcard/tflite_outputs.bin
    
    print("Run this on device:")
    print("  adb shell")
    print("  # Use TFLite benchmark tool or custom runner")
    
    return None

def main():
    parser = argparse.ArgumentParser(description="Compare PyTorch and TFLite outputs")
    parser.add_argument("--pytorch-refs", required=True, help="reference_io.json from training")
    parser.add_argument("--tflite-outputs", help="TFLite outputs JSON (from device)")
    parser.add_argument("--adb-device", help="ADB device serial for on-device comparison")
    parser.add_argument("--tflite-model", help="TFLite model path for ADB push")
    args = parser.parse_args()
    
    if args.tflite_outputs:
        # Compare two JSON files
        pt_refs = load_references(Path(args.pytorch_refs))
        tf_refs = load_references(Path(args.tflite_outputs))
        
        if len(pt_refs) != len(tf_refs):
            print(f"ERROR: Different number of samples ({len(pt_refs)} vs {len(tf_refs)})")
            return 1
        
        match, _ = compare_outputs(pt_refs, tf_refs)
        return 0 if match else 1
    
    elif args.adb_device and args.tflite_model:
        # On-device comparison
        compare_on_device_via_adb(Path(args.pytorch_refs), Path(args.tflite_model), args.adb_device)
        return 0
    
    else:
        print("Usage:")
        print("  Compare files: python compare_outputs.py --pytorch-refs ref.json --tflite-outputs tflite.json")
        print("  On-device:     python compare_outputs.py --pytorch-refs ref.json --adb-device <serial> --tflite-model model.tflite")
        return 1

if __name__ == "__main__":
    exit(main())