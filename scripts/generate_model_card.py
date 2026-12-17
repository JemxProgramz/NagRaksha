#!/usr/bin/env python3
"""
Generate model card (markdown) with data provenance, groups, limits, and evaluation.
Follows Google Model Card Toolkit format.
"""
import argparse
import json
from pathlib import Path
from reporting import format_vch, percent
from datetime import datetime

def generate_model_card(args):
    # Load evaluation results
    with open(args.eval_results) as f:
        eval_results = json.load(f)
    
    # Load calibration
    with open(args.calibration) as f:
        calibration = json.load(f)
    
    # Load data readiness
    with open(args.data_readiness) as f:
        data_ready = json.load(f)
    
    # Load split summary
    with open(args.split_summary) as f:
        split_summary = json.load(f)
    
    # Load hospital info
    with open(args.hospitals) as f:
        hospitals = json.load(f)
    
    card = f"""# Model Card: NagRaksha Snake Classifier

**Version:** {args.version}  
**Date:** {datetime.now().strftime('%Y-%m-%d')}  
**Authors:** NagRaksha Team (P1: ML, P2: Android, P3: Clinical)  
**License:** See the per-photo manifest

---

## Model Overview

**Purpose:** On-device snake group classification for Indian snakebite first-aid reference app.  
**Task:** Image classification (7 groups)  
**Architecture:** MobileNetV3-Small (frozen backbone + fine-tuned head)  
**Framework:** PyTorch → ONNX → TensorFlow Lite (FP32/FP16)  
**Input:** 224×224 RGB image (normalized ImageNet stats)  
**Output:** 7-class logits (apply softmax + temperature scaling)  
**Deployment:** Debug instrumentation only

---

## Intended Use

**Primary use:** Developer testing of the offline classifier. Handover only attaches a photo.
**Not for:** Diagnosis, triage decisions, or replacing clinical judgment.  
**Safety critical:** Model output **never blocks** access to emergency screen, Call 108, or first-aid steps.  
**Never says:** "safe", "harmless", "non-venomous" — only adds information, never lowers urgency.

---

## Training Data

### Sources
"""
    
    for source, info in data_ready.get("sources", {}).items():
        card += f"- **{source}**: {info.get('count', 'N/A')} images, licence: {info.get('licences', 'unavailable')}\n"
    
    card += f"""
### Group Distribution (Training Split)
"""
    for group, count in split_summary.get("group_distribution", {}).get("train", {}).items():
        card += f"- {group}: {count}\n"
    
    card += f"""
### Splits
- **Train:** {split_summary['counts']['train']['images']} images ({split_summary['counts']['train']['observations']} observations)
- **Val:** {split_summary['counts']['val']['images']} images ({split_summary['counts']['val']['observations']} observations)  
- **Test:** {split_summary['counts']['test']['images']} images ({split_summary['counts']['test']['observations']} observations)
- **Split method:** Observation-level 70/15/15 (no observation in multiple splits)
- **Random seed:** {split_summary.get('seed', 42)}

---

## Model Groups (7 classes)

| Index | Group | Medically Significant | Notes |
|-------|-------|----------------------|-------|
| 0 | cobra_type | Yes | *Naja naja*, *N. kaouthia* |
| 1 | krait_type | Yes | *Bungarus caeruleus*, *B. fasciatus* |
| 2 | russells_viper | Yes | *Daboia russelii* |
| 3 | saw_scaled_viper | Yes | *Echis carinatus* |
| 4 | pit_viper | Yes | *Trimeresurus*, *Craspedocephalus* |
| 5 | other_venomous | Yes | Other venomous snakes |
| 6 | not_a_snake | No | Lizards, ropes, worms, etc. |

**Venomous groups:** 0-5 (all except not_a_snake)  
**Critical safety metric:** Venomous-called-harmless (VCH) rate = venomous predicted as not_a_snake

---

## Training Details

- **Backbone:** MobileNetV3-Small (ImageNet pre-trained)
- **Head:** Linear(1280) → Hardswish → Dropout(0.2) → Linear(7)
- **Freezing:** Backbone frozen for first {args.freeze_epochs} epochs, then unfrozen at LR 1e-5
- **Class weighting:** Balanced (inverse frequency)
- **Augmentation:** RandomCrop, HorizontalFlip, Rotation(±15°), ColorJitter, Affine
- **Optimizer:** AdamW (head LR=1e-3, backbone LR=1e-5), weight_decay=1e-4
- **Scheduler:** ReduceLROnPlateau (patience=3, factor=0.5)
- **Epochs:** {args.epochs}
- **Batch size:** {args.batch_size}

---

## Calibration

- **Temperature scaling:** {calibration['temperature']:.4f} (optimized on validation NLL)
- **Reject threshold:** {calibration['reject_threshold']:.3f} (max_prob < threshold → "unsure")
- **Target VCH rate:** {calibration.get('target_vch_rate', 0.01):.2%}
- **ECE (Expected Calibration Error):** {calibration.get('val_metrics', {}).get('ece', 'N/A'):.4f}

---

## Evaluation Results (Held-out Test Set)

### Overall
"""
    
    overall = eval_results.get("overall", {})
    card += f"- **Accuracy:** {percent(overall.get('accuracy'))}\n"
    vch = overall.get('vch_rate', {})
    card += f"- **VCH** {format_vch(vch)}\n"
    card += "\n### Per-Class Recall\n"
    for label in ["cobra_type", "krait_type", "russells_viper", "saw_scaled_viper", "pit_viper", "other_venomous", "not_a_snake"]:
        recall = overall.get('per_class', {}).get(label, {}).get('recall')
        card += f"- {label}: {percent(recall)}\n"
    
    card += "\n### By Resolution\n"
    for res, metrics in eval_results.get("by_resolution", {}).items():
        card += f"- **{res}** (n={metrics['count']}): acc={metrics['accuracy']:.4f}, VCH={percent(metrics['vch_rate']['rate'])}\n"
    
    card += "\n### By Hard Case\n"
    for case, metrics in eval_results.get("by_hard_case", {}).items():
        card += f"- **{case}** (n={metrics['count']}): acc={metrics['accuracy']:.4f}, VCH={percent(metrics['vch_rate']['rate'])}\n"
    
    card += f"""
---

## Limitations & Known Issues

1. **Limited training data:** Some groups have <100 images (see Data Readiness)
2. **Geographic bias:** Training data concentrated in specific regions/states
3. **Hard cases:** Further testing needed for
   - Night/low-light photos
   - Partial snake (hidden in grass, foliage)
   - Juvenile snakes (different patterning)
   - Lookalike lizards (skinks, legless lizards)
4. **Calibration:** Temperature scaling on validation only; test set calibration not verified
5. **Reject threshold:** Fixed threshold; may need per-group thresholds
6. **No uncertainty quantification:** Single temperature for all classes
7. **Class imbalance:** "other_venomous" and "not_a_snake" underrepresented
8. **No snake detection:** Assumes photo contains a snake-like object

---

## Ethical Considerations

- **Safety first:** Model never lowers urgency; emergency screen always accessible
- **No "safe" label:** Output is "not_a_snake" or "unsure" — never "harmless"
- **Clinical sign-off:** Pending
- **Data licences:** See the per-image licence records
- **Privacy:** No personal data collected; photos processed on-device only
- **Accessibility:** High contrast, large touch targets, screen reader labels

---

## Hospital Directory (App Integration)

**District:** {hospitals.get('district', 'Tirunelveli')}, {hospitals.get('state', 'Tamil Nadu')}  
**Verification status** {hospitals.get('verifiedBy', 'Pending')}
**Candidate records** {len(hospitals.get('hospitals', []))}
**Planned checks** Phone, stock, contact and date
**Last updated:** {hospitals.get('lastUpdated', '2026-12-17')}

---

## Technical Specifications

| Property | Value |
|----------|-------|
| Device latency | Pending measurement |
| Input resolution | 224×224 |
| Input format | RGB, NHWC, float32 |
| Normalization | ImageNet mean/std |
| Output | 7 logits (apply softmax) |
| Temperature | {calibration['temperature']:.4f} |
| Reject threshold | {calibration['reject_threshold']:.3f} |

---

## Development artifacts

- `model_fp32.tflite` — FP32 TensorFlow Lite model
- `model_fp16.tflite` — FP16 weights, optional export
- `reference_io.json` — reference inputs/outputs for verification
- `model_card.md` — This file
- `evaluation_results.json` — Full test set metrics
- `calibration.json` — Temperature + reject threshold
- `split_summary.json` — Train/val/test split details
- `data_licences.json` — Per-source licence information

---

## Contact & Feedback

**Issues:** GitHub repository issues  
**Clinical questions:** [Clinical reviewer contact]  
**Herpetology questions:** [Herpetology contact]  
**App feedback:** In-app feedback (planned)

---

*This model card follows the Google Model Card Toolkit framework.  
Generated automatically from evaluation pipeline — do not edit manually.*
"""
    
    output_path = Path(args.output)
    output_path.write_text(card, encoding="utf8")
    print(f"Model card written to {output_path}")

def main():
    parser = argparse.ArgumentParser(description="Generate model card")
    parser.add_argument("--eval-results", required=True, help="evaluation_results.json")
    parser.add_argument("--calibration", required=True, help="calibration.json")
    parser.add_argument("--data-readiness", required=True, help="data-readiness.json")
    parser.add_argument("--split-summary", required=True, help="split_summary.json")
    parser.add_argument("--hospitals", required=True, help="hospitals.json")
    parser.add_argument("--version", default="1.0.0", help="Model version")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--freeze-epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--output", default="model_card.md", help="Output markdown file")
    args = parser.parse_args()
    
    generate_model_card(args)

if __name__ == "__main__":
    main()
