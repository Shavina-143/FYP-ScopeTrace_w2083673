"""
Deterministic post-polypectomy surveillance interval engine.

Scope and intent
----------------
This is a *rules engine*, not a learned model. Guideline intervals are a
deterministic function of their inputs, so fitting a classifier to labels derived
from the same inputs would be circular. The research question this supports is
how often *video-derived* inputs (specifically the unique-lesion count) produce a
different interval from the one the ground-truth inputs would produce.

Guidelines are expressed as data (`GUIDELINES`), so a new guideline is a new dict
entry, not new code. Each guideline declares the clauses it implements and the
clauses it cannot evaluate on a given dataset.

Implemented subsets
-------------------
ESGE 2020  Hassan et al., Endoscopy 2020.      doi:10.1055/a-1185-3109
BSG 2020   Rutter et al., Gut 2020.            doi:10.1136/gutjnl-2019-319858

Both are implemented as the two-tier "high risk vs return to routine screening"
decision that their algorithms reduce to for an index colonoscopy with complete
en-bloc resection and adequate bowel preparation. Clauses outside that reduction
are listed in `UNSUPPORTED_CLAUSES` and are NOT silently defaulted.

Intervals are returned in months so that "longer" and "shorter" are orderable;
120 months encodes "no surveillance / return to routine screening", which is not
literally a 10-year colonoscopy under BSG but orders correctly against 36 months.

Author: prepared for the REAL-Colon feasibility audit.
"""

from dataclasses import dataclass, field
from typing import Optional, Sequence

NO_SURVEILLANCE_MONTHS = 120
HIGH_RISK_MONTHS = 36
EARLY_REPEAT_MONTHS = 6


@dataclass(frozen=True)
class Lesion:
    """One resected lesion as REAL-Colon records it.

    Fields set to None are *unknown for this dataset*, not negative. A guideline
    clause that needs an unknown field is reported as unevaluable rather than
    being treated as absent.
    """
    lesion_id: str
    size_mm: float
    histology_class: str                      # AD | HP | SSL | TSA | NO POLYP | OTHER
    site: Optional[str] = None
    high_grade_dysplasia: Optional[bool] = None
    villous: Optional[bool] = None
    piecemeal: Optional[bool] = None
    resection_complete: Optional[bool] = None


@dataclass(frozen=True)
class Patient:
    patient_id: str
    lesions: Sequence[Lesion] = field(default_factory=tuple)
    age: Optional[int] = None
    bbps: Optional[float] = None              # Boston Bowel Prep Scale, 0-9
    family_history: Optional[bool] = None
    complete_to_caecum: Optional[bool] = None


# --------------------------------------------------------------------------
# Guideline configuration. Swap or extend by editing this dict only.
# --------------------------------------------------------------------------
GUIDELINES = {
    "ESGE_2020": {
        "citation": "Hassan C, et al. Endoscopy 2020;52:687-700. doi:10.1055/a-1185-3109",
        # Histologies counted toward the adenoma / serrated tallies
        "adenoma_classes": ("AD",),
        "serrated_classes": ("SSL", "TSA"),
        # A hyperplastic polyp counts as a serrated lesion only at/above this size.
        # Set to None to never count hyperplastic polyps.
        "hyperplastic_class": "HP",
        "hyperplastic_counts_if_size_mm_gte": 10,
        # High-risk triggers
        "advanced_size_mm": 10,               # adenoma or serrated lesion >= this
        "min_adenomas_for_high_risk": 5,      # ">= 5 adenomas"
        "high_grade_dysplasia_is_advanced": True,
        "villous_is_advanced": True,
        "serrated_dysplasia_is_advanced": True,
        # Piecemeal resection of a large lesion -> early repeat
        "piecemeal_early_repeat_size_mm": 20,
        "high_risk_months": HIGH_RISK_MONTHS,
        "low_risk_months": NO_SURVEILLANCE_MONTHS,
        "low_risk_label": "return to screening (10y)",
        "high_risk_label": "surveillance at 3y",
    },
    "BSG_2020": {
        "citation": "Rutter MD, et al. Gut 2020;69:201-223. doi:10.1136/gutjnl-2019-319858",
        "adenoma_classes": ("AD",),
        "serrated_classes": ("SSL", "TSA"),
        "hyperplastic_class": "HP",
        "hyperplastic_counts_if_size_mm_gte": 10,
        "advanced_size_mm": 10,
        # BSG high risk = (>=2 premalignant incl. >=1 advanced) OR (>=5 premalignant)
        "min_premalignant_with_advanced": 2,
        "min_premalignant_for_high_risk": 5,
        "high_grade_dysplasia_is_advanced": True,
        "villous_is_advanced": False,         # BSG defines advanced by size/HGD
        "serrated_dysplasia_is_advanced": True,
        "piecemeal_early_repeat_size_mm": None,
        "high_risk_months": HIGH_RISK_MONTHS,
        "low_risk_months": NO_SURVEILLANCE_MONTHS,
        "low_risk_label": "no surveillance / routine screening",
        "high_risk_label": "one-off colonoscopy at 3y",
    },
}


UNSUPPORTED_CLAUSES = {
    "high_grade_dysplasia": (
        "Dysplasia grade is not recorded as a separate field. histology_extended "
        "names low-grade dysplasia for some adenomas and is silent otherwise; no "
        "lesion is recorded as high grade. The HGD clause can never fire."),
    "villous_histology": (
        "Villous or tubulovillous architecture is not recorded. The villous clause "
        "of ESGE 2020 can never fire."),
    "piecemeal_resection": (
        "En-bloc versus piecemeal resection is not recorded, so the ESGE 3-6 month "
        "early-repeat clause for piecemeal resection of lesions >=20 mm cannot be "
        "evaluated. REAL-Colon contains no lesion >=20 mm in any case."),
    "resection_completeness": (
        "Completeness of resection is not recorded; both guidelines presuppose it."),
    "family_history": (
        "Family history and genetic syndrome status are not recorded, so the "
        "hereditary-risk pathways cannot be entered."),
    "index_vs_surveillance": (
        "Whether the recording is an index or a surveillance colonoscopy is not "
        "recorded, nor is any prior surveillance history. Both guidelines branch on "
        "this; all patients are treated here as index examinations."),
    "caecal_intubation": (
        "Completeness of the examination to the caecum is not recorded. An "
        "incomplete examination mandates early repeat under both guidelines."),
    "lesions_left_in_situ": (
        "Only resected lesions carry metadata. A lesion seen and not removed would "
        "have bounding boxes but no histology, and would not be countable."),
    "prior_crc_resection": (
        "The post-CRC-resection surveillance pathway is a different algorithm and "
        "no patient is flagged as such."),
    "serrated_dysplasia": (
        "Dysplasia status of serrated lesions is recorded for one SSL only "
        "('sessile serrated lesion without dysplasia') and is unknown for the rest."),
}

PARTIALLY_SUPPORTED_CLAUSES = {
    "age": "video_info.csv records age (40-83), so age-based stopping rules are evaluable.",
    "bowel_preparation": (
        "video_info.csv records BBPS (6-9). No examination is inadequate (<6), so the "
        "inadequate-prep early-repeat clause is evaluable but never fires."),
    "lesion_site": (
        "lesion_info.csv records anatomical site, so a rectosigmoid-hyperplastic "
        "exclusion is evaluable (site strings need normalising: 'cecum'/'caecum' and "
        "'trasnverse'/'transverse' both appear)."),
}


def _is_premalignant(les: Lesion, cfg: dict) -> bool:
    if les.histology_class in cfg["adenoma_classes"]:
        return True
    if les.histology_class in cfg["serrated_classes"]:
        return True
    hp = cfg.get("hyperplastic_class")
    thr = cfg.get("hyperplastic_counts_if_size_mm_gte")
    if hp and thr is not None and les.histology_class == hp and les.size_mm >= thr:
        return True
    return False


def _is_advanced(les: Lesion, cfg: dict) -> bool:
    """Advanced = size at/above threshold, or an advanced histological feature."""
    if not _is_premalignant(les, cfg):
        return False
    if les.size_mm >= cfg["advanced_size_mm"]:
        return True
    if cfg.get("high_grade_dysplasia_is_advanced") and les.high_grade_dysplasia:
        return True
    if cfg.get("villous_is_advanced") and les.villous:
        return True
    return False


def assign_interval(patient: Patient, guideline: str = "ESGE_2020") -> dict:
    """Return the surveillance interval for one patient under one guideline.

    Returns a dict with `months`, `label`, `risk`, the counts the decision used,
    and `fired` — the list of clauses that triggered, so every assignment is
    auditable back to a rule.
    """
    cfg = GUIDELINES[guideline]
    lesions = list(patient.lesions)

    premalignant = [l for l in lesions if _is_premalignant(l, cfg)]
    adenomas = [l for l in lesions if l.histology_class in cfg["adenoma_classes"]]
    advanced = [l for l in premalignant if _is_advanced(l, cfg)]

    fired = []

    # Early-repeat clauses take precedence where evaluable.
    pm_thr = cfg.get("piecemeal_early_repeat_size_mm")
    if pm_thr is not None:
        for l in lesions:
            if l.piecemeal and l.size_mm >= pm_thr:
                fired.append(f"piecemeal resection of lesion >={pm_thr} mm")
                return {"months": EARLY_REPEAT_MONTHS, "label": "early repeat 3-6 months",
                        "risk": "early_repeat", "guideline": guideline,
                        "n_lesions": len(lesions), "n_premalignant": len(premalignant),
                        "n_adenomas": len(adenomas), "n_advanced": len(advanced),
                        "fired": fired}

    # High-risk clauses
    if "min_adenomas_for_high_risk" in cfg and len(adenomas) >= cfg["min_adenomas_for_high_risk"]:
        fired.append(f">={cfg['min_adenomas_for_high_risk']} adenomas")
    if "min_premalignant_for_high_risk" in cfg and len(premalignant) >= cfg["min_premalignant_for_high_risk"]:
        fired.append(f">={cfg['min_premalignant_for_high_risk']} premalignant polyps")
    if "min_premalignant_with_advanced" in cfg:
        if len(premalignant) >= cfg["min_premalignant_with_advanced"] and len(advanced) >= 1:
            fired.append(f">={cfg['min_premalignant_with_advanced']} premalignant incl. >=1 advanced")
    else:
        # ESGE: a single advanced lesion is sufficient
        if len(advanced) >= 1:
            fired.append("advanced adenoma or serrated lesion present")

    if fired:
        return {"months": cfg["high_risk_months"], "label": cfg["high_risk_label"],
                "risk": "high", "guideline": guideline,
                "n_lesions": len(lesions), "n_premalignant": len(premalignant),
                "n_adenomas": len(adenomas), "n_advanced": len(advanced), "fired": fired}

    return {"months": cfg["low_risk_months"], "label": cfg["low_risk_label"],
            "risk": "low", "guideline": guideline,
            "n_lesions": len(lesions), "n_premalignant": len(premalignant),
            "n_adenomas": len(adenomas), "n_advanced": len(advanced), "fired": []}


def triage_error(true_months: int, pred_months: int) -> str:
    """Classify a predicted interval against the guideline-correct interval.

    under  = predicted interval LONGER than correct  -> patient seen too late
    over   = predicted interval SHORTER than correct -> avoidable visit
    """
    if pred_months == true_months:
        return "correct"
    return "under" if pred_months > true_months else "over"
