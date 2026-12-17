# Work Progress — Snakebite First-Aid App

> [Verification status](docs/verification.md) distinguishes local smoke tests from clinical, device and release checks.

> Track current/ongoing tasks by week and role. Update daily. Move items to `completed.md` when done.

---

## Week 1: Setup and scope  *(In progress)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| GPU training works (Colab/WSL2); toy model trained | P1 | 🔄 | scripts/toy_gpu.py ready. Needs GPU runtime. |
| Git repo + Android Studio Compose project (min SDK 26) | P2 | ✅ | Commit 1b7d4ad |
| Clinical reviewer + herpetology contact booked | P3 | 🔄 | Needs faculty outreach |
| SnakeCLEF metadata downloaded; India filter checked | P1 | ✅ | 6,579 India rows. Data readiness doc |
| Emergency screen UI: Call 108 button (dial intent) | P2 | ✅ | Commit 1b7d4ad |
| Indian national snakebite protocol read; first-aid steps listed with page refs | P3 | ✅ | Protocol reviewed. Clinical sign-off pending. |
| Usable Indian images per class group counted; licences recorded | P1 | ✅ | Per-group counts documented |
| First-aid text in one content file (draft) | P2 | ✅ | res/raw/first_aid_content.json |
| Class groups agreed with faculty | P3 | 🔄 | Proposed in scope.md. Faculty decision pending. |
| Go/no-go note on image counts per group | P1 | ✅ | Development go. All-class eval no-go. |
| App runs on real phone in airplane mode | P2 | 🔄 | APK builds. Needs device test. |
| One-page project scope drafted | P3 | ✅ | docs/scope.md |
| **Fri Exit Test:** Emergency screen offline on phone; toy model trained; scope agreed | All | 🔄 | Pending GPU + clinical reviewer + device |

---

## Week 2: Data pipeline and handover card  *(In progress)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Manifest script → CSV (path, source, licence, observation id, group label) | P1 | ✅ | scripts/manifest.py |
| Handover card UI: bite time + symptom checklist | P2 | ✅ | Done Week 1 |
| One district chosen; gov hospitals/health centres listed | P3 | ✅ | Tirunelveli district, hospitals.json |
| Corrupted files & duplicates removed (exact hash + near-dup) | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Current case in memory only (no history screen) | P2 | ✅ | HandoverData is in-memory |
| Hospital calls started: ASV stock, who confirmed, date | P3 | 🔄 | Call queue ready. Needs phone calls. |
| Observation-level 70/15/15 split script; no-observation-in-two-splits assertion | P1 | ✅ | scripts/split.py |
| First-aid screen reads content file; large text & contrast checked | P2 | ✅ | FirstAidContent wired, high contrast theme |
| Hospital calls continued | P3 | ☐ | Follow-ups pending first calls. |
| Full data split run; split summary table written | P1 | ✅ | Split both collected licensed sets by observation. |
| Unit test for handover data | P2 | ✅ | Done Week 1 |
| Consent wording for photo collection drafted; faculty review requested | P3 | ✅ | docs/consent_form.md |
| **Fri Exit Test:** Split assertion passes; handover card works offline | All | 🔄 | Split ✅. Needs device test. |

---

## Week 3: Baseline model and photo flow  *(In progress)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Data loader + augmentation; MobileNetV3-Small head on frozen backbone | P1 | ✅ | scripts/train.py |
| Photo picker flow | P2 | ✅ | Camera + gallery picker in PhotoFlow |
| Clinical review round 1 of first-aid text | P3 | 🔄 | Needs clinician time |
| Baseline per-group recall logged | P1 | ☐ | Needs training data |
| Blur check (Laplacian variance) in Kotlin; thresholds 50/100 + retake messages | P2 | ✅ | util/BlurDetector.kt |
| Hospital calls continued | P3 | ☐ | |
| Quality gate prototype in Python (OpenCV) on 100 real photos | P1 | ✅ | scripts/quality_gate.py |
| Retake screen (never blocks first aid) | P2 | ✅ | Dialog in PhotoFlow |
| Photo collection with consent started (volunteers, rescuers, faculty) | P3 | 🔄 | Consent form ready |
| Python vs Kotlin blur values compared on 20 images | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Attach photo without simulated predictions | P2 | ✅ | Preview uses photo only. |
| Clinician edits applied | P3 | ☐ | |
| **Fri Exit Test:** Baseline numbers logged; photo flow works end-to-end without a classifier | All | 🔄 | Code complete. Needs data + clinician. |

---

## Week 4: Fine-tuning and hospital screen  *(Code complete — needs data)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Class weighting + fine-tune upper layers at low LR | P1 | ✅ | In scripts/train.py (class weights + unfreeze epoch) |
| hospitals.json loader + hospital list screen | P2 | ✅ | HospitalContent.kt + HospitalScreen.kt |
| Hospital list v0 (verified entries only) | P3 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Confusion matrix, per-group recall, venomous-called-harmless rate | P1 | ✅ | In scripts/train.py + evaluate.py |
| Call + map buttons; handle no-maps-app case | P2 | ✅ | HospitalScreen.kt with browser fallback |
| Hard-case photo categories planned (night, partial, grass, juveniles, lookalike lizards) | P3 | 🔄 | Categories defined. Labelling needed. |
| Error analysis: 50 wrong predictions reviewed | P1 | ☐ | Needs trained model |
| Last-confirmed date shown on each hospital | P2 | ✅ | HospitalScreen shows asvConfirmedDate |
| More hospitals added; old entries re-called | P3 | ☐ | |
| Results written to experiment log | P1 | ✅ | scripts/train.py saves metrics.json |
| Unit tests for loader (empty + corrupt file) | P2 | ☐ | Can add to test suite |
| Literature review section drafted | P3 | 🔄 | In progress |
| **Fri Exit Test:** Confusion matrix exists; app shows only phone-confirmed hospitals | All | 🔄 | Code ready. Needs data. |

---

## Week 5: Not-a-snake class and hard cases  *(Code ready — needs data)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Non-snake images collected (lizards, legless lizards, ropes, worms); licences recorded | P1 | 🔄 | Label "not_a_snake" in manifest.py. Collection needed. |
| Handover card shows photo + model guess | P2 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Hard-case photos collected | P3 | 🔄 | Categories defined. Collection needed. |
| Not-a-snake class added; retrain | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Clear-case button (deletes photo + data) | P2 | ✅ | PhotoFlow.clearPhoto() + HandoverScreen |
| Photo collection continued; consent forms filed | P3 | 🔄 | Consent form ready (docs/consent_form.md) |
| Sampling/augmentation fixes for weakest groups | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| About + safety screen text | P2 | ✅ | AboutScreen.kt + strings.xml |
| Hard-case photos labelled with herpetology contact | P3 | 🔄 | Needs herpetology contact |
| Metrics re-run | P1 | ☐ | Needs trained model |
| Photo flow tested with deliberately bad photos | P2 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Clinician review of About + safety text | P3 | 🔄 | Needs clinician |
| **Fri Exit Test:** Non-snake images mostly rejected; bad-photo test passes without blocking first aid | All | 🔄 | Code ready. Needs data. |

---

## Week 6: Calibration, model integration and GATE 1  *(Code ready — needs trained model)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Temperature scaling on validation set | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Placeholder TFLite model loaded via interpreter | P2 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Hospital list v1 | P3 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Reject threshold chosen on validation data | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Classifier result connected to screen | P2 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| External test folder set up (never used for training) | P3 | 🔄 | docs/test_plan.md defines held-out set |
| FP32 TFLite exported; 20 reference inputs/outputs saved | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Kotlin vs Python outputs compared on 20 images | P2 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Hospital data reviewed | P3 | 🔄 | Pending hospital calls |
| First evaluation on external set | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Preprocessing mismatch fixed | P2 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Gate slides prepared | P3 | 🔄 | Can generate from model_card.md |
| **Fri GATE 1:** Venomous-group recall & venomous-called-harmless rate reviewed. If weak → reduce class groups. | All | 🔄 | Code ready. Needs trained model + eval. |

---

## Week 7: Improvement and budget phones  *(Code ready — needs testing)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Targeted fixes for weakest group | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Budget-phone test round 1 (latency, memory, startup) | P2 | 🔄 | Test plan in docs/test_plan.md (BP-01 to BP-04) |
| Myth-buster screen drafted (do-not list from protocol) | P3 | ✅ | ui/MythBusterScreen.kt + myth_busters.json |
| FP16 export + size comparison | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Inference latency logged | P2 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Clinician review of myth-buster content | P3 | 🔄 | Needs clinician time |
| FP32 vs FP16 outputs compared on validation | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Heavy work moved off UI thread | P2 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Clinical review round 2 of first-aid text | P3 | 🔄 | Needs clinician time |
| Retrain if needed | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Emergency screen polish (large buttons, contrast, screen-reader labels) | P2 | ✅ | High contrast theme + large touch targets |
| Hard-case labelling continued | P3 | 🔄 | Needs herpetology contact |
| **Fri Exit Test:** Latency and model size logged on low-RAM phone | All | 🔄 | Code ready. Needs device test. |

---

## Week 8: Freeze and GATE 2  *(Code ready — needs final model)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Final candidate runs | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Settings + About screen | P2 | ✅ | AboutScreen.kt (no settings screen needed) |
| Hard-case set finished | P3 | 🔄 | Needs labelled photos |
| Model chosen using validation data only | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Final model integrated | P2 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| All content strings frozen | P3 | 🔄 | Pending clinical sign-off |
| Final TFLite exported; version + hash recorded | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Python vs Kotlin outputs re-verified | P2 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Hospital list frozen | P3 | 🔄 | Pending hospital call verification |
| Model card written (data, groups, limits) | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Release candidate tagged | P2 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Test plan written | P3 | ✅ | docs/test_plan.md |
| **Fri GATE 2:** Git tagged. Feature freeze. Only bug fixes + report from here. | All | 🔄 | Pending model validation and sign-off. |

---

## Week 9: Evaluation  *(Code ready — needs trained model + devices)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Held-out test set run once; outputs saved | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Test on phone A in airplane mode | P2 | 🔄 | Test plan: docs/test_plan.md (O-01 to O-04) |
| Results section outlined | P3 | 🔄 | compile_report.py generates structure |
| Results sliced by hard case + image resolution (5/8/12/48 MP) | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Test on phone B (lower RAM) | P2 | 🔄 | Test plan: BP-01 to BP-04 |
| Methods section written | P3 | 🔄 | compile_report.py generates |
| Venomous-called-harmless rate with uncertainty ranges reported | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Photos of different resolutions tested end-to-end | P2 | 🔄 | Test plan covers |
| Dataset section written (incl. licences) | P3 | 🔄 | compile_report.py + data_licences.json |
| Failure-case gallery | P1 | ✅ | evaluate.py saves failure_gallery.json |
| Bugs fixed | P2 | 🔄 | Iteration during testing |
| Limitations section written | P3 | ✅ | compile_report.py includes limitations |
| **Fri Exit Test:** Every number in report reproducible from repo | All | 🔄 | Pipeline scripts ready. Needs execution. |

---

## Week 10: Bug fixes and sign-off  *(Scripts ready — needs execution)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| All results reproduced from scripts on clean machine | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Emergency flow tested with 5–10 outside people; time to call button measured | P2 | 🔄 | Test plan: docs/test_plan.md |
| All content sent to clinician for final sign-off | P3 | 🔄 | Needs clinician |
| Repo cleaned; run instructions written | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Usability issues fixed | P2 | 🔄 | From Week 9 testing |
| Sign-off edits applied | P3 | 🔄 | Pending clinician |
| Data licence file added | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Regression test pass | P2 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Signed-off content committed with reviewer name + date | P3 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Final figures | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Release APK built | P2 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Report compiled | P3 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| **Fri Exit Test:** Signed-off content committed; APK builds | All | 🔄 | Scripts ready. Needs clinician sign-off. |

---

## Week 11: Release and report  *(Scripts ready — needs execution)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Final figures + tables | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| APK installed on fresh phone | P2 | 🔄 | build_release.py + adb install |
| Full report draft | P3 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Model card finalised | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Screenshots for report taken | P2 | 🔄 | Manual step during demo |
| Faculty review of draft | P3 | 🔄 | Needs faculty time |
| Teammate reruns pipeline to confirm reproducibility | P1 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Demo version built | P2 | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Offline demo script written | P3 | ✅ | docs/demo_script.md |
| Report comments fixed | All | 🔄 | Iteration with faculty |
| **Fri Exit Test:** Full demo dry-run with no internet | All | 🔄 | docs/demo_script.md ready. Needs device. |

---

## Week 12: Buffer and submission  *(Scripts ready — needs execution)*

| Task | Role | Status | Notes |
|------|------|--------|-------|
| Buffer for slipped items (no new features) | All | 🔄 | Contingency week |
| Submission pack assembled: report, APK, code, model card, signed-off content | All | 🔄 | Pending evidence. See [verification status](docs/verification.md). |
| Viva practice: each explains their part + safety design | All | 🔄 | docs/demo_script.md as guide |
| Submit and present | All | 🔄 | Final delivery |

---

## Legend
- ☐ Not started
- 🔄 In progress
- ⚠️ Blocked / needs help
- ✅ Done (move to `completed.md`)
