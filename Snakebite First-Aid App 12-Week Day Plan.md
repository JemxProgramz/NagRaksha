# Snakebite First-Aid App: 12-Week Day Plan

Team of 3, 12 weeks, Monday to Friday. Durations are estimates, so shift days freely, but never skip the Friday exit test or the two gates (end of week 6 and end of week 8).

**Roles:** P1 = ML (data, model, evaluation). P2 = Android (app, integration, phone testing). P3 = Content, data and report (clinical reviewer, first aid text, hospital calls, photo set, report).

**Rules for the whole project**

- `main` must always build and run. Every Friday ends with a 30-minute team demo.
- The emergency screen (Call 108 plus first aid) works offline and is never blocked by a photo or a model result.
- The app never says safe, harmless or non-venomous. The model can only add information, never lower urgency.
- Every first-aid sentence is signed off by a clinician before release.
- If you fall behind, cut in this order: myth-buster screen, hospital map, extra model groups. Never cut the emergency screen, the handover card or the evaluation.

## Week 1: Setup and scope

- **Mon.** P1: confirm GPU training works (Colab or WSL2) and train a toy model on any small image set. P2: create the Git repo and an Android Studio Compose project, min SDK 26. P3: book a clinical reviewer (faculty, doctor, hospital contact) and a herpetology contact.
- **Tue.** P1: download SnakeCLEF metadata and check whether a country field lets you filter to India. P2: emergency screen UI with a Call 108 button using the dial intent (no permission needed). P3: read the Indian national snakebite protocol and list the first-aid steps with page references.
- **Wed.** P1: count usable Indian images per class group and record the licence of each image source. P2: put the first-aid text into one content file (draft). P3: agree class groups with faculty, for example cobra-type, krait-type, Russell's viper, saw-scaled viper, pit viper, other, not a snake.
- **Thu.** P1: write a go/no-go note on image counts per group. P2: run on a real phone and test in airplane mode. P3: draft the one-page project scope (objectives, out of scope, safety rules).
- **Fri. Exit test:** emergency screen runs on a real phone offline; toy model trained; scope page agreed.

## Week 2: Data pipeline and handover card

- **Mon.** P1: manifest script producing a CSV (path, source, licence, observation id, group label). P2: handover card UI with bite time and a symptom checklist (drooping eyelids, bleeding, trouble breathing, spreading swelling). P3: choose the one district and list its government hospitals and health centres.
- **Tue.** P1: remove corrupted files and duplicates (exact hash plus near-duplicate check). P2: keep the current case in memory only (no history screen). P3: start phone calls: do you stock anti-snake venom, who confirmed it, on what date. Record every answer.
- **Wed.** P1: observation-level 70/15/15 split script with an assertion that no observation appears in two splits. P2: first-aid screen reads from the content file; check large text and contrast. P3: continue calls.
- **Thu.** P1: run on the full data and write the split summary table. P2: unit test for the handover data. P3: write the consent wording for collecting photos and ask faculty to review it.
- **Fri. Exit test:** the split assertion passes; handover card works offline.

## Week 3: Baseline model and photo flow

- **Mon.** P1: data loader with augmentation; train a MobileNetV3-Small head on a frozen backbone. P2: photo picker flow. P3: clinical review round 1 of the first-aid text.
- **Tue.** P1: log baseline per-group recall. P2: blur check (Laplacian variance) in Kotlin with provisional thresholds 50 and 100, plus retake messages. P3: continue hospital calls.
- **Wed.** P1: prototype the quality gate in Python with OpenCV on 100 real photos to calibrate thresholds. P2: retake screen that never blocks access to first aid. P3: start collecting photos with consent (volunteers, rescuers, faculty).
- **Thu.** P1: compare Python and Kotlin blur values on the same 20 images. P2: wire a dummy classifier into the photo flow. P3: apply clinician edits.
- **Fri. Exit test:** baseline numbers logged; photo flow works end to end with a dummy classifier.

## Week 4: Fine-tuning and hospital screen

- **Mon.** P1: class weighting and fine-tune the upper layers at a low learning rate. P2: hospitals.json loader and hospital list screen. P3: hospital list v0 with verified entries only.
- **Tue.** P1: confusion matrix, per-group recall, and the rate of venomous snakes called harmless. P2: call and map buttons; handle a phone with no maps app. P3: plan the hard-case photo categories (night, partial snake, grass, juveniles, lookalike lizards).
- **Wed.** P1: error analysis, look at 50 wrong predictions. P2: show the last-confirmed date on each hospital. P3: add more hospitals; re-call any entry older than the plan allows.
- **Thu.** P1: write results to the experiment log. P2: unit tests for the loader (empty and corrupt file). P3: draft the literature review section.
- **Fri. Exit test:** confusion matrix exists; the app shows only phone-confirmed hospitals.

## Week 5: Not-a-snake class and hard cases

- **Mon.** P1: collect non-snake images (lizards, legless lizards, ropes, worms) and record their licences. P2: handover card shows the photo and the model guess. P3: collect hard-case photos.
- **Tue.** P1: add the not-a-snake class and retrain. P2: a clear-case button that deletes the photo and data. P3: keep collecting; file the signed consent forms.
- **Wed.** P1: sampling and augmentation fixes for the weakest groups. P2: About and safety screen text. P3: label the hard-case photos with help from a herpetology contact.
- **Thu.** P1: re-run metrics. P2: test the photo flow with deliberately bad photos. P3: clinician review of the About and safety text.
- **Fri. Exit test:** non-snake images are mostly rejected; the bad-photo test passes without blocking first aid.

## Week 6: Calibration, model integration and GATE 1

- **Mon.** P1: temperature scaling on the validation set. P2: load a placeholder TFLite model through the interpreter. P3: hospital list v1.
- **Tue.** P1: choose the reject threshold on validation data. P2: connect the classifier result to the screen. P3: set up the external test folder; it is never used for training.
- **Wed.** P1: export FP32 TFLite and save 20 reference inputs and outputs. P2: compare Kotlin outputs with Python on those 20 images. P3: review hospital data.
- **Thu.** P1: first evaluation on the external set. P2: fix any preprocessing mismatch. P3: prepare gate slides.
- **Fri. GATE 1:** review venomous-group recall and the venomous-called-harmless rate. If weak, reduce class groups (for example cobra or krait type, viper type, other or unsure) instead of pushing on.

## Week 7: Improvement and budget phones

- **Mon.** P1: targeted fixes for the weakest group. P2: budget-phone test round 1 (latency, memory, startup). P3: draft the myth-buster screen (do-not list from the protocol).
- **Tue.** P1: FP16 export and size comparison. P2: log inference latency. P3: clinician review of the myth-buster content.
- **Wed.** P1: compare FP32 and FP16 outputs on validation. P2: move any heavy work off the UI thread. P3: clinical review round 2 of the first-aid text.
- **Thu.** P1: retrain if needed. P2: emergency screen polish (large buttons, contrast, screen-reader labels). P3: keep labelling hard cases.
- **Fri. Exit test:** latency and model size logged on a low-RAM phone.

## Week 8: Freeze and GATE 2

- **Mon.** P1: final candidate runs. P2: settings and About screen. P3: finish the hard-case set.
- **Tue.** P1: choose the model using validation data only. P2: integrate the final model. P3: freeze all content strings.
- **Wed.** P1: export the final TFLite and record its version and hash. P2: re-verify Python and Kotlin outputs match. P3: freeze the hospital list.
- **Thu.** P1: write the model card (data, groups, limits). P2: tag a release candidate. P3: write the test plan.
- **Fri. GATE 2, feature freeze:** Git tag. From here only bug fixes and the report.

## Week 9: Evaluation

- **Mon.** P1: run the held-out test set once and save the outputs. P2: test on phone A in airplane mode. P3: outline the results section.
- **Tue.** P1: slice results by hard case and by image resolution (5, 8, 12, 48 MP where you have them). P2: test on phone B (lower RAM). P3: write the methods section.
- **Wed.** P1: report the venomous-called-harmless rate with uncertainty ranges. P2: test photos of different resolutions end to end. P3: write the dataset section including licences.
- **Thu.** P1: failure-case gallery. P2: fix bugs found. P3: write the limitations section.
- **Fri. Exit test:** every number in the report can be reproduced from the repo.

## Week 10: Bug fixes and sign-off

- **Mon.** P1: reproduce all results from scripts on a clean machine. P2: test the emergency flow with 5 to 10 outside people and time how long it takes to reach the call button. P3: send all content to the clinician for final sign-off.
- **Tue.** P1: clean the repo and write run instructions. P2: fix usability issues. P3: apply sign-off edits.
- **Wed.** P1: add a data licence file. P2: regression test pass. P3: commit the signed-off content with the reviewer name and date.
- **Thu.** P1: final figures. P2: build the release APK. P3: compile the report.
- **Fri. Exit test:** signed-off content committed; APK builds.

## Week 11: Release and report

- **Mon.** P1: final figures and tables. P2: install the APK on a fresh phone. P3: full report draft.
- **Tue.** P1: finalise the model card. P2: take screenshots for the report. P3: faculty review of the draft.
- **Wed.** P1: a teammate reruns the pipeline to confirm reproducibility. P2: build the demo version. P3: write an offline demo script.
- **Thu.** All: fix report comments.
- **Fri. Exit test:** full demo dry-run with no internet.

## Week 12: Buffer and submission

- **Mon and Tue.** Buffer for anything that slipped; do not start new features.
- **Wed.** Assemble the submission pack: report, APK, code, model card, signed-off content.
- **Thu.** Viva practice: each person explains their part and the safety design.
- **Fri.** Submit and present.

## Not verified

- Library versions and your hardware setup are unchecked, so confirm them in week 1.
- Indian image counts per group are unknown until week 1; the class groups may change.
- Clinician sign-off timing depends on the reviewer, so book them now.
