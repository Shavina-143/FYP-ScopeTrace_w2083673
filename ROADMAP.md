# Roadmap

ScopeTrace follows the CRISP-DM process. Each phase ends with a checkpoint that must pass before the next phase starts.

**Current phase:** 🟡 Phase 1 — Data understanding (December 2026)

```mermaid
gantt
    title ScopeTrace development plan (Dec 2026 – Apr 2027)
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Understanding
    Data audit and scope agreement      :a1, 2026-12-01, 2026-12-20
    section Preparation
    Frame extraction and datasets       :a2, 2026-12-15, 2027-01-10
    section Modelling
    Polyp detector                      :a3, 2027-01-05, 2027-01-25
    Quality model and triage            :a4, 2027-01-15, 2027-01-31
    section Build
    Report drafting and review app      :a5, 2027-02-01, 2027-02-28
    section Evaluation
    Technical evaluation (RQ1, RQ2)     :a6, 2027-03-01, 2027-03-20
    Consultant tasks (RQ3)              :a7, 2027-03-15, 2027-03-31
    section Write-up
    Buffer and final report             :a8, 2027-04-01, 2027-04-14
```

---

## Phase 1 — Data understanding · until 20 Dec 2026

- [ ] Run the REAL-Colon audit on all 60 videos ([`notebooks/01_data_audit.ipynb`](notebooks/01_data_audit.ipynb))
- [ ] Confirm totals match the published dataset (2,757,723 annotation files, 351,264 boxes, 132 lesions)
- [ ] Produce data-profile charts and `decisions.md`
- [ ] Agree final scope and report fields with the supervisor
- [ ] Choose the 4 development videos and freeze `splits.json`

**Checkpoint:** integrity checks pass; split frozen and dated.

## Phase 2 — Data preparation · 15 Dec 2026 – 10 Jan 2027

- [ ] Extract frames at about 2 fps for 4 development + 28 test videos (`02_frames`)
- [ ] Crop the endoscope border, resize to 640 px, save the frame-mapping table
- [ ] Convert HyperKvasir polyp masks to YOLO boxes (`03_hyperkvasir`)
- [ ] Build the bowel-preparation dataset and blur scores (`04_quality`)
- [ ] Visual quality checks on 20 random frames per dataset (`05_checks`)
- [ ] Write the data card (`docs/METHODOLOGY.md` → Data)

**Checkpoint:** no REAL-Colon frame appears in any training set; boxes line up with polyps.

## Phase 3 — Modelling · 5–31 Jan 2027

- [ ] Train the polyp detector; report recall on development videos by 15 Jan
- [ ] Train the bowel-preparation classifier
- [ ] Implement B1 grouping and the B0 baseline
- [ ] Implement 3-level triage rules and tune thresholds on development videos only
- [ ] Add Grad-CAM heatmaps and confidence scores

**Checkpoint:** recall and triage accuracy reported on development videos; thresholds frozen.

## Phase 4 — Build · February 2027

- [ ] Structured report schema and field filling
- [ ] Local LLM summary written only from structured fields
- [ ] Streamlit review screen: clips, heatmaps, "jump to video"
- [ ] SQLite store with append-only edit log and sign-off
- [ ] Automated tests: timestamp jumps within 1 s, edit-log integrity

**Checkpoint:** every report field filled from one test video; all tests pass.

## Phase 5 — Evaluation · March 2027

- [ ] RQ1: detection recall, false alarms per minute, triage accuracy on 28 test videos
- [ ] RQ2: report completeness and field accuracy against REAL-Colon metadata
- [ ] RQ3: consultant review of 6 reports (task success, edits per field, usability)
- [ ] Report the published 9-video test split separately

**Checkpoint:** RQ1–RQ3 results tables complete.

## Phase 6 — Write-up · 1–14 April 2027

- [ ] Final report and viva preparation
- [ ] Tag release `v1.0` and update README results

---

## Later (out of scope for the FYP)

- Validation on Sri Lankan hospital video, subject to ethics approval
- Integration with the national hospital information system (HHIMS)
- Polyp-type prediction, pending stronger evidence of clinical benefit
