"""
schema_mapper.py
Stage 4 — Map normalized parameters to the expanded BloodMarkers schema.

Produces a BloodMarkers-compatible dict (36 fields: 21 CBC + 12 Metabolic + 3 Thyroid)
that can be passed directly to the /predict endpoint and auto-fill the frontend form.
"""
from label_generator import NORMAL_RANGES, UNITS_MAP


# The 36 BloodMarkers fields
BLOOD_MARKERS_FIELDS = [
    # CBC (21)
    "WBC_Count", "Lymphocyte_Percent", "Monocyte_Percent", "Neutrophil_Percent",
    "Eosinophil_Percent", "Basophil_Percent", "Lymphocyte_Count", "Monocyte_Count",
    "Neutrophil_Count", "Eosinophil_Count", "Basophil_Count", "RBC_Count",
    "Hemoglobin", "Hematocrit", "Mean_Cell_Volume", "Mean_Cell_Hgb_Conc",
    "Mean_Cell_Hemoglobin", "RBC_Distribution_Width", "Platelet_Count",
    "Mean_Platelet_Volume", "Nucleated_RBC",
    # Metabolic (12)
    "Glucose", "Calcium", "BUN", "Creatinine", "AST", "ALT", "ALP",
    "Sodium", "Potassium", "Chloride", "Uric_Acid", "HbA1c",
    # Thyroid (3)
    "TSH", "Free_T3", "Free_T4",
]

FIELD_DISPLAY_NAMES = {
    "WBC_Count": "WBC Count", "Lymphocyte_Percent": "Lymphocyte %",
    "Monocyte_Percent": "Monocyte %", "Neutrophil_Percent": "Neutrophil %",
    "Eosinophil_Percent": "Eosinophil %", "Basophil_Percent": "Basophil %",
    "Lymphocyte_Count": "Lymphocyte Count", "Monocyte_Count": "Monocyte Count",
    "Neutrophil_Count": "Neutrophil Count", "Eosinophil_Count": "Eosinophil Count",
    "Basophil_Count": "Basophil Count", "RBC_Count": "RBC Count",
    "Hemoglobin": "Hemoglobin", "Hematocrit": "Hematocrit",
    "Mean_Cell_Volume": "Mean Cell Volume (MCV)",
    "Mean_Cell_Hgb_Conc": "Mean Cell Hgb Conc (MCHC)",
    "Mean_Cell_Hemoglobin": "Mean Cell Hemoglobin (MCH)",
    "RBC_Distribution_Width": "RBC Distribution Width (RDW)",
    "Platelet_Count": "Platelet Count",
    "Mean_Platelet_Volume": "Mean Platelet Volume (MPV)",
    "Nucleated_RBC": "Nucleated RBC",
    # Metabolic
    "Glucose": "Glucose (Fasting)", "Calcium": "Calcium",
    "BUN": "Blood Urea Nitrogen", "Creatinine": "Creatinine",
    "AST": "AST (SGOT)", "ALT": "ALT (SGPT)", "ALP": "Alkaline Phosphatase",
    "Sodium": "Sodium", "Potassium": "Potassium", "Chloride": "Chloride",
    "Uric_Acid": "Uric Acid", "HbA1c": "HbA1c",
    # Thyroid
    "TSH": "TSH", "Free_T3": "Free T3", "Free_T4": "Free T4",
}


# ── Sanity bounds (biologically plausible hard limits) ─────────────────────
# Values outside these ranges indicate a conversion error.
# Tuple: (absolute_min, absolute_max) in the schema's expected unit.
SANITY_BOUNDS = {
    # CBC
    "WBC_Count":              (0.1,   500.0),  # 10^3/uL
    "Lymphocyte_Percent":     (0.0,   100.0),  # %
    "Monocyte_Percent":       (0.0,   100.0),  # %
    "Neutrophil_Percent":     (0.0,   100.0),  # %
    "Eosinophil_Percent":     (0.0,   100.0),  # %
    "Basophil_Percent":       (0.0,   100.0),  # %
    "Lymphocyte_Count":       (0.0,   50.0),   # 10^3/uL
    "Monocyte_Count":         (0.0,   20.0),   # 10^3/uL
    "Neutrophil_Count":       (0.0,   200.0),  # 10^3/uL
    "Eosinophil_Count":       (0.0,   20.0),   # 10^3/uL
    "Basophil_Count":         (0.0,   5.0),    # 10^3/uL
    "RBC_Count":              (0.5,   15.0),   # 10^6/uL
    "Hemoglobin":             (1.0,   25.0),   # g/dL
    "Hematocrit":             (3.0,   70.0),   # %
    "Mean_Cell_Volume":       (40.0,  140.0),  # fL
    "Mean_Cell_Hgb_Conc":    (20.0,  45.0),   # g/dL
    "Mean_Cell_Hemoglobin":  (10.0,  50.0),   # pg
    "RBC_Distribution_Width": (5.0,   30.0),   # %
    "Platelet_Count":         (1.0,   3000.0), # 10^3/uL
    "Mean_Platelet_Volume":   (1.0,   20.0),   # fL
    "Nucleated_RBC":          (0.0,   100.0),  # /100 WBC
    # Metabolic
    "Glucose":                (20.0,  800.0),  # mg/dL
    "Calcium":                (3.0,   20.0),   # mg/dL
    "BUN":                    (1.0,   300.0),  # mg/dL
    "Creatinine":             (0.1,   30.0),   # mg/dL
    "AST":                    (1.0,   5000.0), # U/L
    "ALT":                    (1.0,   5000.0), # U/L
    "ALP":                    (1.0,   5000.0), # U/L
    "Sodium":                 (100.0, 180.0),  # mEq/L
    "Potassium":              (1.0,   10.0),   # mEq/L
    "Chloride":               (70.0,  140.0),  # mEq/L
    "Uric_Acid":              (0.5,   20.0),   # mg/dL
    "HbA1c":                  (2.0,   20.0),   # %
    # Thyroid
    "TSH":                    (0.001, 200.0),  # uIU/mL
    "Free_T3":                (0.5,   30.0),   # pg/mL
    "Free_T4":                (0.05,  10.0),   # ng/dL
}


# ── Unit normalization — exact-match lookup ────────────────────────────────
# After cleaning (lowercase + unicode fixes + space removal), the unit string
# is looked up in this table. Exact match only — no substring matching.
# Longer / more specific keys must be listed before shorter overlapping ones.
_UNIT_EXACT_MAP = {
    # ── Thousands per microliter ───────────────────────────────────────────
    "10^3/ul":    "10^3/ul",
    "10^3/µl":    "10^3/ul",
    "10³/ul":     "10^3/ul",
    "10³/µl":     "10^3/ul",
    "x10^3/ul":   "10^3/ul",
    "x10³/ul":    "10^3/ul",
    "thous/ul":   "10^3/ul",
    "thous/µl":   "10^3/ul",
    "thous/mcl":  "10^3/ul",
    "k/ul":       "10^3/ul",
    "k/µl":       "10^3/ul",
    "10^9/l":     "10^3/ul",   # 10^9/L == 10^3/µL numerically
    "10⁹/l":      "10^3/ul",
    # ── Millions per microliter ────────────────────────────────────────────
    "10^6/ul":    "10^6/ul",
    "10^6/µl":    "10^6/ul",
    "10⁶/ul":     "10^6/ul",
    "10⁶/µl":     "10^6/ul",
    "x10^6/ul":   "10^6/ul",
    "mill/ul":    "10^6/ul",
    "mill/µl":    "10^6/ul",
    "m/ul":       "10^6/ul",
    "m/µl":       "10^6/ul",
    "10^12/l":    "10^6/ul",   # 10^12/L == 10^6/µL numerically
    "10¹²/l":     "10^6/ul",
    # ── Absolute counts per cmm / mm³ (need ÷1000 for cells, ÷1e6 for RBC) ─
    "/cmm":       "/cmm",
    "/mm3":       "/cmm",
    "/mm^3":      "/cmm",
    "cumm":       "/cmm",
    # ── Grams per decilitre ────────────────────────────────────────────────
    "g/dl":       "g/dl",
    "gm/dl":      "g/dl",
    "g/100ml":    "g/dl",
    "gm/100ml":   "g/dl",
    "gperdl":     "g/dl",
    # ── Grams per litre (needs ÷10) ───────────────────────────────────────
    "g/l":        "g/l",
    "gm/l":       "g/l",
    # ── Milligrams per decilitre ───────────────────────────────────────────
    "mg/dl":      "mg/dl",
    "mgperdl":    "mg/dl",
    # ── Milligrams per litre (needs ÷10) ──────────────────────────────────
    "mg/l":       "mg/l",
    # ── Millimoles per litre ───────────────────────────────────────────────
    "mmol/l":     "mmol/l",
    "mmol/dl":    "mmol/dl",
    # ── Micromoles per litre ───────────────────────────────────────────────
    "umol/l":     "umol/l",
    "µmol/l":     "umol/l",
    "mcmol/l":    "umol/l",
    "µmol/dl":    "umol/dl",
    # ── Nanomoles per litre ────────────────────────────────────────────────
    "nmol/l":     "nmol/l",
    # ── Picomoles per litre ────────────────────────────────────────────────
    "pmol/l":     "pmol/l",
    # ── mEq per litre ─────────────────────────────────────────────────────
    "meq/l":      "meq/l",
    "mmeq/l":     "meq/l",
    # ── IU for thyroid hormones ────────────────────────────────────────────
    "uiu/ml":     "uiu/ml",
    "µiu/ml":     "uiu/ml",
    "miu/ml":     "uiu/ml",    # mIU/mL ≡ µIU/mL
    "miu/l":      "uiu/ml",    # mIU/L  ≡ µIU/mL
    "mu/l":       "uiu/ml",
    "iu/l":       "uiu/ml",
    # ── Picograms per mL ──────────────────────────────────────────────────
    "pg/ml":      "pg/ml",
    # ── Nanograms per mL / dL ─────────────────────────────────────────────
    "ng/ml":      "ng/ml",
    "ng/dl":      "ng/dl",
    # ── Micrograms per dL ─────────────────────────────────────────────────
    "ug/dl":      "ug/dl",
    "µg/dl":      "ug/dl",
    "mcg/dl":     "ug/dl",
    # ── Units per litre (enzymes) ─────────────────────────────────────────
    "u/l":        "u/l",
    "iu/ml":      "u/l",
    "units/l":    "u/l",
    "kat/l":      "u/l",
    # ── Femtolitres ───────────────────────────────────────────────────────
    "fl":         "fl",
    "femtoliter": "fl",
    "femtolitre": "fl",
    # ── Picograms (standalone, for MCH) ───────────────────────────────────
    "pg":         "pg",
    # ── Percent ───────────────────────────────────────────────────────────
    "%":          "%",
    "percent":    "%",
    # ── Per 100 WBC (nRBC) ────────────────────────────────────────────────
    "/100wbc":    "/100wbc",
    "/100rbc":    "/100wbc",
}


def _normalize_unit(unit: str) -> str:
    """
    Normalize a raw unit string to a canonical lowercase form using EXACT matching.

    Steps:
      1. Lowercase + strip whitespace
      2. Replace unicode variants (µ→u, superscripts, ×)
      3. Remove internal spaces
      4. Look up in _UNIT_EXACT_MAP (exact key match)
      5. If not found, return the cleaned string as-is

    Using exact matching avoids false substring matches like
    'g/l' matching inside 'g/dl', which caused g/dL values to
    be divided by 10 incorrectly.
    """
    if not unit:
        return ""

    u = unit.lower().strip()

    # Unicode / typography normalizations
    u = u.replace("µ", "u")
    u = u.replace("³", "^3")
    u = u.replace("²", "^2")
    u = u.replace("⁶", "^6")
    u = u.replace("⁹", "^9")
    u = u.replace("¹²", "^12")
    u = u.replace("×", "x")
    u = u.replace("·", ".")
    u = u.replace(" ", "")   # collapse all spaces

    # Exact lookup
    return _UNIT_EXACT_MAP.get(u, u)




# ── Unit conversion factors ────────────────────────────────────────────────
# Keys MUST be normalized unit strings (output of _normalize_unit).
# Maps (schema_field, normalized_unit_pattern) → conversion function.
UNIT_CONVERSIONS = {
    # ── Glucose ────────────────────────────────────────────────────────────
    "Glucose": {
        "mmol/l": lambda v: round(v * 18.0182, 2),  # mmol/L → mg/dL
        "mg/l":   lambda v: round(v / 10.0, 2),     # mg/L → mg/dL
    },
    # ── Creatinine ─────────────────────────────────────────────────────────
    "Creatinine": {
        "umol/l": lambda v: round(v / 88.4, 2),     # µmol/L → mg/dL
        "mg/l":   lambda v: round(v / 10.0, 2),     # mg/L → mg/dL
    },
    # ── BUN ────────────────────────────────────────────────────────────────
    "BUN": {
        "mmol/l": lambda v: round(v * 2.8,  2),     # mmol/L urea nitrogen → mg/dL
        "mg/l":   lambda v: round(v / 10.0, 2),     # mg/L → mg/dL
        # Some labs report BUN as "urea" in mmol/L — divide by 2.14 after converting mmol to mg
        # Handled by checking if value is unreasonably large in sanity check
    },
    # ── Calcium ────────────────────────────────────────────────────────────
    "Calcium": {
        "mmol/l": lambda v: round(v * 4.0,  2),     # mmol/L → mg/dL
    },
    # ── Hemoglobin ─────────────────────────────────────────────────────────
    "Hemoglobin": {
        "g/l":    lambda v: round(v / 10.0,    2),  # g/L → g/dL
        "mmol/l": lambda v: round(v * 1.61185, 2),  # mmol/L → g/dL
    },
    # ── WBC Count ──────────────────────────────────────────────────────────
    # 10^9/L and 10^3/uL are the same scale — no math needed (alias handles it)
    # /cmm and /mm3 are absolute counts, need ÷1000
    "WBC_Count": {
        "10^3/ul": lambda v: v,                     # already correct (alias matched)
        "/cmm":    lambda v: round(v / 1000.0, 3),  # absolute → 10^3/uL
        "/mm3":    lambda v: round(v / 1000.0, 3),
        "10^9/l":  lambda v: v,                     # equivalent
    },
    # ── RBC Count ──────────────────────────────────────────────────────────
    "RBC_Count": {
        "10^6/ul": lambda v: v,
        "10^12/l": lambda v: v,                     # equivalent
        "/cmm":    lambda v: round(v / 1_000_000.0, 3),
        "/mm3":    lambda v: round(v / 1_000_000.0, 3),
    },
    # ── Platelet Count ─────────────────────────────────────────────────────
    "Platelet_Count": {
        "10^3/ul": lambda v: v,
        "10^9/l":  lambda v: v,                     # equivalent
        "/cmm":    lambda v: round(v / 1000.0, 3),
        "/mm3":    lambda v: round(v / 1000.0, 3),
    },
    # ── Uric Acid ──────────────────────────────────────────────────────────
    "Uric_Acid": {
        "umol/l": lambda v: round(v / 59.48, 2),    # µmol/L → mg/dL
        "mg/l":   lambda v: round(v / 10.0,  2),    # mg/L → mg/dL
        "mmol/l": lambda v: round(v * 16.82, 2),    # mmol/L → mg/dL
    },
    # ── TSH ────────────────────────────────────────────────────────────────
    "TSH": {
        "uiu/ml": lambda v: v,                      # already correct (mIU/L alias → uiu/ml)
    },
    # ── Free T3 ────────────────────────────────────────────────────────────
    "Free_T3": {
        "pmol/l": lambda v: round(v / 1.536,  2),   # pmol/L → pg/mL
        "ng/dl":  lambda v: round(v * 10,     2),   # ng/dL → pg/mL
        "ng/ml":  lambda v: round(v * 1000,   2),   # ng/mL → pg/mL
        "nmol/l": lambda v: round(v * 651,    2),   # nmol/L → pg/mL
    },
    # ── Free T4 ────────────────────────────────────────────────────────────
    "Free_T4": {
        "pmol/l": lambda v: round(v / 12.87,  2),   # pmol/L → ng/dL
        "ug/dl":  lambda v: round(v * 1000,   2),   # µg/dL → ng/dL
        "mcg/dl": lambda v: round(v * 1000,   2),
        "nmol/l": lambda v: round(v * 77.7,   2),   # nmol/L → ng/dL
    },
    # ── Sodium / Potassium / Chloride ──────────────────────────────────────
    # mmol/L and mEq/L are numerically equivalent for monovalent ions
    "Sodium":    {"mmol/l": lambda v: v},
    "Potassium": {"mmol/l": lambda v: v},
    "Chloride":  {"mmol/l": lambda v: v},
}


def _sanity_check(schema_field: str, value: float) -> float | None:
    """
    Verify a converted value falls within biologically plausible bounds.

    If the value is too large, attempt auto-correction by dividing by 10,
    then 100. If still out of range, discard it (return None) to avoid
    poisoning the health prediction with an impossible number.

    Prints a warning to the backend console whenever it fires, so PDFs
    triggering bad extractions can be identified.
    """
    if schema_field not in SANITY_BOUNDS:
        return value  # No bounds defined — pass through

    lo, hi = SANITY_BOUNDS[schema_field]

    if lo <= value <= hi:
        return value  # Already sane

    # Try dividing by 10 (e.g., g/L reported as g/dL)
    candidate = round(value / 10.0, 3)
    if lo <= candidate <= hi:
        print(f"[sanity_check] {schema_field}: {value} → {candidate} (÷10 auto-correct)")
        return candidate

    # Try dividing by 100
    candidate = round(value / 100.0, 3)
    if lo <= candidate <= hi:
        print(f"[sanity_check] {schema_field}: {value} → {candidate} (÷100 auto-correct)")
        return candidate

    # Try multiplying by 10 (e.g., value too small, wrong decimal)
    candidate = round(value * 10.0, 3)
    if lo <= candidate <= hi:
        print(f"[sanity_check] {schema_field}: {value} → {candidate} (×10 auto-correct)")
        return candidate

    # Irrecoverable — discard
    print(f"[sanity_check] {schema_field}: {value} is biologically impossible "
          f"(expected {lo}–{hi}). Discarding.")
    return None


def _detect_report_type(normalized_params: list) -> str:
    """Infer the type of panel from which fields were found."""
    found_schema = {p["schema_field"] for p in normalized_params if p.get("schema_field")}

    cbc_fields = {"WBC_Count", "Hemoglobin", "Hematocrit", "Platelet_Count", "RBC_Count"}
    metabolic_fields = {"Glucose", "Creatinine", "BUN", "Calcium", "AST", "ALT",
                        "Sodium", "Potassium", "HbA1c"}
    thyroid_fields = {"TSH", "Free_T3", "Free_T4"}

    has_cbc = bool(cbc_fields & found_schema)
    has_metabolic = bool(metabolic_fields & found_schema)
    has_thyroid = bool(thyroid_fields & found_schema)

    panels = []
    if has_cbc:       panels.append("CBC")
    if has_metabolic: panels.append("Metabolic Panel")
    if has_thyroid:   panels.append("Thyroid Panel")

    if len(panels) == 0: return "Unknown"
    if len(panels) == 1: return panels[0]
    return "Mixed (" + " + ".join(panels) + ")"


def _try_unit_conversion(schema_field: str, value: float, unit: str) -> float:
    """
    Try to convert value if unit doesn't match expected schema unit.
    Uses normalized unit strings for reliable pattern matching.
    """
    if not unit or schema_field not in UNIT_CONVERSIONS:
        return value

    norm_unit = _normalize_unit(unit)
    conversions = UNIT_CONVERSIONS[schema_field]

    # First try exact match on normalized unit
    if norm_unit in conversions:
        return conversions[norm_unit](value)

    # Then try substring match (catches partial aliases)
    for pattern, converter in conversions.items():
        if pattern in norm_unit:
            return converter(value)

    return value


def _dynamic_range_conversion(schema_field: str, value: float, report_unit: str,
                               report_lo: float, report_hi: float) -> float:
    """
    Scale value dynamically based on source and target reference ranges if units differ.
    Uses _normalize_unit() for both sides of the comparison.
    """
    if not report_unit or schema_field not in UNITS_MAP or schema_field not in NORMAL_RANGES:
        return value

    r_unit = _normalize_unit(report_unit)
    t_unit = _normalize_unit(UNITS_MAP[schema_field])

    # If units appear different and we have a valid source range
    if r_unit != t_unit and report_lo is not None and report_hi is not None:
        source_band = float(report_hi) - float(report_lo)
        if source_band > 0:
            target_lo, target_hi = NORMAL_RANGES[schema_field]
            target_band = target_hi - target_lo

            # Map value to target range, preserving exact biological placement (Z-score)
            mapped_val = target_lo + ((value - float(report_lo)) / source_band) * target_band
            return round(mapped_val, 2)

    return value


def map_to_schema(normalized_params: list) -> tuple:
    """
    Main entry point for Stage 4.
    Returns:
        (blood_markers_dict, unmapped_params, report_type, report_display_meta)
    
    Now returns EXACT raw values in blood_markers_dict, without automatic unit conversion.
    Unit conversions are deferred to the ML model preprocessing stage only.
    """
    blood_markers = {field: None for field in BLOOD_MARKERS_FIELDS}
    report_display_meta = {}
    unmapped = []

    for param in normalized_params:
        schema_field = param.get("schema_field")
        value = param.get("value")
        unit = param.get("unit", "") or ""

        if schema_field and schema_field in blood_markers:
            numeric_val = None
            if isinstance(value, (int, float)):
                numeric_val = float(value)
            elif value is not None:
                try:
                    cleaned = str(value).replace(',', '')
                    numeric_val = float(cleaned)
                except (TypeError, ValueError):
                    pass

            if numeric_val is not None:
                lower_bound = param.get("lower_bound")
                upper_bound = param.get("upper_bound")

                # Store raw data for UI / Status classification
                if schema_field not in report_display_meta:
                    report_display_meta[schema_field] = {
                        "display_value": numeric_val,
                        "unit":          unit,
                        "lo":            lower_bound,
                        "hi":            upper_bound,
                        "raw_range":     param.get("reference_range_raw"),
                    }

                # NO automatic unit conversion or sanity bounds dropping here anymore!
                # Values are kept raw exactly as printed.
                
                # We still populate blood_markers with the first valid numeric value found
                if blood_markers[schema_field] is None:
                    blood_markers[schema_field] = numeric_val
        else:
            unmapped.append(param)

    report_type = _detect_report_type(normalized_params)
    return blood_markers, unmapped, report_type, report_display_meta


def convert_for_ml(blood_markers: dict, report_ranges: dict) -> dict:
    """
    Silently convert raw values into the NHANES canonical units expected
    by the XGBoost model. This is purely internal and does not affect the UI.
    """
    ml_markers = blood_markers.copy()
    for col, raw_val in ml_markers.items():
        if raw_val is None:
            continue
            
        rr = (report_ranges or {}).get(col)
        unit = ""
        if rr:
            unit = rr.get('unit', "")
            
        # We only convert if the unit differs from the expected canonical unit
        # However, _try_unit_conversion checks if it exists in UNIT_CONVERSIONS
        converted_val = _try_unit_conversion(col, raw_val, unit)
        
        # Absolute count edge cases (like Platelets > 5000 with missing unit)
        if converted_val == raw_val:
            if col == "Platelet_Count" and converted_val > 5000:
                converted_val = round(converted_val / 1000.0, 2)
            elif col == "WBC_Count" and converted_val > 500:
                converted_val = round(converted_val / 1000.0, 3)
            elif col == "RBC_Count" and converted_val > 1000:
                converted_val = round(converted_val / 1_000_000.0 if converted_val > 1_000_000 else converted_val / 1000.0, 3)
            elif col == "Hemoglobin" and converted_val > 50:
                converted_val = round(converted_val / 10.0, 2)
                
        ml_markers[col] = converted_val
        
    return ml_markers
