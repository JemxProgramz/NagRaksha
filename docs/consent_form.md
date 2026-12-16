# Photo Collection Consent Form — NagRaksha Snakebite First-Aid App

**Version:** 1.0  
**Date:** 2026-12-16  
**Ethics Review:** Pending faculty review

---

## Purpose
We are collecting snake photographs to train and evaluate a machine learning model that helps identify snake types in India for a first-aid reference app (NagRaksha). The app provides emergency guidance (Call 108, first-aid steps, hospital lookup) and never diagnoses or replaces medical care.

## What We Collect
- **Photographs** of snakes (live, dead, or shed skins) taken in India
- **Metadata** (optional): approximate location (district level), date, time, snake species if known
- **No personally identifiable information** is collected (no names, phone numbers, GPS coordinates)

## How Data Will Be Used
1. **Training** a snake classification model (MobileNetV3-based) to recognize medically significant snake groups in India
2. **Evaluation** on a held-out test set to measure accuracy and safety (venomous-called-harmless rate)
3. **App integration** — the model runs on-device (TensorFlow Lite) to show a "model guess" on the handover card; it never blocks access to first aid or the emergency call button

## Data Handling
- Images stored on secure, access-controlled storage during the project
- **Manifest CSV** records: relative path, source, licence, observation ID, group label — no personal data
- After project completion, the dataset will be:
  - Archived for reproducibility (code, model card, split summary)
  - **Not** released publicly without separate ethics approval
- All data deleted from collection devices after transfer

## Your Rights
- Participation is **voluntary** — you may decline or withdraw at any time
- You may request deletion of your contributed photos by contacting the project team
- No compensation is provided for participation

## Safety & Ethics
- **Never handle live venomous snakes** for photography
- Photos of dead snakes, shed skins, or from a safe distance (>3 meters) are preferred
- The app **never says a snake is safe, harmless, or non-venomous** — the model only adds information, never lowers urgency
- Emergency screen (Call 108 + first aid) works offline and is never blocked by model results

## Licensing
By submitting photos, you grant the project team a **non-exclusive, royalty-free licence** to use the images for:
- Model training and evaluation (this project only)
- Internal research publications (conference papers, thesis)
- You retain copyright

**Preferred licence for dataset:** CC-BY-4.0 (allows sharing with attribution)  
If you prefer a different licence, please specify: _______________________

## Contact
- **Principal Investigator:** [Faculty Name], [Department], [Institution]
- **Student Team:** [Names], [Course/Project]
- **Email:** [project-email@institution.edu]

---

## Consent Declaration

I have read and understood the above information. I voluntarily agree to contribute photographs for the NagRaksha project.

| Field | Details |
|-------|---------|
| **Name (print)** | ________________________________________ |
| **Signature** | ________________________________________ |
| **Date** | ________________________________________ |
| **Phone/Email (optional, for withdrawal)** | ________________________________________ |
| **Licence preference** | ☐ CC-BY-4.0  ☐ Other: ___________________ |

**Witness (faculty/staff):**  
Name: _________________________  Signature: _________________________  Date: ___________

---

## For Project Team Use

| Field | Details |
|-------|---------|
| **Observation ID** | ________________________________________ |
| **Source** | Volunteer / Rescuer / Faculty / Other: ______ |
| **Group Label** | ☐ Cobra-type  ☐ Krait-type  ☐ Russell's Viper  ☐ Saw-scaled Viper  ☐ Pit Viper  ☐ Other Venomous  ☐ Not a Snake |
| **Image Count** | ______ |
| **Date Received** | ________________________________________ |
| **Stored At** | ________________________________________ |