# NagRaksha project scope

NagRaksha is a student Android prototype for suspected snakebite in the Tirunelveli pilot area. It aims to make emergency information and patient handover available during poor connectivity.

## In scope

- Android 8.0 and later. Offline first-aid reference, a persistent 108 dialer button and a handover card with bite time and observed symptoms. [District ambulance number](https://tirunelveli.nic.in/helpline/)
- A small directory of public hospitals and health centres. Show antivenom information only after direct confirmation and display its confirmation date. [District health services](https://tirunelveli.nic.in/health/)
- Research-only image classification and photo quality checks. Proposed classes are cobra-type, krait-type, Russell's viper, saw-scaled viper, pit viper, other venomous and non-snake training examples. Faculty and herpetology agreement is pending.
- Evaluation on independently held-out observations, with licence and attribution records, group-level results and an explicit review of safety-critical errors.

## Out of scope

Clinical diagnosis, treatment selection, stock guarantees, emergency dispatch, patient history, public image uploads and statewide hospital coverage.

## Safety and acceptance

- Keep the emergency path available independently of location, camera and model output. A photo or prediction must never lower urgency.
- Keep case details in memory. Clear on request and avoid shared photo storage.
- Require clinician approval before treating first-aid text as signed off. Require direct confirmation before listing a facility as having antivenom.
- Demonstrate emergency and handover flows on real hardware in airplane mode, and get team agreement on this scope and the class groups.
