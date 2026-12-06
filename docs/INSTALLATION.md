# Installation and reproducibility

ScopeTrace is built to run in **Google Colab**, with data on **Google Drive**. A local setup is also supported.

## Option A — Google Colab (recommended)

**You need:** a Google account and about 6 GB free on Google Drive (more if you process all 60 videos).

1. Open Colab → **File → Open notebook → GitHub** → paste `https://github.com/Shavina-143/FYP-ScopeTrace_w2083673`.
2. Open `notebooks/01_data_audit.ipynb`.
3. **Runtime → Change runtime type**:
   - **CPU** for data audit and preprocessing (notebooks 01–05)
   - **T4 GPU** for training and inference (notebooks 06 onwards)
4. **Runtime → Run all**, and allow Google Drive access when asked.

Every notebook mounts Drive and creates this folder layout:

```
MyDrive/scopetrace/
├── data/raw/         # downloads (Figshare, HyperKvasir)
├── data/interim/     # parsed annotations
├── data/processed/   # sampled frames (one zip per video), YOLO datasets
├── src/              # shared modules
└── outputs/          # models, figures, results
```

### Colab tips
- Colab's own disk is wiped when a session ends. Notebooks save everything worth keeping to Drive.
- Steps skip work already saved, so after a disconnect just **Run all** again.
- Frames are stored as one zip per video, because Drive is slow with thousands of small files.

## Option B — Local machine

**You need:** Python 3.11, Git, and (for training) an NVIDIA GPU with CUDA.

```bash
git clone https://github.com/Shavina-143/FYP-ScopeTrace_w2083673.git
cd FYP-ScopeTrace_w2083673
python -m venv .venv
# Windows: .venv\Scripts\activate   ·   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -c "import torch; print(torch.cuda.is_available())"
jupyter lab
```

For a local run, set `ROOT` in the first cell of each notebook to a local folder instead of the Drive path, and skip the `drive.mount` line.

## Getting the data

No data is stored in this repository. The notebooks download it.

| Dataset | Downloaded by | Size |
| --- | --- | --- |
| REAL-Colon metadata and annotations | `01_data_audit` | About 72 MB |
| REAL-Colon frames | `02_frames`, one video at a time | About 15 GB per video archive (deleted after sampling; about 150 MB kept per video) |
| HyperKvasir labeled and segmented images | `03_hyperkvasir` | A few GB |

The full REAL-Colon dataset is about 945 GB, so never download it all at once.

## Reproducing the results

Run the notebooks in order. Each one reads only what earlier notebooks saved.

| Order | Notebook | Produces |
| --- | --- | --- |
| 1 | `01_data_audit` | Integrity checks, data profile, charts, `decisions.md` |
| 2 | `02_frames` | Sampled, cropped frames + frame-mapping table |
| 3 | `03_hyperkvasir` | YOLO polyp dataset |
| 4 | `04_quality` | Bowel-prep dataset, blur scores |
| 5 | `05_checks` | Visual checks, leakage check |
| 6+ | Modelling and evaluation | Added as the roadmap progresses |

### Reproducibility rules
- **Seeds:** `42` for Python, NumPy and PyTorch.
- **Splits:** frozen in `data/splits.json` with a date, before any test video is processed.
- **Thresholds and model versions:** frozen before the test run and logged with every result.
- **Versions:** pinned in `requirements.txt`. Record the Colab runtime version with each result.
- **Expected audit results:** 60 videos, 2,757,723 annotation files, 351,264 boxes, 132 lesions. If your numbers differ, check the downloads first.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `torch.cuda.is_available()` is `False` in Colab | Runtime → Change runtime type → T4 GPU |
| A column name error in `01_data_audit` section 3 | Compare the printed column names with the `pick(...)` keywords and edit them |
| Drive is full | Process fewer test videos, or delete `data/raw` frame archives (they are re-downloadable) |
| Session disconnected | Run all again; finished steps are skipped |
