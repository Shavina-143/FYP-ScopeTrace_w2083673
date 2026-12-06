# Methodology

ScopeTrace follows **CRISP-DM**, the standard process for data analytics projects. Each stage below lists what is done, the notebook that does it, and the evidence it produces.

| CRISP-DM stage | ScopeTrace work | Notebook |
| --- | --- | --- |
| 1. Business understanding | Sri Lankan problem, research gap, requirements | — (see README) |
| 2. Data understanding | REAL-Colon audit | `01_data_audit` |
| 3. Data preparation | Frame sampling, datasets, splits | `02`–`05` |
| 4. Modelling | Detector, quality model, grouping, triage | `06`–`08` |
| 5. Evaluation | RQ1, RQ2, RQ3 | `09`–`10` |
| 6. Deployment | Streamlit review app | `app/` |

---

## 1. Business understanding

- **Users:** endoscopists and junior doctors reviewing recorded procedures; unit managers who audit quality.
- **Need:** complete, consistent reports with visual evidence, without extra workload or cloud costs.
- **Success criteria:** the research questions in the [README](../README.md#aim-and-research-questions).

## 2. Data understanding: the REAL-Colon audit

Before any modelling, all 60 REAL-Colon procedures were audited using metadata and annotations only (about 72 MB).

| Check | Result | Decision |
| --- | --- | --- |
| Totals vs published dataset | Annotation files, boxes and lesions match | Use REAL-Colon as the external test set |
| Lesion join | 132 lesions in metadata ↔ 132 annotated tracks | Ground truth is reliable |
| Large polyps | Only 3 lesions ≥ 10 mm; no patient has more than 4 premalignant polyps | Surveillance-interval question dropped |
| Count errors vs guideline intervals | One error changes the interval for 3 (ESGE 2020) / 4 (BSG 2020) of 60 patients | Follow-up interval stays a clinician decision |
| Naive grouping | ~10 s time-gap grouping inflates polyp counts about 1.8× | Keep B1 grouping; report B0 as a baseline |
| Polyp-free videos | 14 of 60 | Use them to measure false alarms |
| Bowel prep | BBPS 6–9, none inadequate | Train the prep model on HyperKvasir instead |
| Missing fields | No dysplasia grade, villous, piecemeal or family-history data | Recorded as limitations |

All results are reproduced by `notebooks/01_data_audit.ipynb` and saved with a decision log.

## 3. Data preparation

### Datasets

| Dataset | Role | Content used |
| --- | --- | --- |
| REAL-Colon | Development (4 videos) and test (28 videos) | Frames, boxes, lesion IDs, size, site, histology, BBPS |
| HyperKvasir | Training | 1,000 polyp images with masks; `bbps-0-1` and `bbps-2-3` classes |

### Splits

| Set | Videos | Use |
| --- | --- | --- |
| Train | HyperKvasir only | Train the detector and quality model |
| Development | 4 REAL-Colon videos (one per cohort) | Tune thresholds |
| Test | 28 REAL-Colon videos: published validation (10) and test (9) splits plus 9 polyp-free videos | Final results only |

The published 9-video test split (Parolari et al., 2025) is also reported separately for comparison. Splits are frozen in `data/splits.json` with a date before any test video is processed.

### Processing steps

1. **Sample** about 2 frames per second (every `round(fps / 2)`-th frame), keeping original frame numbers.
2. **Crop** the black endoscope border (fixed per video) and **resize** to 640 px; save a mapping table so boxes can be drawn back on the original frames.
3. **Convert** HyperKvasir masks to bounding boxes in YOLO format.
4. **Build** the bowel-prep classification set and compute a blur score for every sampled REAL-Colon frame.
5. **Check** 20 random frames per dataset visually, and confirm no REAL-Colon frame is in any training set.

## 4. Modelling

| Model | Approach | Tuned on |
| --- | --- | --- |
| Polyp detector | YOLO or UNet fine-tuned from pretrained weights | HyperKvasir train/val split |
| Quality model | Image classifier (poor vs good prep) + Laplacian blur score | HyperKvasir |
| Grouping | B1 rule (time gap + IoU); B0 (time gap only) as baseline | Development videos |
| Triage | Rules on confidence, quality and detection length | Development videos |
| Report drafting | Structured fields first; local Qwen summary from fields only | — |

Random seed 42 everywhere. All thresholds and model versions are frozen before the test videos are run.

## 5. Evaluation

| RQ | Test data | Metrics |
| --- | --- | --- |
| RQ1 | 28 test videos | Lesion recall at IoU ≥ 0.5, false alarms per minute, triage accuracy, share of missed polyps inside 🔴 segments; polyp-count error B0 vs B1 |
| RQ2 | 28 test videos | Required fields filled (%), field accuracy (count, location, size, BBPS) against REAL-Colon metadata, summary sentences traceable to a field (%) |
| RQ3 | 6 reports, 1 consultant | Task success, edits per field, time per report, usability score |

## Ethics and limitations

- Public, licensed data only; no patient data in this repository.
- Consultant sessions need ethics approval and informed consent first.
- The AI suggests; a clinician confirms and signs. The AI never sets follow-up intervals.
- REAL-Colon comes from centres in Europe, the USA and Japan; Sri Lankan equipment and patients may differ.
- The bowel-prep model cannot be tested on inadequate preparation in REAL-Colon (all BBPS ≥ 6).

## References

1. Biffi C. et al. REAL-Colon: a dataset for developing real-world AI applications in colonoscopy. *Scientific Data* 11, 539 (2024). https://doi.org/10.1038/s41597-024-03359-0
2. Borgli H. et al. HyperKvasir, a comprehensive multi-class image and video dataset for gastrointestinal endoscopy. *Scientific Data* 7, 283 (2020). https://doi.org/10.1038/s41597-020-00622-y
3. Parolari L., Cherubini A., Biffi C. Towards polyp counting in full-procedure colonoscopy videos. ISBI 2025. https://doi.org/10.1109/isbi60581.2025.10981023
4. Rathnayake Y.W.P.P. et al. Performance measures and quality standards in lower gastrointestinal endoscopy in Sri Lanka. *Sri Lanka Journal of Surgery* 41(2) (2023).
5. Lux T.J. et al. AI-based measurement of withdrawal time and automatic photodocumentation in colonoscopy. *Endoscopy* (2023). https://pmc.ncbi.nlm.nih.gov/articles/PMC11321719
6. Hassan C. et al. ESGE post-polypectomy surveillance guideline. *Endoscopy* 52 (2020). https://doi.org/10.1055/a-1185-3109
7. Rutter M.D. et al. BSG/ACPGBI/PHE post-polypectomy surveillance guidelines. *Gut* 69 (2020). https://doi.org/10.1136/gutjnl-2019-319858
8. Wirth R., Hipp J. CRISP-DM: towards a standard process model for data mining (2000).
