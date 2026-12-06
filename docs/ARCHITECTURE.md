# Technical architecture

ScopeTrace has two halves: an **offline processing pipeline** that turns a recorded colonoscopy into findings, and a **review app** where a clinician checks, edits and signs the report. Nothing leaves the machine: no cloud API receives patient data.

## System overview

```mermaid
flowchart TB
    subgraph P[Processing pipeline · Google Colab / local GPU]
        direction LR
        V[Video frames] --> S[Sampler]
        S --> DET[Polyp detector]
        S --> Q[Quality model]
        DET --> G[B1 grouping]
        G --> T[Triage]
        Q --> T
        T --> R[Report drafter]
        LLM[Local LLM<br/>Qwen] -.summary only.-> R
    end
    subgraph A[Review app · laptop, CPU]
        direction LR
        UI[Streamlit review screen] <--> DB[(SQLite<br/>findings · edits · sign-off)]
    end
    R --> DB
    DB --> OUT[Signed report<br/>PDF / JSON]
```

## Components

| Component | Input | Output | Technology |
| --- | --- | --- | --- |
| **Sampler** | Raw REAL-Colon frames (1920×1080, 25–60 fps) | About 2 frames per second, border cropped, resized to 640 px, plus a mapping table back to the original frame | Python, OpenCV |
| **Polyp detector** | Sampled frame | Boxes with confidence scores | YOLO (Ultralytics) or UNet (masks converted to boxes) |
| **Quality model** | Sampled frame | Bowel-prep class (poor / good) and blur score | CNN classifier, Laplacian variance |
| **B1 grouping** | Detections over time | One clip per polyp | Rule: time gap below a threshold **and** box overlap (IoU) or centroid distance |
| **Triage** | Clips and quality scores | 🟢 confident · 🟡 check · 🔴 possible miss, per finding and per segment | Rules with thresholds tuned on development videos |
| **Explainability** | Detector and key frame | Grad-CAM heatmap, confidence score, clip, timestamp | pytorch-grad-cam |
| **Report drafter** | Findings and quality fields | Structured report (JSON) + plain-language summary | Python; local Qwen model writes **only** from structured fields |
| **Review app** | Report and clips | Edited, confirmed and signed report | Streamlit |
| **Store** | All of the above | Findings, edit log, sign-off, model versions | SQLite (append-only edit log) |

## Triage rules (initial design)

| Level | Finding-level rule | Segment-level rule |
| --- | --- | --- |
| 🟢 Confident | High detector confidence **and** good frame quality | — |
| 🟡 Check | Low confidence **or** poor frame quality | Poor bowel prep or heavy blur |
| 🔴 Possible miss | Very short or flickering detection | Poor-quality segment with **no** detection |

Thresholds are set on development videos only and frozen before testing.

## Report data model

```mermaid
erDiagram
    PROCEDURE ||--o{ FINDING : has
    PROCEDURE ||--o{ QUALITY_SEGMENT : has
    PROCEDURE ||--o{ EDIT_EVENT : logs
    FINDING ||--o{ EVIDENCE_FRAME : "supported by"
    PROCEDURE {
        string procedure_id
        int bbps_suggested
        float withdrawal_time_min
        bool caecum_reached
        string model_version
        string status
        string signed_by
        datetime signed_at
    }
    FINDING {
        string finding_id
        string location
        float size_mm
        string shape
        string triage_level
        float confidence
        int first_frame
        int last_frame
        string histology
        string clinician_decision
    }
    EVIDENCE_FRAME {
        int frame_index
        float timestamp_s
        string thumbnail_path
        string heatmap_path
    }
    QUALITY_SEGMENT {
        int start_frame
        int end_frame
        string issue
        string triage_level
    }
    EDIT_EVENT {
        datetime at
        string actor
        string field
        string old_value
        string new_value
    }
```

The edit log is **append-only**: edits add new rows and never overwrite earlier ones, so any report can be traced back to what the AI suggested and what the clinician changed.

## Design decisions

| Decision | Reason |
| --- | --- |
| Local LLM, no cloud API | Sri Lanka's Personal Data Protection Act (2022) treats health data as sensitive |
| LLM writes only from structured fields | Prevents invented findings; every sentence traces to a field |
| Train on HyperKvasir, test on REAL-Colon | Test data comes from different hospitals than training data |
| B1 grouping kept, B0 as baseline | The data audit showed naive grouping inflates polyp counts about 1.8× |
| Follow-up interval left to the clinician | The data audit showed almost no signal for interval prediction |
| Training in Colab, review app on a laptop | Free GPU for training; the app runs on standard hospital hardware |

## Technology stack

| Layer | Tools |
| --- | --- |
| Language | Python 3.11 |
| Data | pandas, NumPy, lxml, pyarrow |
| Vision | OpenCV, PyTorch, Ultralytics YOLO, pytorch-grad-cam |
| Language model | Qwen (local, quantised) via Hugging Face Transformers |
| App | Streamlit, SQLite |
| Environment | Google Colab + Google Drive; optional local GPU |
| Quality | pytest, Git, GitHub |
