# Test Plan — NagRaksha Snakebite First-Aid App

**Version:** 1.0  
**Date:** 2026-12-17  
**Gate:** Week 8 (Feature Freeze)

---

## Scope

This is a plan. Physical device checks, clinical approval, verified hospital listings and final model evaluation are pending. Inference checks apply only to the debug instrumentation build. Do not place test calls to emergency services.


Test the complete app functionality including:
- Emergency screen (offline, always accessible)
- Handover card (bite time, symptoms, photo)
- Hospital directory (verified ASV only)
- Myth buster screen
- About screen
- Navigation
- Model inference (TFLite on-device)
- Photo flow (camera/gallery → blur check → handover)

---

## Proposed test environment

| Environment | Devices | Network |
|-------------|---------|---------|
| **Primary** | Pixel 6a (8GB RAM), Samsung A14 (4GB RAM) | Airplane mode |
| **Secondary** | Emulator API 26, 28, 30, 34 | WiFi + Airplane |
| **Budget** | Redmi 9A (2GB RAM), Moto E (3GB RAM) | Airplane mode |

---

## Test Cases

### 1. Emergency Screen (Critical Path)

| ID | Test | Expected | Priority |
|----|------|----------|----------|
| E-01 | Launch app → Emergency screen visible | Screen loads <2s, no network call | P0 |
| E-02 | Call 108 button → Opens dialer | Dialer opens with "108" | P0 |
| E-03 | Open Call 108 in airplane mode | Dialer opens or an unavailable message appears. Do not place a call | P0 |
| E-04 | First-aid steps | All six JSON steps are scrollable | P0 |
| E-05 | Large text / high contrast | Text ≥16sp, contrast ratio ≥4.5:1 | P0 |
| E-06 | Safety warning visible | Preview limitations visible | P0 |
| E-07 | Screen reader labels | All elements have content descriptions | P1 |
| E-08 | Rotate device (portrait locked) | Stays portrait | P1 |

### 2. Handover Card

| ID | Test | Expected | Priority |
|----|------|----------|----------|
| H-01 | New case | Bite time shows Unknown | P0 |
| H-02 | Edit bite time → date/time picker | Picker opens, saves correctly | P0 |
| H-03 | Future time rejected | Toast shown, not saved | P1 |
| H-04 | Symptom checklist (6 items) | All toggles work, urgent marked | P0 |
| H-05 | Urgent symptoms → red warning icon | ✓ for 4 urgent symptoms | P0 |
| H-06 | Clear case button → confirmation | Dialog appears, clears on confirm | P0 |
| H-07 | In-memory only (no persistence) | Restart app → empty handover | P0 |

### 3. Photo Flow

| ID | Test | Expected | Priority |
|----|------|----------|----------|
| P-01 | Take photo button → Camera intent | Camera opens | P0 |
| P-02 | Choose gallery button → Picker | Gallery opens | P0 |
| P-03 | Choose clear photo | Preview appears without retake dialog | P0 |
| P-04 | Blur check on blurry photo | "Retake recommended" dialog | P0 |
| P-05 | Select Use photo | Attaches image to handover | P0 |
| P-06 | Retake dialog → "Retake Photo" | Reopens camera | P0 |
| P-07 | Photo preview shown | Image displayed, scaled correctly | P0 |
| P-08 | Check attached photo | Preview limitation visible, no predictions | P0 |
| P-09 | Select a symptom, start photo analysis, clear the case immediately | No late photo or symptoms return | P0 |
| P-10 | Cancel camera or dismiss retake | Existing attachment remains unchanged | P0 |
| P-11 | Remove photo | Attachment clears, original gallery file remains | P0 |
| P-12 | **Never blocks first aid** | Emergency screen always accessible | P0 |

### 4. Model inference in debug tests

| ID | Test | Expected | Priority |
|----|------|----------|----------|
| M-01 | TFLite model loads | No crash, interpreter ready | P0 |
| M-02 | Inference <500ms on mid-range | Logs show timing | P1 |
| M-03 | Output classes match 7 groups | All 7 labels possible | P0 |
| M-04 | Temperature scaling applied | Confidence calibrated | P1 |
| M-05 | Reject threshold works | Low confidence → "unsure" | P1 |
| M-06 | FP32 and FP16 both load | Both models initialize | P1 |
| M-07 | Compare 20 reference images | Top class matches. Maximum logit error at most 0.0001 for FP32 and 0.01 for FP16 | P0 |

### 5. Hospital screen using verified fixtures for actions

| ID | Test | Expected | Priority |
|----|------|----------|----------|
| HS-01 | Load current directory | Verification pending, no hospital cards | P0 |
| HS-02 | Supply verified and unverified test entries | Only phone-verified stock with contact, confirmer and date appears | P0 |
| HS-03 | Verified fixture | Last confirmed date visible | P0 |
| HS-04 | Fixture with no stock | Hidden | P0 |
| HS-05 | Call button → dialer | Hospital phone number | P0 |
| HS-06 | Map button → Maps app | Opens Google Maps / browser fallback | P0 |
| HS-07 | No Maps app → browser | https://maps.google.com fallback | P1 |
| HS-08 | Stock confirmation date | Matches the fixture | P0 |
| HS-09 | Disclaimer visible | "Stock can change. Call ahead." | P1 |

### 6. Myth Buster Screen

| ID | Test | Expected | Priority |
|----|------|----------|----------|
| MB-01 | 12 myths listed | All 12 from JSON | P0 |
| MB-02 | Myth (red) + Fact (green) layout | Clear visual distinction | P0 |
| MB-03 | Protocol reference shown | Section number visible | P1 |
| MB-04 | Scrollable | All items accessible | P0 |
| MB-05 | Before first myth | Draft and pending clinical review visible | P0 |

### 7. Navigation

| ID | Test | Expected | Priority |
|----|------|----------|----------|
| N-01 | Bottom nav (5 tabs) | Emergency, Handover, Hospitals, Myths, About | P0 |
| N-02 | Tap tab → switches screen | Instant, state preserved | P0 |
| N-03 | Emergency always first tab | Start destination = Emergency | P0 |
| N-04 | Handover state preserved | Switch tabs → data remains | P0 |
| N-05 | Back press on Emergency → exit | App closes (not navigate back) | P0 |

### 8. About Screen

| ID | Test | Expected | Priority |
|----|------|----------|----------|
| A-01 | Version shown | Matches BuildConfig.VERSION_NAME | P1 |
| A-02 | Safety warning visible | "Cannot identify snakes or rule out danger" | P0 |
| A-03 | Review status shown | From first_aid_content.json | P1 |
| A-04 | Storage note | "Case details stay in memory..." | P1 |

### 9. Offline / Airplane Mode

| ID | Test | Expected | Priority |
|----|------|----------|----------|
| O-01 | Full app works offline | All screens, no network calls | P0 |
| O-02 | Tap Call 108 | Check dialer intent only | P0 |
| O-03 | Verified hospital fixture | Check dialer intent only | P0 |
| O-04 | Maps fallback | Check browser intent only. Map loading may require connectivity | P0 |

### 10. Budget Phone Performance

| ID | Test | Device | Expected | Priority |
|----|------|--------|----------|----------|
| BP-01 | App launch <3s | Redmi 9A (2GB) | <3s cold start | P1 |
| BP-02 | Inference <1s | Redmi 9A | <1000ms | P1 |
| BP-03 | No OOM crashes | Moto E (3GB) | Stable 10 min use | P1 |
| BP-04 | UI responsive | All | 60fps scrolling | P1 |

### 11. Accessibility

| ID | Test | Expected | Priority |
|----|------|----------|----------|
| A11y-01 | TalkBack navigation | All elements reachable | P1 |
| A11y-02 | Content descriptions | Meaningful labels | P1 |
| A11y-03 | Touch targets ≥48dp | Buttons, checkboxes | P1 |
| A11y-04 | Text scaling (200%) | No truncation/overflow | P1 |
| A11y-05 | Contrast ratio | ≥4.5:1 all text | P1 |

---

## Regression Test Suite (Run at Gate 2)

1. **Full offline run** — All applicable preview screens in airplane mode
2. **Model verification** — Compare 20 reference I/O Python vs Kotlin
3. **Data integrity** — Manifest → split → train → eval pipeline reproduces
4. **Signed content** — All JSON files have reviewer + date
5. **Licence compliance** — data_licences.json complete

---

## Pass Criteria for Gate 2 (Week 8)

| Criterion | Threshold |
|-----------|-----------|
| P0 tests passing | 100% |
| P1 tests passing | ≥90% |
| VCH rate (test) | <2% (95% CI upper <5%) |
| Inference time (mid) | <300ms |
| Inference time (budget) | <1000ms |
| App size (APK) | <50MB |
| Crash rate | 0% in 30-min monkey test |

---

## Test Execution

| Phase | When | Who |
|-------|------|-----|
| Unit tests | Every commit | Developer running Gradle and unittest |
| Integration | Daily | P2 |
| Device testing | Week 7-8 | P2 + P3 |
| Gate 2 review | End Week 8 | All |

---

## Defect Tracking

| Severity | SLA |
|----------|-----|
| Critical (P0 blocker) | Fix before Gate 2 |
| High (P1) | Fix within 2 days |
| Medium | Fix before release |
| Low | Best effort |

---

## Sign-off

| Role | Name | Date | Signature |
|------|------|------|-----------|
| P1 (ML) | | | |
| P2 (Android) | | | |
| P3 (Clinical) | | | |
