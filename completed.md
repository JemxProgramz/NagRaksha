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
| | | | |

---

## Week 5: Not-a-snake class and hard cases

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| | | | |

---

## Week 6: Calibration, model integration and GATE 1

| Task | Role | Completed | Notes / Commit |
|------|------|-----------|----------------|
| | | | |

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
| | | | |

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
