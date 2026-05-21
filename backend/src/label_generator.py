import pandas as pd

BORDERLINE_PCT = 0.13  # within 13% of boundary = borderline

# ── Gender-specific ranges ─────────────────────────────────────────────────
GENDER_RANGES = {
    'Male': {
        'Hemoglobin': (13.5, 17.5),
        'Hematocrit': (38.8, 50.0),
        'RBC_Count':  (4.5,  5.9),
        'Creatinine': (0.7,  1.3),
        'Uric_Acid':  (3.4,  7.0),
    },
    'Female': {
        'Hemoglobin': (12.0, 15.5),
        'Hematocrit': (34.9, 44.5),
        'RBC_Count':  (4.0,  5.2),
        'Creatinine': (0.6,  1.1),
        'Uric_Acid':  (2.4,  6.0),
    },
}

# ── Age-adjusted range overrides ───────────────────────────────────────────
# Format: { marker: [(age_min, age_max, lo, hi), ...] }
AGE_ADJUSTED_RANGES = {
    'Glucose': [
        (0,  18, 70.0,  100.0),
        (18, 45, 70.0,  100.0),
        (45, 65, 70.0,  110.0),
        (65, 999, 70.0, 115.0),
    ],
    'Creatinine': [
        (0,  18, 0.3,  0.7),
        (18, 60, 0.6,  1.2),
        (60, 999, 0.6, 1.3),
    ],
    'BUN': [
        (0,  18, 5.0,  18.0),
        (18, 60, 7.0,  20.0),
        (60, 999, 8.0, 23.0),
    ],
    'TSH': [
        (0,  18, 0.7,  6.0),
        (18, 65, 0.4,  4.0),
        (65, 999, 0.4, 5.0),
    ],
    'ALP': [
        (0,  18, 100.0, 400.0),
        (18, 65, 44.0,  147.0),
        (65, 999, 44.0, 170.0),
    ],
    'HbA1c': [
        (0,  18, 4.0,  5.6),
        (18, 65, 4.0,  5.6),
        (65, 999, 4.0, 6.0),
    ],
}

# ── Base clinical normal ranges ────────────────────────────────────────────
UNIT_SPECIFIC_RANGES = {
    "WBC_Count": {
        "10³/µL": (4.5, 11.0),
        "10^3/ul": (4.5, 11.0),
        "/cmm": (4500, 11000),
        "/mm3": (4500, 11000),
        "10^9/l": (4.5, 11.0),
    },
    "Lymphocyte_Percent": {
        "%": (20.0, 40.0),
    },
    "Monocyte_Percent": {
        "%": (2.0, 8.0),
    },
    "Neutrophil_Percent": {
        "%": (50.0, 70.0),
    },
    "Eosinophil_Percent": {
        "%": (1.0, 4.0),
    },
    "Basophil_Percent": {
        "%": (0.0, 1.0),
    },
    "Lymphocyte_Count": {
        "10³/µL": (1.0, 4.8),
    },
    "Monocyte_Count": {
        "10³/µL": (0.2, 0.8),
    },
    "Neutrophil_Count": {
        "10³/µL": (1.8, 7.7),
    },
    "Eosinophil_Count": {
        "10³/µL": (0.0, 0.4),
    },
    "Basophil_Count": {
        "10³/µL": (0.0, 0.1),
    },
    "RBC_Count": {
        "M/µL": (4.0, 6.0),
        "10^6/ul": (4.0, 6.0),
        "10^12/l": (4.0, 6.0),
    },
    "Hemoglobin": {
        "g/dL": (11.5, 17.5),
        "g/l": (115, 175),
        "mmol/l": (7.14, 10.87),
    },
    "Hematocrit": {
        "%": (35.0, 52.0),
    },
    "Mean_Cell_Volume": {
        "fL": (80.0, 100.0),
    },
    "Mean_Cell_Hgb_Conc": {
        "g/dL": (32.0, 36.0),
    },
    "Mean_Cell_Hemoglobin": {
        "pg": (27.0, 33.0),
    },
    "RBC_Distribution_Width": {
        "%": (11.5, 14.5),
    },
    "Platelet_Count": {
        "10³/µL": (150.0, 400.0),
        "10^3/ul": (150, 400),
        "10^9/l": (150, 400),
        "/cmm": (150000, 400000),
        "/mm3": (150000, 400000),
    },
    "Mean_Platelet_Volume": {
        "fL": (7.5, 12.5),
    },
    "Nucleated_RBC": {
        "/100 WBC": (0.0, 0.5),
    },
    "Glucose": {
        "mg/dL": (70.0, 100.0),
        "mmol/l": (3.88, 5.55),
        "mg/l": (700, 1000),
    },
    "Calcium": {
        "mg/dL": (8.5, 10.5),
        "mmol/l": (2.12, 2.62),
    },
    "BUN": {
        "mg/dL": (7.0, 20.0),
        "mmol/l": (2.5, 7.14),
        "mg/l": (70.0, 200.0),
    },
    "Creatinine": {
        "mg/dL": (0.6, 1.2),
        "umol/l": (60.0, 120.0),
        "mg/l": (6.0, 12.0),
    },
    "AST": {
        "U/L": (10.0, 40.0),
    },
    "ALT": {
        "U/L": (7.0, 56.0),
    },
    "ALP": {
        "U/L": (44.0, 147.0),
    },
    "Sodium": {
        "mEq/L": (136.0, 145.0),
        "mmol/l": (136, 145),
    },
    "Potassium": {
        "mEq/L": (3.5, 5.0),
        "mmol/l": (3.5, 5.0),
    },
    "Chloride": {
        "mEq/L": (96.0, 106.0),
        "mmol/l": (96.0, 106.0),
    },
    "Uric_Acid": {
        "mg/dL": (3.4, 7.0),
        "umol/l": (170, 350),
        "mg/l": (34.0, 70.0),
        "mmol/l": (0.2, 0.42),
    },
    "HbA1c": {
        "%": (4.0, 5.6),
    },
    "TSH": {
        "mIU/L": (0.4, 4.0),
        "uiu/ml": (0.4, 4.0),
    },
    "Free_T3": {
        "pg/mL": (2.3, 4.1),
        "pmol/l": (3.54, 6.31),
        "ng/dl": (0.23, 0.41),
        "ng/ml": (0.0023, 0.0041),
        "nmol/l": (0.00354, 0.00631),
    },
    "Free_T4": {
        "ng/dL": (0.8, 1.8),
        "pmol/l": (10.0, 22.5),
        "ug/dl": (0.0008, 0.0018),
        "mcg/dl": (0.0008, 0.0018),
        "nmol/l": (0.01, 0.0225),
    },
}

NORMAL_RANGES = {
    # CBC Panel
    'WBC_Count':              (4.5,  11.0),
    'Lymphocyte_Percent':     (20.0, 40.0),
    'Monocyte_Percent':       (2.0,  8.0),
    'Neutrophil_Percent':     (50.0, 70.0),
    'Eosinophil_Percent':     (1.0,  4.0),
    'Basophil_Percent':       (0.0,  1.0),
    'Lymphocyte_Count':       (1.0,  4.8),
    'Monocyte_Count':         (0.2,  0.8),
    'Neutrophil_Count':       (1.8,  7.7),
    'Eosinophil_Count':       (0.0,  0.4),
    'Basophil_Count':         (0.0,  0.1),
    'RBC_Count':              (4.0,  6.0),
    'Hemoglobin':             (11.5, 17.5),
    'Hematocrit':             (35.0, 52.0),
    'Mean_Cell_Volume':       (80.0, 100.0),
    'Mean_Cell_Hgb_Conc':     (32.0, 36.0),
    'Mean_Cell_Hemoglobin':   (27.0, 33.0),
    'RBC_Distribution_Width': (11.5, 14.5),
    'Platelet_Count':         (150.0, 400.0),
    'Mean_Platelet_Volume':   (7.5,  12.5),
    'Nucleated_RBC':          (0.0,  0.5),

    # Metabolic Panel
    'Glucose':     (70.0,  100.0),
    'Calcium':     (8.5,   10.5),
    'BUN':         (7.0,   20.0),
    'Creatinine':  (0.6,   1.2),
    'AST':         (10.0,  40.0),
    'ALT':         (7.0,   56.0),
    'ALP':         (44.0,  147.0),
    'Sodium':      (136.0, 145.0),
    'Potassium':   (3.5,   5.0),
    'Chloride':    (96.0,  106.0),
    'Uric_Acid':   (3.4,   7.0),
    'HbA1c':       (4.0,   5.6),

    # Thyroid Panel
    'TSH':         (0.4,   4.0),
    'Free_T3':     (2.3,   4.1),
    'Free_T4':     (0.8,   1.8),
}

# ── Report-type weight profiles ────────────────────────────────────────────
# Weights determine how much each marker contributes to the overall health score
# based on what type of report is being analyzed.
_CBC_MARKERS = {
    'WBC_Count': 1.5, 'Lymphocyte_Percent': 1.0, 'Monocyte_Percent': 0.7,
    'Neutrophil_Percent': 1.0, 'Eosinophil_Percent': 0.6, 'Basophil_Percent': 0.5,
    'Lymphocyte_Count': 1.3, 'Monocyte_Count': 0.8, 'Neutrophil_Count': 1.3,
    'Eosinophil_Count': 0.7, 'Basophil_Count': 0.5, 'RBC_Count': 1.5,
    'Hemoglobin': 1.8, 'Hematocrit': 1.4, 'Mean_Cell_Volume': 1.2,
    'Mean_Cell_Hgb_Conc': 1.1, 'Mean_Cell_Hemoglobin': 1.1,
    'RBC_Distribution_Width': 1.2, 'Platelet_Count': 1.6,
    'Mean_Platelet_Volume': 0.9, 'Nucleated_RBC': 1.0,
}

_METABOLIC_MARKERS = {
    'Glucose': 1.8, 'Calcium': 1.4, 'BUN': 1.3, 'Creatinine': 1.7,
    'AST': 1.3, 'ALT': 1.3, 'ALP': 1.0, 'Sodium': 1.5, 'Potassium': 1.6,
    'Chloride': 1.0, 'Uric_Acid': 1.0, 'HbA1c': 1.8,
}

_THYROID_MARKERS = {
    'TSH': 2.0, 'Free_T3': 1.6, 'Free_T4': 1.6,
}

REPORT_WEIGHT_PROFILES = {
    "CBC": {
        **_CBC_MARKERS,
        # Metabolic/Thyroid get reduced weights in CBC context
        **{k: v * 0.35 for k, v in _METABOLIC_MARKERS.items()},
        **{k: v * 0.3 for k, v in _THYROID_MARKERS.items()},
    },
    "Metabolic Panel": {
        **_METABOLIC_MARKERS,
        # CBC gets reduced weights in metabolic context
        **{k: v * 0.4 for k, v in _CBC_MARKERS.items()},
        **{k: v * 0.4 for k, v in _THYROID_MARKERS.items()},
    },
    "Thyroid Panel": {
        **_THYROID_MARKERS,
        **{k: v * 0.3 for k, v in _CBC_MARKERS.items()},
        **{k: v * 0.35 for k, v in _METABOLIC_MARKERS.items()},
    },
    "Mixed": {
        # Balanced — all markers at their natural clinical weight
        **_CBC_MARKERS,
        **_METABOLIC_MARKERS,
        **_THYROID_MARKERS,
    },
}

# Default (fallback) = Mixed weights
MARKER_WEIGHTS = REPORT_WEIGHT_PROFILES["Mixed"]

UNITS_MAP = {
    'WBC_Count': '10³/µL', 'Lymphocyte_Percent': '%',
    'Monocyte_Percent': '%', 'Neutrophil_Percent': '%',
    'Eosinophil_Percent': '%', 'Basophil_Percent': '%',
    'Lymphocyte_Count': '10³/µL', 'Monocyte_Count': '10³/µL',
    'Neutrophil_Count': '10³/µL', 'Eosinophil_Count': '10³/µL',
    'Basophil_Count': '10³/µL', 'RBC_Count': 'M/µL',
    'Hemoglobin': 'g/dL', 'Hematocrit': '%',
    'Mean_Cell_Volume': 'fL', 'Mean_Cell_Hgb_Conc': 'g/dL',
    'Mean_Cell_Hemoglobin': 'pg', 'RBC_Distribution_Width': '%',
    'Platelet_Count': '10³/µL', 'Mean_Platelet_Volume': 'fL',
    'Nucleated_RBC': '/100 WBC',
    # Metabolic
    'Glucose': 'mg/dL', 'Calcium': 'mg/dL', 'BUN': 'mg/dL',
    'Creatinine': 'mg/dL', 'AST': 'U/L', 'ALT': 'U/L',
    'ALP': 'U/L', 'Sodium': 'mEq/L', 'Potassium': 'mEq/L',
    'Chloride': 'mEq/L', 'Uric_Acid': 'mg/dL', 'HbA1c': '%',
    # Thyroid
    'TSH': 'mIU/L', 'Free_T3': 'pg/mL', 'Free_T4': 'ng/dL',
}


def _get_range(marker: str, gender: str = 'Male', age: int = 30) -> tuple:
    """Return gender- and age-adjusted range if available, else default."""
    # Age-adjusted first (most specific)
    if marker in AGE_ADJUSTED_RANGES:
        for age_min, age_max, lo, hi in AGE_ADJUSTED_RANGES[marker]:
            if age_min <= age < age_max:
                return (lo, hi)

    # Gender-specific
    gender_specific = GENDER_RANGES.get(gender, {})
    if marker in gender_specific:
        return gender_specific[marker]

    return NORMAL_RANGES.get(marker, (0, 9999))


def _classify(val, lo, hi) -> str:
    """Classify value into Normal / Borderline_Low / Low / Borderline_High / High / Critical_Low / Critical_High."""
    if val is None:
        return 'Missing'

    # Handle one-sided ranges (common in lab reports like "< 5.0" or "> 60")
    if lo is None and hi is not None:
        if val > hi:
            if val > hi * 1.5: return 'Critical_High'
            return 'High'
        if val >= hi * (1 - BORDERLINE_PCT): return 'Borderline_High'
        return 'Normal'
    
    if hi is None and lo is not None:
        if val < lo:
            if val < lo * 0.5: return 'Critical_Low'
            return 'Low'
        if val <= lo * (1 + BORDERLINE_PCT): return 'Borderline_Low'
        return 'Normal'

    if lo is None and hi is None:
        return 'Normal'

    band = hi - lo
    if band == 0:
        return 'Normal' if val == lo else ('High' if val > lo else 'Low')

    # Critical thresholds: >2× beyond boundary
    critical_margin = band * 0.5
    if val < lo - critical_margin:
        return 'Critical_Low'
    if val > hi + critical_margin:
        return 'Critical_High'

    borderline_band = band * BORDERLINE_PCT
    if val < lo:
        return 'Low'
    elif val <= lo + borderline_band:
        return 'Borderline_Low'
    elif val > hi:
        return 'High'
    elif val >= hi - borderline_band:
        return 'Borderline_High'
    return 'Normal'


def _compute_z_deviation(val, lo, hi) -> float:
    """
    Compute continuous z-deviation score.
    Returns: float where:
      -1.0 to +1.0 = within normal range
      < -1.0 = below lower bound (magnitude indicates severity)
      > +1.0 = above upper bound (magnitude indicates severity)
      0.0 = at exact midpoint of range
    """
    if val is None:
        return 0.0

    # Handle one-sided ranges
    if lo is None and hi is not None:
        if val <= hi: return 0.0
        # Use 10% of hi as a pseudo-half-span for scaling
        return (val - hi) / (hi * 0.1)
    
    if hi is None and lo is not None:
        if val >= lo: return 0.0
        return (val - lo) / (lo * 0.1)
    
    if lo is None and hi is None:
        return 0.0

    midpoint = (lo + hi) / 2.0
    half_span = (hi - lo) / 2.0
    if half_span == 0:
        return 0.0
    return (val - midpoint) / half_span


def _compute_severity(z_deviation: float) -> float:
    """
    Convert z-deviation to severity score (0 = normal, >0 = abnormal).
    Severity = max(0, |z| - 1.0)
    """
    return max(0.0, abs(z_deviation) - 1.0)


def get_weights_for_report_type(report_type: str) -> dict:
    """Get the appropriate weight profile for the detected report type."""
    # Handle mixed report type strings like "Mixed (CBC + Metabolic Panel)"
    if report_type.startswith("Mixed"):
        return REPORT_WEIGHT_PROFILES["Mixed"]
    return REPORT_WEIGHT_PROFILES.get(report_type, REPORT_WEIGHT_PROFILES["Mixed"])


def generate_labels(df: pd.DataFrame, threshold: float = 2.5) -> pd.DataFrame:
    """Generate health labels for training data using weighted deviation scoring."""
    df = df.copy()
    weighted_score = pd.Series(0.0, index=df.index)
    weights = REPORT_WEIGHT_PROFILES["Mixed"]

    for col, (lo, hi) in NORMAL_RANGES.items():
        if col in df.columns:
            w = weights.get(col, 1.0)
            out_of_range = (df[col] < lo) | (df[col] > hi)
            weighted_score += out_of_range.astype(float) * w
    df['Is_Healthy'] = (weighted_score <= threshold).astype(int)
    return df


def _get_scaling_factor(col, raw_value, converted_val, raw_unit):
    """Compute scaling factor to convert from canonical unit to raw unit."""
    if raw_value is not None and converted_val is not None and converted_val != 0:
        ratio = raw_value / converted_val
        if abs(ratio - 1.0) < 0.01:
            return 1.0
        return ratio
    if raw_unit:
        from schema_mapper import _try_unit_conversion
        canonical_one = _try_unit_conversion(col, 1.0, raw_unit)
        if canonical_one and canonical_one != 0:
            return 1.0 / canonical_one
    return 1.0

def get_per_marker_status(blood_data: dict, gender: str = 'Male',
                          age: int = 30, report_type: str = 'Mixed',
                          report_ranges: dict = None) -> dict:
    """
    Return detailed status for each marker with deviation scoring.
    No automatic unit conversions are performed. We use UNIT_SPECIFIC_RANGES.
    """
    status = {}
    weights = get_weights_for_report_type(report_type)

    for col in NORMAL_RANGES:
        raw_val = blood_data.get(col)
        rr = (report_ranges or {}).get(col)

        if rr:
            # Data from PDF or Manual Entry with explicit unit
            display_value = rr.get('display_value') if rr.get('display_value') is not None else raw_val
            display_unit  = rr.get('unit') or UNITS_MAP.get(col, '')
            rr_lo = rr.get('lo')
            rr_hi = rr.get('hi')
            raw_range_str = rr.get('raw_range')

            # PRIORITY: Use report ranges if EITHER lo or hi is provided
            if rr_lo is not None or rr_hi is not None:
                # 1. Use EXACT printed range from the report
                classification = _classify(display_value, rr_lo, rr_hi)
                # Pass raw_range exactly as extracted from PDF for frontend display, fallback to numeric representation
                if raw_range_str:
                    display_range = raw_range_str
                elif rr_lo is not None and rr_hi is not None:
                    display_range = f'{rr_lo} - {rr_hi}'
                elif rr_lo is not None:
                    display_range = f'> {rr_lo}'
                else:
                    display_range = f'< {rr_hi}'

                z_deviation = round(_compute_z_deviation(display_value, rr_lo, rr_hi), 4) if display_value is not None else None
                severity    = round(_compute_severity(z_deviation), 4) if z_deviation is not None else None
                deviation_pct = None
                if display_value is not None:
                    band = (rr_hi - rr_lo) if (rr_lo is not None and rr_hi is not None) else (rr_hi or rr_lo or 1.0) * 0.2
                    if band > 0:
                        if classification in ('Low', 'Borderline_Low', 'Critical_Low'):
                            deviation_pct = round((rr_lo - display_value) / band * 100, 1) if rr_lo is not None else 0
                        elif classification in ('High', 'Borderline_High', 'Critical_High'):
                            deviation_pct = round((display_value - rr_hi) / band * 100, 1) if rr_hi is not None else 0
                        else:
                            deviation_pct = 0
            else:
                # 2. No printed range -> Look up hardcoded range for THIS SPECIFIC UNIT
                norm_unit = display_unit.lower().replace(" ", "")
                # Find matching range in hardcoded dictionary
                unit_dict = UNIT_SPECIFIC_RANGES.get(col, {})
                
                # Normalize keys for case-insensitive lookup
                normalized_unit_dict = {k.lower().replace(" ", "").replace("µ", "u"): v for k, v in unit_dict.items()}
                norm_unit = display_unit.lower().replace(" ", "").replace("µ", "u")
                
                lo, hi = normalized_unit_dict.get(norm_unit, NORMAL_RANGES.get(col, (0, 9999)))
                
                classification = _classify(display_value, lo, hi)
                display_range  = f'{lo} - {hi}'
                z_deviation = round(_compute_z_deviation(display_value, lo, hi), 4) if display_value is not None else None
                severity    = round(_compute_severity(z_deviation), 4) if z_deviation is not None else None
                deviation_pct = None
                if display_value is not None:
                    band = hi - lo
                    if band > 0:
                        if classification in ('Low', 'Borderline_Low', 'Critical_Low'):
                            deviation_pct = round((lo - display_value) / band * 100, 1)
                        elif classification in ('High', 'Borderline_High', 'Critical_High'):
                            deviation_pct = round((display_value - hi) / band * 100, 1)
                        else:
                            centre = (lo + hi) / 2
                            deviation_pct = round(abs(display_value - centre) / (band / 2) * 100, 1)
        else:
            # 3. Complete fallback (No report data at all)
            display_value = raw_val
            display_unit  = UNITS_MAP.get(col, '')
            lo, hi = _get_range(col, gender, age)
            classification = _classify(raw_val, lo, hi)
            display_range  = f'{lo} - {hi}'
            z_deviation = round(_compute_z_deviation(raw_val, lo, hi), 4) if raw_val is not None else None
            severity    = round(_compute_severity(z_deviation), 4) if z_deviation is not None else None
            deviation_pct = None
            if raw_val is not None:
                band = hi - lo
                if band > 0:
                    if classification in ('Low', 'Borderline_Low', 'Critical_Low'):
                        deviation_pct = round((lo - raw_val) / band * 100, 1)
                    elif classification in ('High', 'Borderline_High', 'Critical_High'):
                        deviation_pct = round((raw_val - hi) / band * 100, 1)
                    else:
                        centre = (lo + hi) / 2
                        deviation_pct = round(abs(raw_val - centre) / (band / 2) * 100, 1)

        status[col] = {
            'status':        classification,
            'value':         display_value,
            'range':         display_range,
            'unit':          display_unit,
            'deviation_pct': deviation_pct,
            'z_deviation':   z_deviation,
            'severity':      severity,
            'weight':        weights.get(col, 1.0),
        }
    return status


def compute_rule_score(blood_data: dict, context_data: dict,
                       report_type: str = 'Mixed',
                       report_ranges: dict = None) -> dict:
    """
    Compute weighted deviation scores from entered (non-None) fields.
    Uses continuous z-deviation scoring with report-type-specific weights
    and context-aware severity multipliers.

    Returns dict with per-marker scores, deviations, and totals.
    """
    gender = context_data.get('gender', 'Male')
    age = context_data.get('age', 30)
    diabetes = context_data.get('diabetes', False)
    hypertension = context_data.get('hypertension', False)
    smoking = context_data.get('smoking_status', 'Never')
    alcohol = context_data.get('alcohol_use', 'None')
    activity = context_data.get('physical_activity', 'Moderate')
    bmi = context_data.get('bmi', 24.2)

    weights = get_weights_for_report_type(report_type)
    scores = {}
    deviations = {}
    critical_override = False

    for marker, val in blood_data.items():
        if val is None or marker not in NORMAL_RANGES:
            continue

        # ── Range Lookup (Aware of PDF-extracted units/ranges) ──
        rr = (report_ranges or {}).get(marker)
        lo, hi = None, None

        if rr:
            if rr.get('lo') is not None or rr.get('hi') is not None:
                lo, hi = rr.get('lo'), rr.get('hi')
            elif rr.get('unit'):
                # Try unit-specific hardcoded ranges
                norm_unit = rr['unit'].lower().replace(" ", "")
                unit_dict = UNIT_SPECIFIC_RANGES.get(marker, {})
                normalized_unit_dict = {k.lower().replace(" ", ""): v for k, v in unit_dict.items()}
                if norm_unit in normalized_unit_dict:
                    lo, hi = normalized_unit_dict[norm_unit]

        if lo is None and hi is None:
            lo, hi = _get_range(marker, gender, age)

        weight = weights.get(marker, 1.0)
        z_dev = _compute_z_deviation(val, lo, hi)
        severity = _compute_severity(z_dev)

        # ── Context-aware severity multipliers ──
        # These amplify severity when patient context makes a finding more concerning
        multiplier = 1.0

        # Diabetic + glucose/HbA1c abnormality → more concerning
        if diabetes and marker in ('Glucose', 'HbA1c') and severity > 0:
            multiplier = 1.5
        # Diabetic + kidney markers → more concerning
        if diabetes and marker in ('Creatinine', 'BUN') and severity > 0:
            multiplier = 1.3

        # Hypertension + electrolytes → more concerning
        if hypertension and marker in ('Sodium', 'Potassium', 'Chloride') and severity > 0:
            multiplier = 1.3

        # Smoker + WBC/Hemoglobin → more concerning
        if smoking == 'Current' and marker in ('WBC_Count', 'Hemoglobin', 'Hematocrit') and severity > 0:
            multiplier = 1.3

        # Heavy alcohol + liver markers → more concerning
        if alcohol == 'Heavy' and marker in ('AST', 'ALT', 'ALP', 'Mean_Cell_Volume') and severity > 0:
            multiplier = 1.5

        # Sedentary + metabolic markers → slightly more concerning
        if activity == 'Low' and marker in ('Glucose', 'HbA1c', 'Uric_Acid') and severity > 0:
            multiplier = 1.2

        # High BMI + Glucose/Metabolic/Uric Acid → more concerning
        if bmi >= 25 and marker in ('Glucose', 'HbA1c', 'Uric_Acid', 'ALT', 'AST') and severity > 0:
            multiplier = max(multiplier, 1.1 + (bmi - 25) * 0.02)

        weighted_severity = severity * weight * multiplier

        if z_dev < 0 and severity > 0:
            scores[marker] = -weighted_severity
        else:
            scores[marker] = weighted_severity

        direction = 'low' if z_dev < 0 else ('high' if z_dev > 0 else 'normal')
        deviations[marker] = {
            'z_score': round(z_dev, 4),
            'severity': round(severity, 4),
            'weighted_severity': round(weighted_severity, 4),
            'direction': direction,
            'multiplier': multiplier,
            'weight': weight,
        }

        # Critical override: severity > 1.0 on a high-weight marker
        if severity >= 1.0 and weight >= 1.3:
            critical_override = True

    # Context penalties (additive baseline risk)
    ctx_penalty = 0.0
    if diabetes:              ctx_penalty += 0.4
    if hypertension:          ctx_penalty += 0.3
    if smoking == 'Current':  ctx_penalty += 0.35
    elif smoking == 'Former': ctx_penalty += 0.15
    if alcohol == 'Heavy':    ctx_penalty += 0.3
    elif alcohol == 'Moderate': ctx_penalty += 0.1
    if activity == 'Low':     ctx_penalty += 0.2
    if age > 65:              ctx_penalty += 0.2
    if age < 18:              ctx_penalty += 0.1
    
    # BMI Penalties
    if bmi < 18.5:            ctx_penalty += 0.3  # Underweight
    elif 25 <= bmi < 30:      ctx_penalty += 0.2  # Overweight
    elif 30 <= bmi < 35:      ctx_penalty += 0.5  # Obese Class I
    elif bmi >= 35:           ctx_penalty += 0.8  # Obese Class II+

    total_abs = sum(abs(v) for v in scores.values())
    n_entered = max(len(scores), 1)
    avg_score = total_abs / n_entered

    return {
        'per_marker': scores,
        'deviations': deviations,
        'total_abs':  total_abs,
        'avg_score':  avg_score,
        'context_penalty': ctx_penalty,
        'final_score': avg_score + ctx_penalty,
        'critical_override': critical_override,
        'n_entered': n_entered,
        'report_type_used': report_type,
    }
