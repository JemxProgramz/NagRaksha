# Preview verification

## What was checked locally

- The Gradle checks cover the debug and release builds, unit tests and lint. The debug instrumentation APK contains the reference runner. The release build excludes the classifier.
- Python regression tests cover duplicate detection and quarantine, metadata, image loading, observation and hash overlap, calibration, sparse metrics, reference comparison and release identity checks.
- For the training smoke test, only the 142 original SnakeCLEF-based training rows were split again. One CPU epoch used 91 training, 24 validation and 27 test examples. The model got 2 of 27 correct. Two groups were absent from that test subset. These numbers describe a development check only.
- The desktop TFLite interpreter compared both exports against PyTorch using 20 resized validation photos. FP32 and FP16 must match the top class and stay within absolute logit and confidence tolerances of 0.0001 and 0.01 respectively. FP16 compresses large weights while keeping float32 inputs and outputs.
- Signing was checked with a disposable test key. The project signing certificate remains pinned for actual packaging.

## Pending checks

Device parity, camera behavior, airplane mode, budget-phone performance, and GPU execution remain unverified. The photo blur thresholds are provisional until calibrated against actual phone photos. No clinical sign-off, hospital stock calls, representative model evaluation or new public release is recorded here.

## Run checks

Use a JDK with Android SDK 34 and Build Tools 34.0.0. Set ANDROID_HOME and use the repository wrapper.

```powershell
.\gradlew.bat :app:test :app:assembleDebug :app:assembleRelease :app:assembleDebugAndroidTest :app:lintDebug :app:lintRelease
python -m unittest discover -s scripts
```

The Python scripts need Python 3.11 or later, PyTorch, torchvision, scikit-learn, NumPy, Pillow, tqdm and OpenCV. Export also needs ONNX, onnxscript, onnx2tf with the [direct backend](https://github.com/PINTO0309/onnx2tf/blob/main/FLATBUFFER_DIRECT_MIGRATION_GUIDE.md), FlatBuffers and ai-edge-litert. The smoke run used torch 2.13.0 CPU, torchvision 0.28.0, onnx2tf 2.6.9 and ai-edge-litert 2.4.1. The first training run downloads MobileNet weights.

For local datasets, the loader expects `<images-root>/<source>/<path>`. Use actual per-photo licences, observation IDs and SHA-256 digests. See [data readiness](data-readiness.md). Preview `python scripts/dedup.py data/raw` before applying any plan. The optional `--apply` moves flagged files to a sibling quarantine folder by default. Review near matches and regenerate the manifest after changes.

To prepare a separate pilot without overlapping observations or identical photos, use a new output directory. This filter removed 70 rows, including all 60 non-snake examples. The resulting 322 photos do not cover every class.

```powershell
python scripts/split.py --manifest data/india-pilot/manifest.csv --exclude-manifest data/india-snakeclef/manifest.csv --output-dir data/pilot-exclusive
python scripts/collect_licences.py --manifest data/india-snakeclef/manifest.csv --output data/india-snakeclef/licences.json
```

To reproduce the CPU smoke run from the repository root, keep the original validation and test splits aside. The scripts reject checkpoints missing the recorded training and validation identities for evaluation. Metrics from evaluate.py describe raw predictions before rejection.

```powershell
$run = "models/smoke"
$images = "data/india-snakeclef/raw"
python scripts/split.py --manifest data/india-snakeclef/splits/train.csv --output-dir $run
python scripts/train.py --train-manifest "$run/train.csv" --val-manifest "$run/val.csv" --test-manifest "$run/test.csv" --images-root $images --output-dir $run --epochs 1 --batch-size 16 --num-workers 0
python scripts/calibrate_temperature.py --checkpoint "$run/best_model.pth" --val-manifest "$run/val.csv" --images-root $images --output "$run/calibration.json"
python scripts/evaluate.py --model "$run/best_model.pth" --test-manifest "$run/test.csv" --images-root $images --output-dir $run
python scripts/export_tflite.py --checkpoint "$run/best_model.pth" --val-manifest "$run/val.csv" --images-root $images --calibration "$run/calibration.json" --output-dir "$run/export" --fp16
```

For the optional device comparison, install the matching debug app and test APK on a test device. Use a separate device from any installed production build. Put adb on PATH and replace SERIAL with the test device identifier. The runner transfers the model, its card and reference photos to the debug app's private cache. Run again with model_fp16.tflite and `--tolerance 0.01` for FP16.

```powershell
.\gradlew.bat :app:installDebug :app:installDebugAndroidTest
python scripts/compare_outputs.py --pytorch-refs "$run/export/reference_io.json" --tflite-model "$run/export/model_fp32.tflite" --adb-device SERIAL
```

For local packaging, supply NAGRAKSHA_KEYSTORE and NAGRAKSHA_STORE_PASSWORD through the private build environment. The keystore must contain the nagraksha-release alias. Run `python scripts/build_release.py` into a fresh output directory using `--output-dir`. The script reads the embedded version and verifies the signer. Pass `--version` to reject any mismatch. Bump the Android version code and name before a new public release. Tagging and publishing remain separate actions.
