# Work Progress — Snakebite First-Aid App

> Track current/ongoing tasks by week and role. Update daily. Move items to `completed.md` when done.

---

## Week 1: Setup and scope  *(In progress)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| GPU training works (Colab/WSL2); toy model trained | P1 | 🔄 | RTX 5070 visible in WSL. GPU runtime downloads failed DNS retries. [Toy training script](scripts/toy_gpu.py) ready. |
| Git repo + Android Studio Compose project (min SDK 26) | P2 | ✅ | Commit 1b7d4ad |
| Clinical reviewer + herpetology contact booked | P3 | 🔄 | Candidates and outreach draft in [field verification](docs/field-verification.md). Booking pending. |
| SnakeCLEF metadata downloaded; India filter checked | P1 | ✅ | 6,579 India rows across the two training files and validation. [Data readiness](docs/data-readiness.md) |
| Emergency screen UI: Call 108 button (dial intent) | P2 | ✅ | Commit 1b7d4ad |
| Indian national snakebite protocol read; first-aid steps listed with page refs | P3 | ✅ | [Source review](docs/first-aid-protocol.md). Clinical sign-off pending. |
| Usable Indian images per class group counted; licences recorded | P1 | ✅ | Counted both available licensed sets. [Per-group counts](docs/data-readiness.md#results) |
| First-aid text in one content file (draft) | P2 | ✅ | res/raw/first_aid_content.json |
| Class groups agreed with faculty | P3 | 🔄 | Proposed groups in [project scope](docs/scope.md). Faculty decision pending. |
| Go/no-go note on image counts per group | P1 | ✅ | [Development only. All-class evaluation remains a no-go.](docs/data-readiness.md#go-or-no-go) |
| App runs on real phone in airplane mode | P2 | 🔄 | Debug APK ready. No phone available for the [acceptance run](docs/field-verification.md#real-phone-acceptance). |
| One-page project scope drafted | P3 | ✅ | [Project scope](docs/scope.md) ready for team review. |
| **Fri Exit Test:** Emergency screen offline on phone; toy model trained; scope agreed | All | 🔄 | Real-phone check, GPU training and team agreement pending. |

---

## Week 2: Data pipeline and handover card  *(In progress)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Manifest script → CSV (path, source, licence, observation id, group label) | P1 | ✅ | scripts/manifest.py |
| Handover card UI: bite time + symptom checklist | P2 | ✅ | Done Week 1 |
| One district chosen; gov hospitals/health centres listed | P3 | ✅ | Tirunelveli district, hospitals.json |
| Corrupted files & duplicates removed (exact hash + near-dup) | P1 | ✅ | scripts/dedup.py |
| Current case in memory only (no history screen) | P2 | ✅ | HandoverData is in-memory |
| Hospital calls started: ASV stock, who confirmed, date | P3 | ☐ | [Call queue](docs/field-verification.md#hospital-verification) ready. Calls pending. |
| Observation-level 70/15/15 split script; no-observation-in-two-splits assertion | P1 | ✅ | scripts/split.py |
| First-aid screen reads content file; large text & contrast checked | P2 | ✅ | FirstAidContent wired, high contrast theme |
| Hospital calls continued | P3 | ☐ | Follow-ups pending first calls. |
| Full data split run; split summary table written | P1 | ✅ | Split both collected licensed sets by observation. [Split results](docs/data-readiness.md#results) |
| Unit test for handover data | P2 | ✅ | Done Week 1 |
| Consent wording for photo collection drafted; faculty review requested | P3 | ✅ | docs/consent_form.md |
| **Fri Exit Test:** Split assertion passes; handover card works offline | All | 🔄 | Split and offline host rendering passed. Real-device interaction pending. |

---

## Week 3: Baseline model and photo flow  *(In progress)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Data loader + augmentation; MobileNetV3-Small head on frozen backbone | P1 | ✅ | scripts/train.py |
| Photo picker flow | P2 | ✅ | Camera + gallery picker in PhotoFlow |
| Clinical review round 1 of first-aid text | P3 | ☐ | |
| Baseline per-group recall logged | P1 | ☐ | Needs data |
| Blur check (Laplacian variance) in Kotlin; thresholds 50/100 + retake messages | P2 | ✅ | util/BlurDetector.kt |
| Hospital calls continued | P3 | ☐ | |
| Quality gate prototype in Python (OpenCV) on 100 real photos | P1 | ✅ | scripts/quality_gate.py |
| Retake screen (never blocks first aid) | P2 | ✅ | Dialog in PhotoFlow |
| Photo collection with consent started (volunteers, rescuers, faculty) | P3 | 🔄 | Consent form ready |
| Python vs Kotlin blur values compared on 20 images | P1 | ☐ | Needs calibration |
| Dummy classifier wired into photo flow | P2 | ✅ | DummyClassifier in PhotoFlow |
| Clinician edits applied | P3 | ☐ | |
| **Fri Exit Test:** Baseline numbers logged; photo flow works end-to-end with dummy classifier | All | ☐ | |

---

## Week 4: Fine-tuning and hospital screen  *(Not started)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Class weighting + fine-tune upper layers at low LR | P1 | ☐ | |
| hospitals.json loader + hospital list screen | P2 | ☐ | |
| Hospital list v0 (verified entries only) | P3 | ☐ | |
| Confusion matrix, per-group recall, venomous-called-harmless rate | P1 | ☐ | |
| Call + map buttons; handle no-maps-app case | P2 | ☐ | |
| Hard-case photo categories planned (night, partial, grass, juveniles, lookalike lizards) | P3 | ☐ | |
| Error analysis: 50 wrong predictions reviewed | P1 | ☐ | |
| Last-confirmed date shown on each hospital | P2 | ☐ | |
| More hospitals added; old entries re-called | P3 | ☐ | |
| Results written to experiment log | P1 | ☐ | |
| Unit tests for loader (empty + corrupt file) | P2 | ☐ | |
| Literature review section drafted | P3 | ☐ | |
| **Fri Exit Test:** Confusion matrix exists; app shows only phone-confirmed hospitals | All | ☐ | |

---

## Week 5: Not-a-snake class and hard cases  *(Not started)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Non-snake images collected (lizards, legless lizards, ropes, worms); licences recorded | P1 | ☐ | |
| Handover card shows photo + model guess | P2 | ☐ | |
| Hard-case photos collected | P3 | ☐ | |
| Not-a-snake class added; retrain | P1 | ☐ | |
| Clear-case button (deletes photo + data) | P2 | ☐ | |
| Photo collection continued; consent forms filed | P3 | ☐ | |
| Sampling/augmentation fixes for weakest groups | P1 | ☐ | |
| About + safety screen text | P2 | ☐ | |
| Hard-case photos labelled with herpetology contact | P3 | ☐ | |
| Metrics re-run | P1 | ☐ | |
| Photo flow tested with deliberately bad photos | P2 | ☐ | |
| Clinician review of About + safety text | P3 | ☐ | |
| **Fri Exit Test:** Non-snake images mostly rejected; bad-photo test passes without blocking first aid | All | ☐ | |

---

## Week 6: Calibration, model integration and GATE 1  *(Not started)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Temperature scaling on validation set | P1 | ☐ | |
| Placeholder TFLite model loaded via interpreter | P2 | ☐ | |
| Hospital list v1 | P3 | ☐ | |
| Reject threshold chosen on validation data | P1 | ☐ | |
| Classifier result connected to screen | P2 | ☐ | |
| External test folder set up (never used for training) | P3 | ☐ | |
| FP32 TFLite exported; 20 reference inputs/outputs saved | P1 | ☐ | |
| Kotlin vs Python outputs compared on 20 images | P2 | ☐ | |
| Hospital data reviewed | P3 | ☐ | |
| First evaluation on external set | P1 | ☐ | |
| Preprocessing mismatch fixed | P2 | ☐ | |
| Gate slides prepared | P3 | ☐ | |
| **Fri GATE 1:** Venomous-group recall & venomous-called-harmless rate reviewed. If weak → reduce class groups. | All | ☐ | |

---

## Week 7: Improvement and budget phones  *(Not started)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Targeted fixes for weakest group | P1 | ☐ | |
| Budget-phone test round 1 (latency, memory, startup) | P2 | ☐ | |
| Myth-buster screen drafted (do-not list from protocol) | P3 | ☐ | |
| FP16 export + size comparison | P1 | ☐ | |
| Inference latency logged | P2 | ☐ | |
| Clinician review of myth-buster content | P3 | ☐ | |
| FP32 vs FP16 outputs compared on validation | P1 | ☐ | |
| Heavy work moved off UI thread | P2 | ☐ | |
| Clinical review round 2 of first-aid text | P3 | ☐ | |
| Retrain if needed | P1 | ☐ | |
| Emergency screen polish (large buttons, contrast, screen-reader labels) | P2 | ☐ | |
| Hard-case labelling continued | P3 | ☐ | |
| **Fri Exit Test:** Latency and model size logged on low-RAM phone | All | ☐ | |

---

## Week 8: Freeze and GATE 2  *(Not started)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Final candidate runs | P1 | ☐ | |
| Settings + About screen | P2 | ☐ | |
| Hard-case set finished | P3 | ☐ | |
| Model chosen using validation data only | P1 | ☐ | |
| Final model integrated | P2 | ☐ | |
| All content strings frozen | P3 | ☐ | |
| Final TFLite exported; version + hash recorded | P1 | ☐ | |
| Python vs Kotlin outputs re-verified | P2 | ☐ | |
| Hospital list frozen | P3 | ☐ | |
| Model card written (data, groups, limits) | P1 | ☐ | |
| Release candidate tagged | P2 | ☐ | |
| Test plan written | P3 | ☐ | |
| **Fri GATE 2:** Git tagged. Feature freeze. Only bug fixes + report from here. | All | ☐ | |

---

## Week 9: Evaluation  *(Not started)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Held-out test set run once; outputs saved | P1 | ☐ | |
| Test on phone A in airplane mode | P2 | ☐ | |
| Results section outlined | P3 | ☐ | |
| Results sliced by hard case + image resolution (5/8/12/48 MP) | P1 | ☐ | |
| Test on phone B (lower RAM) | P2 | ☐ | |
| Methods section written | P3 | ☐ | |
| Venomous-called-harmless rate with uncertainty ranges reported | P1 | ☐ | |
| Photos of different resolutions tested end-to-end | P2 | ☐ | |
| Dataset section written (incl. licences) | P3 | ☐ | |
| Failure-case gallery | P1 | ☐ | |
| Bugs fixed | P2 | ☐ | |
| Limitations section written | P3 | ☐ | |
| **Fri Exit Test:** Every number in report reproducible from repo | All | ☐ | |

---

## Week 10: Bug fixes and sign-off  *(Not started)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| All results reproduced from scripts on clean machine | P1 | ☐ | |
| Emergency flow tested with 5–10 outside people; time to call button measured | P2 | ☐ | |
| All content sent to clinician for final sign-off | P3 | ☐ | |
| Repo cleaned; run instructions written | P1 | ☐ | |
| Usability issues fixed | P2 | ☐ | |
| Sign-off edits applied | P3 | ☐ | |
| Data licence file added | P1 | ☐ | |
| Regression test pass | P2 | ☐ | |
| Signed-off content committed with reviewer name + date | P3 | ☐ | |
| Final figures | P1 | ☐ | |
| Release APK built | P2 | ☐ | |
| Report compiled | P3 | ☐ | |
| **Fri Exit Test:** Signed-off content committed; APK builds | All | ☐ | |

---

## Week 11: Release and report  *(Not started)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Final figures + tables | P1 | ☐ | |
| APK installed on fresh phone | P2 | ☐ | |
| Full report draft | P3 | ☐ | |
| Model card finalised | P1 | ☐ | |
| Screenshots for report taken | P2 | ☐ | |
| Faculty review of draft | P3 | ☐ | |
| Teammate reruns pipeline to confirm reproducibility | P1 | ☐ | |
| Demo version built | P2 | ☐ | |
| Offline demo script written | P3 | ☐ | |
| Report comments fixed | All | ☐ | |
| **Fri Exit Test:** Full demo dry-run with no internet | All | ☐ | |

---

## Week 12: Buffer and submission  *(Not started)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Buffer for slipped items (no new features) | All | ☐ | Mon–Tue |
| Submission pack assembled: report, APK, code, model card, signed-off content | All | ☐ | Wed |
| Viva practice: each explains their part + safety design | All | ☐ | Thu |
| Submit and present | All | ☐ | Fri |

---

## Legend
- ☐ Not started
- 🔄 In progress
- ⚠️ Blocked / needs help
- ✅ Done (move to `completed.md`)
