# ScopeTrace

**Linking every colonoscopy finding back to its video evidence.**

ScopeTrace is an offline, privacy-preserving research prototype that detects colorectal polyps in recorded colonoscopy video, flags poor-quality segments where polyps may be missed, and drafts a structured, evidence-linked report that a clinician reviews, edits and signs.

> **Final Year Project** · BSc (Hons) Business Data Analytics · University of Westminster (module 6DATA007C)
> **Author:** Haritha Thillainathan (w2083673) · **Supervisor:** Mr. Fouzul Hassan
> **Status:** 🟡 In development: data understanding stage (December 2026). See the [roadmap](ROADMAP.md).

> ⚠️ **Research prototype, not a medical device.** ScopeTrace does not diagnose. Every output is a suggestion that a qualified clinician must confirm. It has not been clinically validated and must not be used for patient care.

---

## Contents

- [The problem](#the-problem)
- [Research gap](#research-gap)
- [Aim and research questions](#aim-and-research-questions)
- [Objectives](#objectives)
- [How it works](#how-it-works)
- [Repository structure](#repository-structure)
- [Quick start](#quick-start)
- [Data](#data)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [Licence](#licence)
- [Citation](#citation)
- [Acknowledgements](#acknowledgements)

---

## The problem

Sri Lanka performs more colonoscopies for a rising cancer, with fewer specialists and incomplete records.

| Issue | Evidence |
| --- | --- |
| Rising colorectal cancer | 24,263 new cases recorded 2005–2019, with a significant upward trend for men and women ([Kariyawasam et al., 2022](https://doi.org/10.4038/jccpsl.v27i5.8433)) |
| No screening, no registry | Colonoscopy is used ad hoc for symptomatic patients, and there is no national colonoscopy registry ([Samarakoon et al., 2018](https://doi.org/10.1186/s12876-018-0798-7)) |
| Incomplete reports | In a 2023 audit of 210 procedures, no report covered every quality item, withdrawal time was never recorded and no lesion was photo-documented ([Rathnayake et al., 2023](https://storage.googleapis.com/jnl-sljo-j-sljs-files/journals/1/articles/8979/64c6e5b21479c.pdf)) |
| Specialist shortage | 1,489 doctors left the country between 2022 and 2024 ([Sunday Times, 2025](https://www.sundaytimes.lk/250720/news/1489-doctors-left-the-country-from-2022-2024-lanka-loses-rs-12-5bn-606232.html)) |

The 2023 audit recommends a standard proforma and electronic documentation. ScopeTrace builds that, adds AI assistance, and links every finding to the video frames that support it.

## Research gap

No published work evaluates an **offline, AI-assisted colonoscopy report that links each field to video evidence and flags poor-quality segments**, in a low-resource setting.

- AI documentation works elsewhere: an AI prototype documented the caecum in 98 of 100 exams, against 88 in the original reports ([Lux et al., 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC11321719)).
- Video quality can be judged automatically: blur, bubbles and fluid were flagged at 96.2% accuracy ([Sensors, 2023](https://www.mdpi.com/1424-8220/23/3/1211)), and bowel cleanliness was scored at 91.7% on external videos ([Feng et al., 2023](https://doaj.org/article/f61c9f61a2a449abb4876b4dfc952862)).
- Detectors fail on poor frames: REAL-Colon's own baseline missed polyps under water or bubbles ([Biffi et al., 2024](https://doi.org/10.1038/s41597-024-03359-0)).
- Sri Lanka has the documentation gap but no tested tool to close it.

## Aim and research questions

**Aim:** build and evaluate an offline tool that detects polyps, flags poor-quality video segments and drafts a structured, evidence-linked colonoscopy report for clinician sign-off.

| RQ | Question | Measured by |
| --- | --- | --- |
| **RQ1** Detection and triage | How accurately does the system detect polyps and flag segments where polyps may be missed? | Lesion recall, false alarms per minute, triage accuracy |
| **RQ2** Report quality | How complete and accurate is the auto-drafted report against ground truth and quality standards? | Required fields filled (%), field accuracy, edits per field |
| **RQ3** Clinician use | Can a consultant review, trace evidence and sign off a report correctly? | Task success, edit rate, usability rating |

## Objectives

| Deadline | Objective | Done when |
| --- | --- | --- |
| 20 Dec 2026 | Complete data audit; agree scope and report fields | Audit notebook, decision log, signed-off field list |
| 31 Jan 2027 | Train detector; build quality model and triage | Recall and triage accuracy on development videos |
| 28 Feb 2027 | Build report drafting, evidence links, edit history and sign-off | Every report field filled from one test video; timestamp jumps within 1 s |
| 31 Mar 2027 | Evaluate on held-out REAL-Colon videos; run consultant tasks | RQ1–RQ3 results tables |
| 1–14 Apr 2027 | Buffer and write-up | Final report |

## How it works

```mermaid
flowchart LR
    A[Colonoscopy video frames] --> B[Frame sampling<br/>~2 fps]
    B --> C[Polyp detection<br/>YOLO / UNet]
    B --> D[Quality prediction<br/>blur · bubbles · bowel prep]
    C --> E[B1 grouping<br/>one clip per polyp]
    E --> F[Triage<br/>🟢 confident · 🟡 check · 🔴 possible miss]
    D --> F
    F --> G[Report drafting<br/>structured fields → local LLM summary]
    G --> H[Clinician review<br/>edit · confirm · sign]
    H --> I[(Signed report<br/>+ append-only edit log)]
```

1. **Detect:** a detector trained on public polyp images finds candidate polyps in each sampled frame.
2. **Assess quality:** a quality model scores blur, bubbles and bowel preparation for each frame.
3. **Group:** detections of the same polyp are joined into one clip (B1: time gap plus box overlap).
4. **Triage:** each finding and segment gets a level: confident, needs checking, or possible miss.
5. **Draft the report:** structured fields are filled first; a **local** language model writes the summary only from those fields.
6. **Review:** the clinician sees each finding with its clip, heatmap and "jump to video" link, then edits, confirms and signs. Every edit is logged.

Full details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/METHODOLOGY.md](docs/METHODOLOGY.md).

## Repository structure

```
FYP-ScopeTrace_w2083673/
├── notebooks/            # Colab notebooks, run in numbered order
│   └── 01_data_audit.ipynb
├── src/                  # Reusable Python modules (e.g. guideline_engine.py)
├── app/                  # Streamlit review app (from Feb 2027)
├── docs/                 # Architecture, methodology, installation
├── data/                 # NOT in Git: raw / interim / processed data
├── outputs/              # NOT in Git: models, figures, results
├── requirements.txt
├── ROADMAP.md
├── CONTRIBUTING.md
├── CITATION.cff
└── LICENSE
```

## Quick start

The project runs in **Google Colab** with data stored on Google Drive.

1. Open [`notebooks/01_data_audit.ipynb`](notebooks/01_data_audit.ipynb) in Colab (**File → Open notebook → GitHub**, paste this repository's URL).
2. Choose **Runtime → Change runtime type → CPU**.
3. **Runtime → Run all**, and allow Google Drive access.

Outputs are saved to `MyDrive/scopetrace/outputs/`. For local installation and full reproduction steps, see [docs/INSTALLATION.md](docs/INSTALLATION.md).

## Data

No patient data is stored in this repository. All datasets are public and downloaded by the notebooks.

| Dataset | Used for | Licence |
| --- | --- | --- |
| [REAL-Colon](https://figshare.com/articles/media/REAL-colon_dataset/22202866) (60 full procedures, 351,264 boxes) | External test set and data audit | CC BY 4.0 |
| [HyperKvasir](https://datasets.simula.no/hyper-kvasir/) (polyp masks, bowel-prep classes) | Detector and quality-model training | CC BY 4.0 |

Please cite the original dataset papers if you use them (see [docs/METHODOLOGY.md](docs/METHODOLOGY.md#references)).

## Documentation

| Document | Contents |
| --- | --- |
| [ROADMAP.md](ROADMAP.md) | Phases, milestones and progress |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Components, data flow, storage schema, technology stack |
| [docs/METHODOLOGY.md](docs/METHODOLOGY.md) | CRISP-DM stages, data audit, preprocessing, models, evaluation |
| [docs/INSTALLATION.md](docs/INSTALLATION.md) | Setup in Colab or locally, and how to reproduce every result |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to report issues and contribute code |

## Contributing

This is an individual assessed project, so contributions are limited until it is submitted in April 2027. Issues, suggestions and bug reports are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## Licence

Code is released under the [MIT License](LICENSE). Datasets keep their own licences (see [Data](#data)).

> The licence is subject to the University of Westminster's intellectual property regulations for student work. If those regulations require a different licence, this section will be updated.

## Citation

If you use this work, please cite it using [CITATION.cff](CITATION.cff) (GitHub's **"Cite this repository"** button).

## Acknowledgements

- Supervisor: Mr. Fouzul Hassan
- REAL-Colon dataset: Biffi et al., Cosmo Intelligent Medical Devices
- HyperKvasir dataset: Borgli et al., Simula Research Laboratory
