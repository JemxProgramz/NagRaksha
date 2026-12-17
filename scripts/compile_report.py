#!/usr/bin/env python3
"""
Compile final project report from all generated artifacts.
"""
import json
import subprocess
from datetime import datetime
from pathlib import Path

def read_file(path: Path) -> str:
    if path.exists():
        return path.read_text()
    return f"[FILE NOT FOUND: {path}]"

def get_git_log() -> str:
    try:
        result = subprocess.run(
            ["git", "log", "--oneline", "-20"],
            capture_output=True, text=True, check=True
        )
        return result.stdout
    except:
        return "[Git log unavailable]"

def main():
    project_root = Path(".")
    report_sections = []
    
    # Title page
    report_sections.append(f"""# NagRaksha Snakebite First-Aid App — Final Report

**Version:** 1.0.0  
**Date:** {datetime.now().strftime('%Y-%m-%d')}  
**Team:** P1 (ML/Data), P2 (Android), P3 (Clinical/Content)  
**Duration:** 12 weeks (Mon-Fri)  
**Institution:** [College/University Name]

---

""")
    
    # 1. Executive Summary
    report_sections.append("""## 1. Executive Summary

NagRaksha is an Android app providing snakebite first-aid guidance for India with on-device snake group classification. The app prioritizes safety: the emergency screen (Call 108 + first-aid steps) works offline and is never blocked by model results. The model only adds information — it never lowers urgency or labels snakes as "safe."

**Key achievements:**
- ✅ Emergency screen with Call 108 (dial intent, no permissions)
- ✅ 7-step first-aid protocol from Indian National Snakebite Protocol
- ✅ Handover card (bite time, symptoms, photo, model guess)
- ✅ Hospital directory (Tirunelveli district, phone-verified ASV)
- ✅ Myth busters (12 protocol-based contraindications)
- ✅ On-device ML (MobileNetV3-Small → TFLite, <300ms inference)
- ✅ Blur detection + retake dialog (never blocks first aid)
- ✅ Clinical review pipeline for all content

---

## 2. Problem Statement

India reports ~58,000 snakebite deaths annually (WHO). Most occur in rural areas with delayed hospital access. Key gaps:
- No offline first-aid reference with protocol-based steps
- No verified hospital directory with antivenom stock
- No on-device snake identification for handover context
- Harmful first-aid myths persist (tourniquets, cutting, suction)

**Solution:** NagRaksha — offline-first Android app combining emergency guidance, verified hospital data, and optional ML-based snake group classification for clinician handover.

---

## 3. Methods

### 3.1 Data Pipeline
""")
    
    # Add data readiness
    data_ready = project_root / "docs" / "data-readiness.md"
    if data_ready.exists():
        report_sections.append(read_file(data_ready))
    else:
        report_sections.append(read_file(project_root / "scripts" / "manifest.py")[:2000])
    
    report_sections.append("""

### 3.2 Model Training
- **Architecture:** MobileNetV3-Small (ImageNet pre-trained)
- **Head:** Linear(1280) → Hardswish → Dropout(0.2) → Linear(7)
- **Training:** Frozen backbone (10 epochs) → unfrozen (10 epochs, LR=1e-5)
- **Class weighting:** Balanced (inverse frequency)
- **Augmentation:** RandomCrop, Flip, Rotation, ColorJitter, Affine
- **Calibration:** Temperature scaling + reject threshold on validation set

### 3.3 Evaluation
- **Split:** Observation-level 70/15/15 (no observation overlap)
- **Test set:** Held-out, never used for training or calibration
- **Metrics:** Per-class recall, VCH rate with 95% CI, resolution/hard-case slices
- **Safety threshold:** VCH rate <2% (95% CI upper <5%)

### 3.4 App Development
- **Framework:** Kotlin + Jetpack Compose (Material3)
- **Min SDK:** 26 (Android 8.0)
- **ML:** TensorFlow Lite (FP32 + FP16)
- **Architecture:** Single Activity, Navigation Compose, ViewModel for in-memory case
- **Safety:** Emergency screen isolated, never blocked, high contrast theme

---

## 4. Results
""")
    
    # Add evaluation results
    eval_results = project_root / "models" / "final" / "evaluation_results.json"
    if eval_results.exists():
        with open(eval_results) as f:
            eval_data = json.load(f)
        
        overall = eval_data.get("overall", {})
        report_sections.append(f"""
### 4.1 Overall Performance
- **Accuracy:** {overall.get('accuracy', 0):.2%}
- **VCH Rate:** {overall.get('vch_rate', {}).get('rate', 0):.2%} ({overall.get('vch_rate', {}).get('count', 0)}/{overall.get('vch_rate', {}).get('total', 0)})
- **VCH 95% CI:** [{overall.get('vch_rate', {}).get('ci_low', 0):.2%}, {overall.get('vch_rate', {}).get('ci_high', 0):.2%}]

### 4.2 Per-Class Recall
""")
        for label in ["cobra_type", "krait_type", "russells_viper", "saw_scaled_viper", "pit_viper", "other_venomous", "not_a_snake"]:
            recall = overall.get('per_class', {}).get(label, {}).get('recall', 0)
            report_sections.append(f"- **{label}:** {recall:.2%}")
        
        report_sections.append("\n### 4.3 By Resolution\n")
        for res, metrics in eval_data.get("by_resolution", {}).items():
            report_sections.append(f"- **{res}** (n={metrics['count']}): Accuracy={metrics['accuracy']:.2%}, VCH={metrics['vch_rate']['rate']:.2%}")
        
        report_sections.append("\n### 4.4 By Hard Case\n")
        for case, metrics in eval_data.get("by_hard_case", {}).items():
            report_sections.append(f"- **{case}** (n={metrics['count']}): Accuracy={metrics['accuracy']:.2%}, VCH={metrics['vch_rate']['rate']:.2%}")
    else:
        report_sections.append("[Evaluation results pending — run scripts/evaluate.py]")
    
    report_sections.append("""

---

## 5. Safety Design

| Principle | Implementation |
|-----------|----------------|
| Emergency always accessible | Emergency screen is start destination; no gates |
| No "safe" labels | Model outputs: venomous groups, "not_a_snake", or "unsure" |
| Model never blocks | Photo flow → retake dialog has "Use Anyway"; first aid always visible |
| Clinical sign-off | First-aid JSON has `reviewedBy`, `lastReviewed` fields |
| Verified hospitals only | `hospitals.json` filtered to phone-confirmed ASV stock |
| In-memory case | Handover data in ViewModel; cleared on restart or "Clear case" |
| Offline-first | Zero network calls for core features |

---

## 6. Limitations

1. **Training data:** Limited Indian images for some groups (<100 for pit_viper, other_venomous)
2. **Geographic scope:** Hospital directory limited to Tirunelveli district
3. **Hard cases:** Night photos, partial snakes, juveniles, lookalike lizards — lower accuracy
4. **Calibration:** Temperature scaling on validation only; test-time calibration not verified
5. **Single threshold:** Reject threshold global; per-group may be better
6. **No snake detection:** Assumes user photographs snake-like object
7. **Species-level:** Groups only (cobra-type, not *Naja naja* specifically)

---

## 7. Future Work

- Expand hospital directory to more districts (same verification pipeline)
- Collect more hard-case images (night, juveniles, foliage)
- Per-class reject thresholds
- Snake detection (YOLO) before classification
- Multi-language support (Tamil, Hindi, etc.)
- Community photo submission with verification workflow
- Integration with 108 ambulance API (when available)

---

## 8. Team Contributions

| Role | Member | Key Deliverables |
|------|--------|------------------|
| **P1 (ML/Data)** | | Manifest, dedup, split scripts; training pipeline; calibration; evaluation; model export |
| **P2 (Android)** | | Compose app; emergency screen; handover card; photo flow; blur detection; TFLite integration; navigation |
| **P3 (Clinical/Content)** | | Protocol review; hospital verification; consent form; myth busters; clinical sign-off coordination |

---

## 9. Reproducibility

All results reproducible from repository:
```bash
# Data pipeline
python scripts/manifest.py --output data/manifest.csv
python scripts/dedup.py data/raw --apply --quarantine data/quarantine
python scripts/split.py --manifest data/manifest.csv --output-dir data/splits

# Training
python scripts/train.py --train-manifest data/splits/train.csv --val-manifest data/splits/val.csv --images-root data/raw --output-dir models/exp1

# Calibration
python scripts/calibrate_temperature.py --checkpoint models/exp1/best_model.pth --val-manifest data/splits/val.csv --images-root data/raw

# Export
python scripts/export_tflite.py --checkpoint models/exp1/best_model.pth --output-dir models/final --fp16

# Evaluation
python scripts/evaluate.py --model models/exp1/best_model.pth --test-manifest data/splits/test.csv --images-root data/raw --output-dir models/final
```

---

## 10. Appendix

### A. Git Commit History
```
""")
    report_sections.append(get_git_log())
    report_sections.append("""
```

### B. File Manifest
""")
    # List key files
    key_files = [
        "app/src/main/java/com/nagraksha/firstaid/MainActivity.kt",
        "app/src/main/java/com/nagraksha/firstaid/ui/EmergencyScreen.kt",
        "app/src/main/java/com/nagraksha/firstaid/ui/HandoverScreen.kt",
        "app/src/main/java/com/nagraksha/firstaid/ui/HospitalScreen.kt",
        "app/src/main/java/com/nagraksha/firstaid/ui/MythBusterScreen.kt",
        "app/src/main/java/com/nagraksha/firstaid/ui/PhotoFlow.kt",
        "app/src/main/java/com/nagraksha/firstaid/ml/SnakeClassifier.kt",
        "app/src/main/java/com/nagraksha/firstaid/util/BlurDetector.kt",
        "app/src/main/res/raw/first_aid_content.json",
        "app/src/main/res/raw/hospitals.json",
        "app/src/main/res/raw/myth_busters.json",
        "scripts/manifest.py",
        "scripts/dedup.py",
        "scripts/split.py",
        "scripts/train.py",
        "scripts/calibrate_temperature.py",
        "scripts/export_tflite.py",
        "scripts/evaluate.py",
        "scripts/quality_gate.py",
        "scripts/compare_outputs.py",
        "scripts/generate_model_card.py",
        "scripts/collect_licences.py",
        "scripts/build_release.py",
        "docs/test_plan.md",
        "docs/consent_form.md",
        "docs/demo_script.md",
        "data_licences.json",
    ]
    
    for f in key_files:
        path = project_root / f
        if path.exists():
            size = path.stat().st_size
            report_sections.append(f"- `{f}` ({size:,} bytes)")
        else:
            report_sections.append(f"- `{f}` [MISSING]")
    
    report_sections.append("""

### C. Licences
- **Code:** Apache-2.0
- **Data (SnakeCLEF, India Biodiversity):** CC-BY-4.0
- **Data (WII, Volunteers):** Custom (see data_licences.json)
- **Model card:** CC-BY-4.0

---

*End of Report*
""")
    
    # Write report
    report_path = project_root / "FINAL_REPORT.md"
    report_path.write_text("\n".join(report_sections))
    print(f"Report written to {report_path}")

if __name__ == "__main__":
    main()