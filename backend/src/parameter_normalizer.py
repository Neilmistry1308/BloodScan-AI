"""
parameter_normalizer.py
Stage 3 — Parse raw Gemini-extracted parameters into typed clinical objects.

For each parameter:
  - Parses the reference_range string into lower/upper bounds
  - Classifies status: Low / Normal / High / Abnormal
  - Calculates a normalized distance metric
  - Maps test name to LOINC code via local loinc_map.json
"""
import re
import os
import json
from typing import Optional

try:
    from rapidfuzz import process as fuzz_process, fuzz
    RAPIDFUZZ_AVAILABLE = True
except ImportError:
    RAPIDFUZZ_AVAILABLE = False

# ── Load LOINC map ───────────────────────────────────────────────────────────
_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_LOINC_PATH = os.path.join(_BASE, "data", "loinc_map.json")

_LOINC_MAP: dict = {}
try:
    with open(_LOINC_PATH, encoding="utf-8-sig") as f:
        _LOINC_MAP = json.load(f)
except Exception:
    pass  # Graceful fallback: LOINC mapping unavailable

_LOINC_KEYS = list(_LOINC_MAP.keys())


# ── Reference range regex patterns ──────────────────────────────────────────
# Order matters: most-specific patterns first.
_RANGE_PATTERNS = [
    # Closed range: "3.5 - 5.0" | "3.5–5.0" | "135 to 145"
    re.compile(r"^(\d+\.?\d*)\s*[-–—to]+\s*(\d+\.?\d*)$", re.IGNORECASE),
    # Less-than: "< 1.0" | "<= 0.05" | "≤5"
    re.compile(r"^[<≤]=?\s*(\d+\.?\d*)$"),
    # Greater-than: "> 60" | ">= 40" | "≥40"
    re.compile(r"^[>≥]=?\s*(\d+\.?\d*)$"),
    # Upto: "upto 1.0" | "up to 5"
    re.compile(r"(?i)^upto?\s+(\d+\.?\d*)$"),
]

_QUALITATIVE_NEGATIVES = {"negative", "non-reactive", "not detected", "absent", "nil", "normal"}
_QUALITATIVE_POSITIVES = {"positive", "reactive", "detected", "present"}


def _clean_name(raw: str) -> str:
    """Lowercase, strip punctuation and common junk from test names."""
    s = raw.lower().strip()
    # Remove bracketed content: "(mass/volume)", "[#/vol]", etc.
    s = re.sub(r"[\(\[\{][^\)\]\}]*[\)\]\}]", "", s)
    # Remove trailing units that may be embedded: "wbc (x10^3)"
    s = re.sub(r"x\s*10[\^]?\d+", "", s)
    # Remove special chars except spaces and hyphens
    s = re.sub(r"[^\w\s\-]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _extract_aliases(raw: str) -> list:
    """Extract potential aliases from a test name, including bracketed terms."""
    aliases = []
    raw_lower = raw.lower().strip()
    aliases.append(raw_lower)

    # Extract bracketed content as separate aliases: "AST (SGOT)" -> ["ast", "sgot"]
    bracket_matches = re.findall(r"[\(\[]([^\)\]]+)[\)\]]", raw_lower)
    for match in bracket_matches:
        aliases.append(match.strip())

    # Also try the name without brackets
    without_brackets = re.sub(r"[\(\[\{][^\)\]\}]*[\)\]\}]", "", raw_lower).strip()
    if without_brackets:
        aliases.append(without_brackets)

    # Remove special chars from each alias
    cleaned = []
    for a in aliases:
        c = re.sub(r"x\s*10[\^]?\d+", "", a)
        c = re.sub(r"[^\w\s\-]", " ", c)
        c = re.sub(r"\s+", " ", c).strip()
        if c and len(c) >= 2:
            cleaned.append(c)

    return list(dict.fromkeys(cleaned))  # dedupe preserving order


def _loinc_lookup(test_name: str) -> Optional[dict]:
    """
    Return LOINC entry for a test name using multiple matching strategies:
    1. Exact match on cleaned name
    2. Exact match on extracted aliases (bracketed terms like SGOT, SGPT)
    3. Fuzzy match (threshold 75%)
    """
    if not _LOINC_MAP:
        return None

    # Strategy 1: Try all aliases as exact matches
    aliases = _extract_aliases(test_name)
    for alias in aliases:
        if alias in _LOINC_MAP:
            return _LOINC_MAP[alias]

    # Strategy 2: Try common abbreviation patterns
    clean = _clean_name(test_name)
    # "total wbc count" -> try "wbc count", "wbc"
    words = clean.split()
    if len(words) >= 2:
        # Try without "total", "serum", "blood", "plasma" prefixes
        skip_prefixes = {'total', 'serum', 'blood', 'plasma', 'fasting', 'random'}
        filtered = [w for w in words if w not in skip_prefixes]
        if filtered and ' '.join(filtered) in _LOINC_MAP:
            return _LOINC_MAP[' '.join(filtered)]
        # Try individual words (catches "TSH" from "Thyroid Stimulating Hormone (TSH)")
        for w in words:
            if len(w) >= 2 and w in _LOINC_MAP:
                return _LOINC_MAP[w]

    # Strategy 3: Fuzzy match with lower threshold
    if RAPIDFUZZ_AVAILABLE and _LOINC_KEYS:
        result = fuzz_process.extractOne(
            clean, _LOINC_KEYS, scorer=fuzz.token_sort_ratio, score_cutoff=75
        )
        if result:
            return _LOINC_MAP[result[0]]

    return None



def _parse_reference_range(ref_str: Optional[str]) -> dict:
    """
    Parse a reference range string into structured bounds.

    Returns dict with keys:
      lower_bound, upper_bound, qualitative, expected_value, raw
    """
    out = {
        "lower_bound": None,
        "upper_bound": None,
        "qualitative": False,
        "expected_value": None,
        "raw": ref_str,
    }

    if not ref_str:
        return out

    # Strip commas from numbers to avoid parsing errors (e.g. "150,000 - 450,000")
    s = str(ref_str).replace(',', '').strip()

    # Qualitative check
    s_lower = s.lower()
    if s_lower in _QUALITATIVE_NEGATIVES:
        out["qualitative"] = True
        out["expected_value"] = "Negative"
        return out
    if s_lower in _QUALITATIVE_POSITIVES:
        out["qualitative"] = True
        out["expected_value"] = "Positive"
        return out

    # Strip units suffix: "3.5 - 5.0 g/dL" → "3.5 - 5.0"
    s_trimmed = re.sub(r"\s+[a-zA-Z%/µ][a-zA-Z0-9%/µ\.]*$", "", s).strip()

    # Try closed range
    m = _RANGE_PATTERNS[0].match(s_trimmed)
    if m:
        out["lower_bound"] = float(m.group(1))
        out["upper_bound"] = float(m.group(2))
        return out

    # Try less-than (upper only)
    m = _RANGE_PATTERNS[1].match(s_trimmed)
    if m:
        out["upper_bound"] = float(m.group(1))
        return out

    # Try greater-than (lower only)
    m = _RANGE_PATTERNS[2].match(s_trimmed)
    if m:
        out["lower_bound"] = float(m.group(1))
        return out

    # Try "upto X"
    m = _RANGE_PATTERNS[3].match(s_trimmed)
    if m:
        out["upper_bound"] = float(m.group(1))
        return out

    # Try pulling any two numbers out as a range (last resort)
    nums = re.findall(r"\d+\.?\d*", s_trimmed)
    if len(nums) >= 2:
        out["lower_bound"] = float(nums[0])
        out["upper_bound"] = float(nums[1])

    return out


def _classify_status(value, bounds: dict) -> str:
    """Classify a numeric value against parsed bounds."""
    lo = bounds["lower_bound"]
    hi = bounds["upper_bound"]

    if bounds["qualitative"]:
        expected = (bounds.get("expected_value") or "").lower()
        val_str = str(value).lower().strip()
        if val_str in _QUALITATIVE_NEGATIVES and expected == "negative":
            return "Normal"
        if val_str in _QUALITATIVE_POSITIVES and expected == "positive":
            return "Normal"
        return "Abnormal"

    try:
        v = float(value)
    except (TypeError, ValueError):
        return "Unknown"

    if lo is not None and hi is not None:
        if v < lo:
            return "Low"
        if v > hi:
            return "High"
        return "Normal"
    if lo is not None and v < lo:
        return "Low"
    if hi is not None and v > hi:
        return "High"
    if lo is not None or hi is not None:
        return "Normal"
    return "Unknown"


def _norm_distance(value, bounds: dict) -> Optional[float]:
    """
    Normalized distance metric:
      0.0 – 1.0 = within normal range
      < 0       = below lower bound
      > 1       = above upper bound
    Returns None if bounds are insufficient.
    """
    lo = bounds["lower_bound"]
    hi = bounds["upper_bound"]
    if lo is None or hi is None or bounds["qualitative"]:
        return None
    span = hi - lo
    if span == 0:
        return None
    try:
        return round((float(value) - lo) / span, 4)
    except (TypeError, ValueError):
        return None


def normalize(raw_parameters: list) -> list:
    """
    Main entry point for Stage 3.

    Args:
        raw_parameters: List of dicts from pdf_extractor, each with:
            test_name, value, unit, reference_range

    Returns:
        List of normalized parameter dicts with added:
            loinc_code, loinc_name, schema_field,
            lower_bound, upper_bound, status, norm_distance,
            qualitative, expected_value
    """
    normalized = []

    for raw in raw_parameters:
        try:
            test_name = (raw.get("test_name") or "").strip()
            value = raw.get("value")
            unit = raw.get("unit")
            ref_str = raw.get("reference_range")

            if not test_name:
                continue

            # LOINC mapping
            loinc_entry = _loinc_lookup(test_name)
            loinc_code = loinc_entry["loinc"] if loinc_entry else None
            loinc_name = loinc_entry["full_name"] if loinc_entry else None
            schema_field = loinc_entry["schema_field"] if loinc_entry else None

            # Parse reference range
            bounds = _parse_reference_range(ref_str)

            # Clean value string (remove commas) before classification
            if isinstance(value, str):
                value = value.replace(',', '')

            # Status classification
            if value is not None:
                status = _classify_status(value, bounds)
            else:
                status = "Missing"

            # Normalized distance
            norm_dist = None
            if value is not None and not bounds["qualitative"]:
                norm_dist = _norm_distance(value, bounds)

            # Try to coerce value to float for non-qualitative params
            numeric_value = value
            if not bounds["qualitative"]:
                try:
                    numeric_value = float(value)
                except (TypeError, ValueError):
                    numeric_value = value

            normalized.append({
                "test_name":      test_name,
                "loinc_code":     loinc_code,
                "loinc_name":     loinc_name,
                "schema_field":   schema_field,
                "value":          numeric_value,
                "unit":           unit,
                "lower_bound":    bounds["lower_bound"],
                "upper_bound":    bounds["upper_bound"],
                "reference_range_raw": ref_str,
                "status":         status,
                "norm_distance":  norm_dist,
                "qualitative":    bounds["qualitative"],
                "expected_value": bounds["expected_value"],
            })
        except Exception as e:
            print(f"[parameter_normalizer] Error processing parameter '{raw.get('test_name')}': {e}")
            continue

    return normalized
