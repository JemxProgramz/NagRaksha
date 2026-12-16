**What this repo does**

NagRaksha displays offline first-aid text, one case at a time and a district hospital directory. Three Python scripts prepare image data. This review covers commit `049b30e`, assuming one Android user and one Windows batch job handling thousands of images.

**After the redesign** The Android changes address findings 1, 3–7 and 15. Finding 13 has new model tests. Tab switching and cancelled deletion still need interaction tests. Findings 2, 8–12 and 14 remain open in the Python scripts.

The release build passed all 14 unit tests. Android lint reported six dependency updates and two portrait orientation warnings. The four [screen captures](screenshots/) use Android layout rendering. The handover example uses a sample selection.

## Must fix

1. **The Week 2 app fails to compile** (`MainActivity.kt:81`, `HospitalScreen.kt:173`, `HospitalContent.kt:13`).
   - **What happens** The release compiler stops before packaging.
   - **Problem** The app mixes two generations of Material APIs, references missing icons and context, and reads a stream as text incorrectly.
   - **Fix** Use Material 3, available icons, a local context and a scoped reader.
   - **Impact** Users cannot install this revision.

2. **One photo can be its own duplicate** (`scripts/dedup.py:117`).
   - **What happens** The script searches for each extension in upper and lower case.
   - **Problem** A Windows dry run counted one temporary JPG twice. Applying that list would remove the only copy.
   - **Fix** Walk once, normalize the suffix, keep unique paths and test with a single mixed-case file.
   - **Impact** Running `--apply` can erase original data. Use dry runs until fixed.

3. **Pending hospital records appear confirmed** (`model/Hospital.kt:49`, `ui/HospitalScreen.kt:40`, `res/raw/hospitals.json:6`).
   - **What happens** Five entries pass the stock flag. The file says phone verification is pending.
   - **Problem** The screen promises current stock and proximity without verification or distance calculation. Its full-height list pushes the disclaimer off screen.
   - **Fix** Require explicit confirmation, show a dated record and district, and display a pending state until verified.
   - **Impact** Users may rely on an unconfirmed destination.

4. **The app invents a bite time** (`model/HandoverData.kt:13`, `MainActivity.kt:186`).
   - **What happens** Opening the screen sets the clock. The user cannot edit it.
   - **Problem** Opening the app an hour after the bite displays “Just now”.
   - **Fix** Start with an unknown time. Allow entry of a past date and time.
   - **Impact** The handover can give a clinician an incorrect timeline.

5. **Case data disappears** (`MainActivity.kt:186,353`).
   - **What happens** The emergency screen owns symptoms and clears them in one tap.
   - **Problem** Leaving the screen can dispose of its state. A stray tap also discards the entire case.
   - **Fix** Keep one in-memory case above navigation. Ask before clearing.
   - **Impact** The user must reconstruct observations during handover.

6. **Emergency actions can disappear or crash** (`MainActivity.kt:195,239`, `ui/HospitalScreen.kt:216`).
   - **What happens** Scrolling moves the call button off screen. Buttons assume another app can open their requests.
   - **Problem** A tablet without a dialer throws an exception. The browser fallback can fail too.
   - **Fix** Pin the dial action, open the dialer for confirmation, and show the number or address when a handler is missing.
   - **Impact** The user loses the emergency action or the active screen.

7. **Draft content looks final** (`MainActivity.kt:170,289`, `res/raw/first_aid_content.json:4`).
   - **What happens** About advertises a model and stable version. The content file records pending review.
   - **Problem** No model ships in this tree. The interface omits the review status.
   - **Fix** Show the build version and review status. Remove the model claim and empty photo controls until available.
   - **Impact** Users may overestimate what this student preview can do.

8. **Labels can silently change** (`scripts/manifest.py:85,124,145`).
   - **What happens** The loader ignores the configured class field and accepts partial matches in both directions.
   - **Problem** “nonvenomous” mapped to “other_venomous”. Whitespace mapped to “cobra_type”. A CSV with only `class_name` loses its label.
   - **Fix** Read the configured field, normalize exact aliases and reject blank or ambiguous values.
   - **Impact** Incorrect training labels make evaluation unreliable.

9. **Missing observation IDs defeat the split** (`scripts/manifest.py:166`, `scripts/split.py:49`).
   - **What happens** Missing metadata creates an ID per path. Missing fields in existing records can produce the shared string “None”.
   - **Problem** Two photos from one event can cross splits. Distinct events with missing IDs can collapse together.
   - **Fix** Flag missing identifiers for review. Use a stable event key across files and test for leakage.
   - **Impact** Test scores can include cases already seen during training.

10. **Small splits crash after opening output files** (`scripts/split.py:29,94`).
    - **What happens** Empty input divides by zero. One observation leaves the training split empty.
    - **Problem** Both errors reproduced. Reading `rows[0]` after opening a CSV for writing can truncate an earlier result.
    - **Fix** Validate input and ratios before writing. Use a fixed header for empty subsets and replace files only after success.
    - **Impact** A failed run can leave empty or mismatched outputs.

## Should fix

11. **Near-duplicate reports disagree with removal** (`scripts/dedup.py:148,209`).
    - **What happens** Preview compares different image fingerprints within a threshold. Apply checks equality only.
    - **Problem** Fingerprints one bit apart appear in the report but survive removal. Equal fingerprints skip that report.
    - **Fix** Build one deterministic list of candidates with a retained original. Reuse it for dry run and quarantine.
    - **Impact** A reviewed preview cannot predict which files will move.

12. **Source metadata can attach to the wrong image** (`scripts/manifest.py:125,165,184`).
    - **What happens** Records use bare file names and a source-wide licence.
    - **Problem** Two subfolders containing `001.jpg` share one record. Different image licences get the same output.
    - **Fix** Match by relative path and retain image-level attribution. Flag unresolved records.
    - **Impact** The manifest loses its evidence for origin and permitted use.

13. **Tests miss the riskiest transitions** (`HandoverDataTest.kt:10,71`).
    - **What happens** The suite checks the data class. Its final test counts a set created inside the test.
    - **Problem** Removing an urgent flag from the production rule would still pass that count. No test checks tab switches or pending hospitals.
    - **Fix** Exercise production rules, pending records, switching tabs and cancelled deletion.
    - **Impact** A regression can pass the existing suite.

14. **Photo comparisons grow rapidly** (`scripts/dedup.py:148`).
    - **What happens** Every distinct fingerprint is compared with every other one using binary strings.
    - **Problem** Ten thousand unique hashes require 49,995,000 comparisons. Apply also reads each image again.
    - **Fix** Reuse hashes, use integer bit counts and index candidates by shared bit segments for larger datasets.
    - **Impact** A full batch can spend most of its time comparing unrelated images.

## Nice to have

15. **Two copies of each step** (`res/values/strings.xml:7`, `res/raw/first_aid_content.json:6`).
    - **What happens** The current screen reads JSON. Seven old XML entries still exist.
    - **Problem** Correcting an XML entry leaves the screen unchanged.
    - **Fix** Remove the seven unused strings. Keep JSON as the single source.
    - **Impact** Reviewers can edit the wrong copy.

**Verdict** Fix the build, case handling and verification display first. Protect original files before any dataset cleanup.

**Lean** 7 duplicate lines and 0 dependencies can be removed for finding 15 alone.

**Not checked** Physical hardware, real emergency calls, live stock, clinical sign-off, external image licences, production datasets and model accuracy. Python checks used synthetic inputs and dry runs. The audit covers the pre-redesign snapshot. Android paths are relative to the application package or main resources.
