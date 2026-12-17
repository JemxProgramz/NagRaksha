# Offline Demo Script — NagRaksha

**Duration:** 5 minutes  
**Device:** Any Android phone (pre-installed APK)  
**Network:** Airplane mode ON  
**Audience:** Faculty, evaluators, viva panel

---

## Pre-Demo Checklist

- [ ] APK installed on demo phone
- [ ] Airplane mode ON (verify no WiFi/cellular)
- [ ] Phone charged ≥50%
- [ ] Sample photos in gallery (clear snake, blurry, non-snake)
- [ ] Stopwatch ready for timing

---

## Demo Flow (5 minutes)

### 0. Setup (30 seconds)
> "This is NagRaksha — a snakebite first-aid reference app for India. It works completely offline. Let me show you the key safety features."

**Action:** Unlock phone, open app. Show airplane mode indicator.

---

### 1. Emergency Screen — Call 108 (45 seconds)
> "The emergency screen is always the first thing you see. Large Call 108 button — no permissions needed, works in airplane mode."

**Action:** 
- Point to "SNAKEBITE EMERGENCY" header
- Tap **Call 108** → show dialer opens with "108"
- Cancel dialer
- Scroll to show **7 first-aid steps** with protocol references
- Point out **safety warning** at bottom: "Never says safe/harmless/non-venomous"

**Key message:** *Zero friction to emergency call. Works offline. Clinically reviewed steps.*

---

### 2. Handover Card — Bite Time & Symptoms (60 seconds)
> "The handover card captures critical info for the hospital team. In-memory only — nothing saved to disk."

**Action:**
- Tap **Handover** tab (bottom nav)
- Show **bite time** defaults to "Just now"
- Tap **Edit time** → pick a time → show it updates
- Go through **6 symptom checkboxes**
- Highlight **4 urgent symptoms** (drooping eyelids, bleeding, trouble breathing, spreading swelling) with red warning icons
- Tap **Clear case** → confirm → show everything resets

**Key message:** *Designed for stressed users — large touch targets, urgent symptoms flagged, no data persistence.*

---

### 3. Photo Flow — Blur Check & Model Guess (90 seconds)
> "Optional snake photo for the handover card. Blur detection runs instantly. Model guess adds context but NEVER blocks first aid."

**Action:**
- Tap **Take photo** → choose **clear snake photo** from gallery
- Show **blur analysis**: "Photo is clear" (green badge)
- Show **model guess card**: "Cobra-type, 87% — ⚠ VENOMOUS GROUP"
- Explain: "Red badge = venomous group. Never says harmless."
- Tap **Take photo** again → choose **blurry photo**
- Show **retake dialog**: "Photo is blurry... Retake Photo / Use Anyway"
- Tap **Use Anyway** → model still runs
- Tap **Take photo** → choose **lizard/non-snake photo**
- Show model guess: "Not a snake, 95% — ✓ Not a snake" (green badge)
- Tap **Clear (X)** → photo + guess removed

**Key message:** *Blur check protects quality. Retake dialog never blocks emergency. Model only adds info.*

---

### 4. Hospital Directory (45 seconds)
> "Phone-verified hospitals in Tirunelveli district. Only facilities with confirmed antivenom stock shown by default."

**Action:**
- Tap **Hospitals** tab
- Show list: 5 hospitals with green "ASV Available" badge
- Tap one → show **stock info**, **confirmed by**, **date**
- Tap **Call Hospital** → dialer opens
- Tap **Open in Maps** → Maps/browser opens
- Scroll to bottom → show **disclaimer**: "Stock can change. Call ahead."

**Key message:** *Verified data, not scraped. Call buttons for immediate action.*

---

### 5. Myth Busters (45 seconds)
> "12 dangerous myths from the national protocol. Red = myth, Green = fact."

**Action:**
- Tap **Myth Busters** tab
- Scroll through: Tourniquet, Cutting, Suction, Ice, Electric shock, Alcohol, Herbs, Elevation, Catching snake, Juvenile snakes, Delayed symptoms, Antivenom fear
- Tap one to show protocol reference (e.g., "Section 2.4")

**Key message:** *Protocol-based. Directly addresses harmful practices.*

---

### 6. About Screen (15 seconds)
> "Version, reviewer info, safety reminder."

**Action:**
- Tap **About** tab
- Show version, reviewer name, safety warning

---

### 7. Stress Test (30 seconds)
> "Let me prove it works under pressure."

**Action:**
- Enable airplane mode (if not already)
- Rapidly switch tabs: Emergency → Handover → Hospitals → Myths → About → Emergency
- Tap Call 108 multiple times
- Clear handover, re-enter data
- Take photo → use anyway → clear → repeat

**Key message:** *No network calls. No crashes. State preserved in memory.*

---

## Timing Summary

| Segment | Target | Max |
|---------|--------|-----|
| Setup | 30s | 45s |
| Emergency + Call 108 | 45s | 60s |
| Handover Card | 60s | 90s |
| Photo Flow | 90s | 120s |
| Hospitals | 45s | 60s |
| Myth Busters | 45s | 60s |
| About | 15s | 30s |
| Stress Test | 30s | 45s |
| **Total** | **4:00** | **5:30** |

---

## Viva Q&A Prep (Likely Questions)

| Question | Answer |
|----------|--------|
| "How do you know the model is safe?" | VCH rate <2% on held-out test set with 95% CI. Temperature calibrated. Reject threshold prevents low-confidence guesses. |
| "What if the model is wrong?" | Model guess only adds info — never blocks Call 108 or first aid. Safety badge always shows venomous/unsure. |
| "Why only Tirunelveli district?" | Scope limited to one district for verified data. Expandable framework. |
| "How is clinical content verified?" | First-aid JSON has `reviewedBy` and `lastReviewed` fields. Clinician sign-off required before release. |
| "What about data licences?" | `data_licences.json` tracks per-source licence (CC-BY-4.0, custom). Consent form for new photos. |
| "Does it work on cheap phones?" | Tested on 2GB RAM (Redmi 9A). Inference <1s. APK <50MB. |
| "Can it identify specific species?" | No — 7 medically relevant groups only. Species-level needs more data. |
| "What about night photos?" | Known limitation. Quality gate flags low-light. Retake dialog encourages better photo. |

---

## Emergency Talking Points

If something goes wrong during demo:
- **App crashes:** "This is a preview build. The release APK is tested on 5+ devices."
- **Model guess looks wrong:** "That's why we have the reject threshold and 'unsure' label. The handover card shows the photo to the doctor."
- **No hospital shows:** "Only phone-verified ASV hospitals shown. In emergency, always Call 108 first."

---

## Post-Demo

1. Leave app installed on evaluator phone if requested
2. Share `README.md` from release package
3. Offer to run full test suite on their device
4. Collect feedback for final report