# Incomplete Work — Week 1 & Week 2

> Week 1–2 follow-up with results and remaining field work. See [workprogress.md](workprogress.md).

---

## Week 1: Setup and scope

| # | Task | Role | Status | Blocker |
|---|------|------|--------|---------|
| 1 | GPU training works (Colab/WSL2); toy model trained | P1 | Pending GPU runtime | Ubuntu sees the RTX 5070. CUDA-enabled PyTorch and two smaller runtime downloads failed DNS retries. [Toy training script](scripts/toy_gpu.py) ready. |
| 2 | Clinical reviewer + herpetology contact booked | P3 | Pending booking | [Candidates and outreach draft](docs/field-verification.md#reviewers-and-faculty). |
| 3 | SnakeCLEF metadata downloaded; India filter checked | P1 | Done | 6,579 `IN` rows across three files. [Data readiness](docs/data-readiness.md#snakeclef-india-filter) |
| 4 | Indian national snakebite protocol read; first-aid steps listed with page refs | P3 | Done | [Guideline review and app references](docs/first-aid-protocol.md). Clinical sign-off pending. |
| 5 | Usable Indian images per class group counted; licences recorded | P1 | Done for the available licensed sets | [243 SnakeCLEF-based and 392 independent pilot images](docs/data-readiness.md#results). |
| 6 | Class groups agreed with faculty | P3 | Pending approval | [Proposed groups](docs/scope.md) ready for faculty. |
| 7 | Go/no-go note on image counts per group | P1 | Done | Development only. [Evaluation no-go](docs/data-readiness.md#go-or-no-go). |
| 8 | App runs on real phone in airplane mode | P2 | Pending device | Debug APK builds. No phone available for the [acceptance run](docs/field-verification.md#real-phone-acceptance). |
| 9 | One-page project scope drafted | P3 | Done | [Project scope](docs/scope.md). Team acceptance pending. |
| 10 | Friday exit test for offline emergency screen, toy model and scope agreement | All | Pending | Real-phone testing, GPU toy training and team agreement outstanding. |

---

## Week 2: Data pipeline and handover card

| # | Task | Role | Status | Blocker |
|---|------|------|--------|---------|
| 11 | Hospital calls started: ASV stock, who confirmed, date | P3 | Pending calls | [Nine-facility queue and verification fields](docs/field-verification.md#hospital-verification). |
| 12 | Hospital calls continued | P3 | Pending first calls | Record follow-ups only after contact. |
| 13 | Full data split run; split summary table written | P1 | Done for the available licensed sets | [Split results](docs/data-readiness.md#results). 99/21/22 observations for the SnakeCLEF-based set, with no overlap. |
| 14 | Friday exit test for non-overlapping split and offline handover | All | In progress | Split check passed. Offline host rendering passed. Device interaction pending. |

---

## Evidence and remaining work

- Data files, licence manifests and split CSVs are local under `data/`. The [summary](docs/data-readiness.md) records counts and the decision.
- Android build and unit tests run locally. The offline host preview covers rendering. The [device checklist](docs/field-verification.md#real-phone-acceptance) covers interaction and airplane mode.
- The [field verification sheet](docs/field-verification.md) tracks reviewer booking, class approval, hospital calls and follow-ups.

---

## Dependency Graph

```
P1: SnakeCLEF data (W1#3)
       → Image counts (W1#5)
           → Go/no-go (W1#7)
               → Toy model (W1#1)

P3: Protocol read (W1#4)
       → Class groups agreed (W1#6)
           → Scope drafted (W1#9)

P3: Hospital calls (W2#11,12)
       → Verified ASV data (already in JSON, needs confirmation)

P1: Actual data
       → Full split run (W2#13)
           → Exit test (W2#14)
```

---

## Completed (Reference)

### Week 1 ✅
- Git repo + Android Compose project (min SDK 26) — Commit 1b7d4ad
- Emergency screen: Call 108 button (dial intent) — Commit 1b7d4ad
- First-aid content file (JSON with protocol refs) — `res/raw/first_aid_content.json`
- Unit tests for handover data — `HandoverDataTest.kt`
- High-contrast theme + safety warning — Commit 1b7d4ad

### Week 2 ✅
- Manifest script → CSV — `scripts/manifest.py`
- Handover card UI (bite time + symptoms) — Done W1
- District hospital list (Tirunelveli, 9 hospitals) — `hospitals.json`
- Dedup script (exact + near-duplicate) — `scripts/dedup.py`
- In-memory case only (no history) — `HandoverData` model
- Observation-level 70/15/15 split + assertion — `scripts/split.py`
- First-aid screen reads content file — Wired in `EmergencyScreen`
- Consent form for photo collection — `docs/consent_form.md`
- Hospital screen (verified ASV only) — `HospitalScreen.kt`
- Navigation (Emergency, Hospitals, About) — Bottom nav in `MainActivity`
