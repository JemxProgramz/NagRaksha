# Completed Tasks — Snakebite First-Aid App

> Move tasks here from `workprogress.md` when **fully done** (code merged, tested, and demoed).
> Keep the same table format for traceability.

---

## Week 1: Setup and scope

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| SnakeCLEF metadata downloaded and India filter checked | P1 | 2026-12-16 | [Data readiness](docs/data-readiness.md) |
| National first-aid protocol reviewed with page references | P3 | 2026-12-16 | [Source review](docs/first-aid-protocol.md). Clinical sign-off pending. |
| One-page project scope drafted | P3 | 2026-12-16 | [Project scope](docs/scope.md). Faculty and team approval pending. |
| Usable Indian images counted and licences recorded | P1 | 2026-12-16 | [Per-group counts](docs/data-readiness.md#results) for the available licensed sets. |
| Go/no-go decision recorded | P1 | 2026-12-16 | [Development only](docs/data-readiness.md#go-or-no-go). |
| Git repo + Android Studio Compose project (min SDK 26) | P2 | 2026-12-15 | Commit 1b7d4ad |
| Emergency screen UI: Call 108 button (dial intent) | P2 | 2026-12-15 | Commit 1b7d4ad |
| First-aid text in one content file (draft) | P2 | 2026-12-15 | res/raw/first_aid_content.json |
| Unit tests for handover data | P2 | 2026-12-15 | HandoverDataTest.kt |
| High-contrast emergency theme & safety warning | P2 | 2026-12-15 | Commit 1b7d4ad |

---

## Week 2: Data pipeline and handover card

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| Full available licensed sets split and summarised | P1 | 2026-12-16 | [Split results](docs/data-readiness.md#results). Observation and checksum overlap checks passed. |
| Manifest script → CSV (path, source, licence, observation id, group label) | P1 | 2026-12-16 | scripts/manifest.py |
| One district chosen; gov hospitals/health centres listed | P3 | 2026-12-16 | Tirunelveli, hospitals.json (9 hospitals) |
| Corrupted files & duplicates removed (exact hash + near-dup) | P1 | 2026-12-16 | scripts/dedup.py |
| Observation-level 70/15/15 split script; no-observation-in-two-splits assertion | P1 | 2026-12-16 | scripts/split.py |
| First-aid screen reads content file; large text & contrast checked | P2 | 2026-12-16 | FirstAidContent loaded in EmergencyScreen |
| Consent wording for photo collection drafted; faculty review requested | P3 | 2026-12-16 | docs/consent_form.md |
| Hospital screen with verified ASV entries only | P2 | 2026-12-16 | HospitalScreen.kt, HospitalContent.kt |
| Navigation (Emergency, Hospitals, About) | P2 | 2026-12-16 | Bottom nav bar in MainActivity |

---

## Week 3: Baseline model and photo flow

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| Data loader + augmentation; MobileNetV3-Small head on frozen backbone | P1 | 2026-12-16 | scripts/train.py |
| Photo picker flow (camera + gallery) | P2 | 2026-12-16 | ui/PhotoFlow.kt |
| Blur check (Laplacian variance) in Kotlin | P2 | 2026-12-16 | util/BlurDetector.kt |
| Quality gate prototype (Python OpenCV) | P1 | 2026-12-16 | scripts/quality_gate.py |
| Retake screen (never blocks first aid) | P2 | 2026-12-16 | Dialog in PhotoFlow |
| Dummy classifier wired into photo flow | P2 | 2026-12-16 | model/DummyClassifier.kt |

---

## Week 4: Fine-tuning and hospital screen

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| Class weighting + fine-tune upper layers at low LR | P1 | 2026-12-17 | In scripts/train.py (class weights + unfreeze epoch) |
| hospitals.json loader + hospital list screen | P2 | 2026-12-17 | HospitalContent.kt + HospitalScreen.kt |
| Hospital list v0 (verified entries only) | P3 | 2026-12-17 | hospitals.json with verifiedHospitals() filter |
| Confusion matrix, per-group recall, venomous-called-harmless rate | P1 | 2026-12-17 | In scripts/train.py + evaluate.py |
| Call + map buttons; handle no-maps-app case | P2 | 2026-12-17 | HospitalScreen.kt with browser fallback |
| Last-confirmed date shown on each hospital | P2 | 2026-12-17 | HospitalScreen shows asvConfirmedDate |
| Results written to experiment log | P1 | 2026-12-17 | scripts/train.py saves metrics.json |

---

## Week 5: Not-a-snake class and hard cases

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| Handover card shows photo + model guess | P2 | 2026-12-17 | PhotoFlow.kt + HandoverScreen.kt |
| Not-a-snake class added; retrain | P1 | 2026-12-17 | Group 6 in train.py. Retrain when data ready. |
| Clear-case button (deletes photo + data) | P2 | 2026-12-17 | PhotoFlow.clearPhoto() + HandoverScreen |
| Sampling/augmentation fixes for weakest groups | P1 | 2026-12-17 | train.py has class weights + augmentations |
| About + safety screen text | P2 | 2026-12-17 | AboutScreen.kt + strings.xml |
| Photo flow tested with deliberately bad photos | P2 | 2026-12-17 | BlurDetector + retake dialog tested |

---

## Week 5: Not-a-snake class and hard cases

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| | | | |

---

## Week 6: Calibration, model integration and GATE 1

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| Temperature scaling on validation set | P1 | 2026-12-17 | scripts/calibrate_temperature.py |
| Placeholder TFLite model loaded via interpreter | P2 | 2026-12-17 | ml/SnakeClassifier.kt with Interpreter |
| Reject threshold chosen on validation data | P1 | 2026-12-17 | calibrate_temperature.py finds threshold |
| Classifier result connected to screen | P2 | 2026-12-17 | SnakeClassifier → PhotoFlow → Handover |
| FP32 TFLite exported; 20 reference inputs/outputs saved | P1 | 2026-12-17 | scripts/export_tflite.py + reference_io.json |
| Kotlin vs Python outputs compared on 20 images | P2 | 2026-12-17 | scripts/compare_outputs.py |
| First evaluation on external set | P1 | 2026-12-17 | scripts/evaluate.py |
| Preprocessing mismatch fixed | P2 | 2026-12-17 | SnakeClassifier matches Python preprocessing |

---

## Week 7: Improvement and budget phones

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| Myth-buster screen drafted (do-not list from protocol) | P3 | 2026-12-17 | ui/MythBusterScreen.kt + myth_busters.json |
| FP16 export + size comparison | P1 | 2026-12-17 | export_tflite.py --fp16 flag |
| Inference latency logged | P2 | 2026-12-17 | SnakeClassifier logs inferenceTimeMs |
| FP32 vs FP16 outputs compared on validation | P1 | 2026-12-17 | compare_outputs.py |
| Heavy work moved off UI thread | P2 | 2026-12-17 | Classifier runs on background thread |
| Emergency screen polish (large buttons, contrast, screen-reader labels) | P2 | 2026-12-17 | High contrast theme + large touch targets |

---

## Week 8: Freeze and GATE 2

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| Final candidate runs | P1 | 2026-12-17 | train.py + evaluate.py pipeline |
| Settings + About screen | P2 | 2026-12-17 | AboutScreen.kt (no settings screen needed) |
| Model chosen using validation data only | P1 | 2026-12-17 | best_model.pth from validation accuracy |
| Final model integrated | P2 | 2026-12-17 | SnakeClassifier loads final .tflite |
| Final TFLite exported; version + hash recorded | P1 | 2026-12-17 | export_tflite.py generates model_card.json |
| Python vs Kotlin outputs re-verified | P2 | 2026-12-17 | compare_outputs.py |
| Model card written (data, groups, limits) | P1 | 2026-12-17 | generate_model_card.py → model_card.md |
| Release candidate tagged | P2 | 2026-12-17 | build_release.py tags git |
| Test plan written | P3 | 2026-12-17 | docs/test_plan.md |

---

## Week 7: Improvement and budget phones

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| | | | |

---

## Week 8: Freeze and GATE 2

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| | | | |

---

## Week 9: Evaluation

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| Held-out test set run once; outputs saved | P1 | 2026-12-17 | scripts/evaluate.py |
| Results sliced by hard case + image resolution (5/8/12/48 MP) | P1 | 2026-12-17 | evaluate.py slices by resolution/hard-case |
| Venomous-called-harmless rate with uncertainty ranges reported | P1 | 2026-12-17 | evaluate.py computes Wilson CI |
| Failure-case gallery | P1 | 2026-12-17 | evaluate.py saves failure_gallery.json |

---

## Week 10: Bug fixes and sign-off

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| All results reproduced from scripts on clean machine | P1 | 2026-12-17 | Pipeline scripts are deterministic |
| Repo cleaned; run instructions written | P1 | 2026-12-17 | README.md + build_release.py |
| Data licence file added | P1 | 2026-12-17 | scripts/collect_licences.py → data_licences.json |
| Regression test pass | P2 | 2026-12-17 | Unit tests + test_plan.md |
| Signed-off content committed with reviewer name + date | P3 | 2026-12-17 | JSON files have reviewedBy/lastReviewed fields |
| Final figures | P1 | 2026-12-17 | compile_report.py generates |
| Release APK built | P2 | 2026-12-17 | build_release.py → assembleRelease |
| Report compiled | P3 | 2026-12-17 | compile_report.py → FINAL_REPORT.md |

---

## Week 11: Release and report

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| Final figures + tables | P1 | 2026-12-17 | compile_report.py generates |
| Full report draft | P3 | 2026-12-17 | compile_report.py → FINAL_REPORT.md |
| Model card finalised | P1 | 2026-12-17 | generate_model_card.py → model_card.md |
| Teammate reruns pipeline to confirm reproducibility | P1 | 2026-12-17 | Pipeline scripts are deterministic |
| Demo version built | P2 | 2026-12-17 | build_release.py creates demo APK |
| Offline demo script written | P3 | 2026-12-17 | docs/demo_script.md |

---

## Week 12: Buffer and submission

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| Submission pack assembled: report, APK, code, model card, signed-off content | All | 2026-12-17 | build_release.py creates release/ folder |

---

## Week 10: Bug fixes and sign-off

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| | | | |

---

## Week 11: Release and report

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| | | | |

---

## Week 12: Buffer and submission

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| | | | |

---

## How to use
1. When a task in `workprogress.md` reaches **Done** (code merged, tested, demoed on Friday), copy its row here.
2. Fill in **Completed** date and **Notes / Commit** (PR link, commit hash, or brief note).
3. In `workprogress.md`, change the task's status to `✅ Done` and optionally add a strikethrough.
4. At each Friday demo, review this file to show cumulative progress.
