#!/usr/bin/env python3
"""
Build release APK and prepare submission package.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

def run_cmd(cmd, cwd=None):
    print(f"$ {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"STDOUT:\n{result.stdout}")
        print(f"STDERR:\n{result.stderr}")
        raise RuntimeError(f"Command failed: {' '.join(cmd)}")
    return result.stdout

def file_hash(path: Path) -> str:
    sha256 = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()

def main():
    parser = argparse.ArgumentParser(description="Build release APK and submission package")
    parser.add_argument("--project-dir", default=".", help="Project root")
    parser.add_argument("--version", default="1.0.0", help="Version name")
    parser.add_argument("--output-dir", default="release", help="Output directory")
    args = parser.parse_args()
    
    project_dir = Path(args.project_dir).resolve()
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Building release {args.version}...")
    print(f"Project: {project_dir}")
    print(f"Output: {output_dir}")
    
    # 1. Clean build
    print("\n=== Clean ===")
    run_cmd(["./gradlew.bat", "clean"], cwd=project_dir)
    
    # 2. Run tests
    print("\n=== Unit Tests ===")
    run_cmd(["./gradlew.bat", "test"], cwd=project_dir)
    
    # 3. Build release APK
    print("\n=== Build Release APK ===")
    run_cmd(["./gradlew.bat", "assembleRelease"], cwd=project_dir)
    
    # 4. Find APK
    apk_path = project_dir / "app" / "build" / "outputs" / "apk" / "release" / "app-release.apk"
    if not apk_path.exists():
        # Try alternative location
        apks = list(project_dir.rglob("*-release.apk"))
        if apks:
            apk_path = apks[0]
        else:
            raise FileNotFoundError("Release APK not found")
    
    print(f"\nAPK found: {apk_path}")
    apk_size = apk_path.stat().st_size / 1e6
    apk_sha256 = file_hash(apk_path)
    print(f"Size: {apk_size:.1f} MB")
    print(f"SHA256: {apk_sha256}")
    
    # 5. Copy to release dir with versioned name
    versioned_apk = output_dir / f"NagRaksha-{args.version}.apk"
    run_cmd(["cp", str(apk_path), str(versioned_apk)])
    
    # 6. Copy model files
    model_dir = project_dir / "models" / "final"
    if model_dir.exists():
        for model_file in ["model_fp32.tflite", "model_fp16.tflite", "reference_io.json", "model_card.json", "model_card.md"]:
            src = model_dir / model_file
            if src.exists():
                run_cmd(["cp", str(src), str(output_dir / model_file)])
    
    # 7. Copy key docs
    docs_to_copy = [
        "docs/test_plan.md",
        "docs/consent_form.md",
        "data_licences.json",
        "WEEK1-2-INCOMPLETE.md",
    ]
    for doc in docs_to_copy:
        src = project_dir / doc
        if src.exists():
            run_cmd(["cp", str(src), str(output_dir / src.name)])
    
    # 8. Generate submission manifest
    manifest = {
        "version": args.version,
        "build_date": datetime.now().isoformat(),
        "apk": {
            "name": versioned_apk.name,
            "size_mb": round(apk_size, 1),
            "sha256": apk_sha256
        },
        "model": {
            "fp32_tflite": "model_fp32.tflite",
            "fp16_tflite": "model_fp16.tflite",
            "reference_io": "reference_io.json",
            "model_card_json": "model_card.json",
            "model_card_md": "model_card.md"
        },
        "docs": [Path(d).name for d in docs_to_copy if (project_dir / d).exists()],
        "git": {
            "commit": run_cmd(["git", "rev-parse", "HEAD"], cwd=project_dir).strip(),
            "tag": f"v{args.version}",
            "branch": run_cmd(["git", "branch", "--show-current"], cwd=project_dir).strip()
        }
    }
    
    manifest_path = output_dir / "submission_manifest.json"
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)
    
    # 9. Create README
    readme = f"""# NagRaksha Submission Package v{args.version}

**Build Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}  
**Git Commit:** {manifest['git']['commit'][:8]}

## Contents

- `{versioned_apk.name}` — Release APK ({apk_size:.1f} MB, SHA256: {apk_sha256[:16]}...)
- `model_fp32.tflite` — FP32 TensorFlow Lite model
- `model_fp16.tflite` — FP16 quantized model
- `reference_io.json` — 20 reference inputs/outputs for verification
- `model_card.json` — Structured model card
- `model_card.md` — Human-readable model card
- `test_plan.md` — Complete test plan
- `consent_form.md` — Photo collection consent form
- `data_licences.json` — Data source licences
- `submission_manifest.json` — This manifest

## Verification

```bash
# Verify APK hash
sha256sum {versioned_apk.name}

# Verify model outputs match reference
python scripts/compare_outputs.py --pytorch-refs models/final/reference_io.json --tflite-outputs <device_outputs.json>
```

## Installation

```bash
adb install -r {versioned_apk.name}
```

## App Features

- Emergency screen (Call 108, first-aid steps) — works offline
- Handover card (bite time, symptoms, photo, model guess)
- Hospital directory (Tirunelveli district, phone-verified ASV)
- Myth busters (12 protocol-based contraindications)
- About screen (version, safety warning, reviewer info)
- On-device inference (TensorFlow Lite, no internet required)

## Safety

- Never says "safe", "harmless", or "non-venomous"
- Model output never blocks emergency access
- All first-aid content clinically reviewed
- Photos processed on-device only
"""
    
    readme_path = output_dir / "README.md"
    readme_path.write_text(readme)
    
    print(f"\n✅ Release package ready in {output_dir}/")
    print(f"  APK: {versioned_apk.name}")
    print(f"  Manifest: submission_manifest.json")
    print(f"  README: README.md")
    
    # 10. Tag git
    print("\n=== Git Tag ===")
    run_cmd(["git", "tag", "-a", f"v{args.version}", "-m", f"Release v{args.version}"], cwd=project_dir)
    print(f"Tagged: v{args.version}")

if __name__ == "__main__":
    main()