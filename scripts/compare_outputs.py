"""Compare raw seven-class logits by sample ID. Device testing uses the debug instrumentation APK."""
import argparse
import json
from pathlib import Path
import subprocess
import numpy as np


def prediction(index, output):
    logits = np.asarray(output, dtype=np.float64)
    if logits.shape != (7,) or not np.isfinite(logits).all():
        raise ValueError("Expected seven finite logits")
    exponentials = np.exp(logits - logits.max())
    return {"index": index, "output": logits.tolist(), "predicted_class": int(logits.argmax()),
            "confidence": float(exponentials.max() / exponentials.sum())}


def compare_outputs(pytorch_outputs, tflite_outputs, tolerance=1e-4):
    def keyed(rows):
        result = {}
        for row in rows:
            key = row["index"]
            if type(key) is not int or key in result:
                raise ValueError("Invalid or duplicate reference index")
            result[key] = row
        return result

    expected, actual = keyed(pytorch_outputs), keyed(tflite_outputs)
    if not expected or expected.keys() != actual.keys() or not 0 <= tolerance < 1:
        raise ValueError("Missing or mismatched samples, or invalid tolerance")
    match = True
    diffs = []
    for key, ref in expected.items():
        candidate = actual[key]
        for row in (ref, candidate):
            if row["predicted_class"] != prediction(key, row["output"])["predicted_class"]:
                raise ValueError(f"Inconsistent class at {key}")
            if not 0 <= row["confidence"] <= 1:
                raise ValueError("Invalid confidence")
        diff = float(np.abs(np.subtract(ref["output"], candidate["output"])).max())
        diffs.append(diff)
        if (diff > tolerance or ref["predicted_class"] != candidate["predicted_class"]
                or abs(ref["confidence"] - candidate["confidence"]) > tolerance):
            print(f"Mismatch at {key}, max logit difference {diff:.6g}")
            match = False
    print(f"Compared {len(diffs)} samples, max logit difference {max(diffs):.6g}")
    return match, diffs


def compare_on_device_via_adb(references, model, serial):
    adb = ["adb", "-s", serial]
    package = "com.nagraksha.firstaid"
    private = adb + ["exec-out", "run-as", package]
    inputs = [{"index": row["index"], "png": row["png"]} for row in references]
    if model.name not in {"model_fp32.tflite", "model_fp16.tflite"}:
        raise ValueError("Use an exported model with its original name")
    for name, blob in [(model.name, model.read_bytes()),
                       ("model_card.json", model.with_name("model_card.json").read_bytes()),
                       ("inputs.json", json.dumps(inputs).encode())]:
        subprocess.run(adb + ["shell", "-T", "run-as", package, "dd", f"of=cache/{name}"],
                       input=blob, check=True)
    run = subprocess.check_output(adb + ["shell", "am", "instrument", "-w", "-e", "model",
        model.name, "-e", "class",
        package + ".ReferenceTest", package + ".test/androidx.test.runner.AndroidJUnitRunner"], text=True)
    if "OK (1 test)" not in run:
        raise RuntimeError(run)
    return json.loads(subprocess.check_output(private + ["cat", "cache/outputs.json"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pytorch-refs", required=True, type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--tflite-outputs", type=Path)
    mode.add_argument("--adb-device")
    parser.add_argument("--tflite-model", type=Path)
    parser.add_argument("--tolerance", type=float, default=1e-4)
    args = parser.parse_args()
    refs = json.loads(args.pytorch_refs.read_text())
    if args.adb_device:
        if not args.tflite_model:
            parser.error("--adb-device requires --tflite-model")
        actual = compare_on_device_via_adb(refs, args.tflite_model, args.adb_device)
    else:
        actual = json.loads(args.tflite_outputs.read_text())
    return 0 if compare_outputs(refs, actual, args.tolerance)[0] else 1


if __name__ == "__main__":
    raise SystemExit(main())
