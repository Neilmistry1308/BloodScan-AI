"""
phi_masker.py
Stage 2 — Detect and redact PII/PHI from extracted text and the original PDF.

Outputs:
  1. masked_text: string with PII replaced by category labels like [PATIENT_NAME]
  2. masked_pdf_bytes: the original PDF with black redaction rectangles over PII
"""
import re
import fitz  # PyMuPDF

# ── Try to import presidio; fall back to regex-only if not installed ─────────
try:
    from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern
    from presidio_anonymizer import AnonymizerEngine
    from presidio_anonymizer.entities import OperatorConfig
    PRESIDIO_AVAILABLE = True
except ImportError:
    PRESIDIO_AVAILABLE = False


# ── Regex patterns for common PHI in Indian/global lab reports ───────────────
_REGEX_PATTERNS = [
    # Patient/Doctor name lines
    (r"(?i)(patient\s*name\s*[:\-]?\s*)([A-Z][a-zA-Z\s\.]+)", r"\1[PATIENT_NAME]"),
    (r"(?i)(name\s*[:\-]?\s*)([A-Z][a-zA-Z\s\.]+)", r"\1[PATIENT_NAME]"),
    (r"(?i)(patient\s*[:\-]?\s*)([A-Z][a-zA-Z\s\.]+)", r"\1[PATIENT_NAME]"),
    (r"(?i)(referred\s*by\s*[:\-]?\s*)(Dr\.?\s*[A-Z][a-zA-Z\s\.]+)", r"\1[DOCTOR_NAME]"),
    (r"(?i)(doctor\s*[:\-]?\s*)(Dr\.?\s*[A-Z][a-zA-Z\s\.]+)", r"\1[DOCTOR_NAME]"),
    (r"(?i)(physician\s*[:\-]?\s*)(Dr\.?\s*[A-Z][a-zA-Z\s\.]+)", r"\1[DOCTOR_NAME]"),
    (r"(?i)(consultant\s*[:\-]?\s*)(Dr\.?\s*[A-Z][a-zA-Z\s\.]+)", r"\1[DOCTOR_NAME]"),
    (r"(?i)(Dr\.\s+)([A-Z][a-zA-Z\s\.]+)", r"\1[DOCTOR_NAME]"),
    # Date of birth
    (r"(?i)(d\.?o\.?b\.?\s*[:\-]?\s*)(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})", r"\1[DOB]"),
    (r"(?i)(date\s*of\s*birth\s*[:\-]?\s*)(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})", r"\1[DOB]"),
    # Phone numbers (Indian + international)
    (r"(?i)(phone\s*[:\-]?\s*)?(\+?[\d\s\-\(\)]{10,15})", None),  # handled separately
    # Address patterns
    (r"(?i)(address\s*[:\-]?\s*)([^\n]{10,})", r"\1[ADDRESS]"),
    # Aadhaar (12-digit Indian ID)
    (r"\b\d{4}\s?\d{4}\s?\d{4}\b", "[AADHAAR_NUMBER]"),
    # PAN card
    (r"\b[A-Z]{5}\d{4}[A-Z]\b", "[PAN_NUMBER]"),
    # Email
    (r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", "[EMAIL]"),
    # Sample/Patient ID (common formats)
    (r"(?i)(sample\s*id\s*[:\-]?\s*|patient\s*id\s*[:\-]?\s*|reg\.?\s*no\.?\s*[:\-]?\s*)([A-Z0-9\-\/]+)", r"\1[SAMPLE_ID]"),
]

_PHONE_RE = re.compile(r"(\b|\+)(\d[\d\s\-\(\)]{8,14}\d)\b")


def _regex_mask(text: str) -> str:
    """Apply regex rules to mask obvious PII patterns."""
    # Phone numbers — only if clearly formatted
    text = _PHONE_RE.sub("[PHONE]", text)

    for pattern, replacement in _REGEX_PATTERNS:
        if replacement is None:
            continue
        try:
            text = re.sub(pattern, replacement, text)
        except Exception:
            pass
    return text


def _presidio_mask(text: str) -> str:
    """Use Presidio NER to catch contextual PII missed by regex."""
    try:
        analyzer = AnalyzerEngine()
        anonymizer = AnonymizerEngine()

        results = analyzer.analyze(text=text, language="en")
        if not results:
            return text

        operators = {
            "PERSON":        OperatorConfig("replace", {"new_value": "[PERSON]"}),
            "LOCATION":      OperatorConfig("replace", {"new_value": "[LOCATION]"}),
            "EMAIL_ADDRESS": OperatorConfig("replace", {"new_value": "[EMAIL]"}),
            "PHONE_NUMBER":  OperatorConfig("replace", {"new_value": "[PHONE]"}),
            "DATE_TIME":     OperatorConfig("replace", {"new_value": "[DATE]"}),
            "URL":           OperatorConfig("replace", {"new_value": "[URL]"}),
        }

        anon_result = anonymizer.anonymize(
            text=text,
            analyzer_results=results,
            operators=operators,
        )
        return anon_result.text
    except Exception:
        return text  # If presidio fails, return regex-masked text as-is


def mask_text(raw_text: str) -> str:
    """
    Full two-layer masking pipeline for a text string.
    Layer 1: regex rules (fast, offline)
    Layer 2: presidio NER (if available)
    """
    masked = _regex_mask(raw_text)
    if PRESIDIO_AVAILABLE:
        masked = _presidio_mask(masked)
    return masked


def mask_header_dict(header: dict) -> dict:
    """
    Mask each value in the header dict individually.
    Returns a new dict with [CATEGORY] labels as values.
    """
    category_map = {
        "patient_name": "[PATIENT_NAME]",
        "doctor_name":  "[DOCTOR_NAME]",
        "address":      "[ADDRESS]",
        "dob":          "[DOB]",
        "phone":        "[PHONE]",
        "sample_id":    "[SAMPLE_ID]",
    }
    masked = {}
    for key, value in header.items():
        if value and key in category_map:
            masked[key] = category_map[key]
        else:
            masked[key] = value  # keep non-PII fields (lab_name, report_date, gender, age)
    return masked


def redact_pdf(pdf_bytes: bytes, header: dict) -> bytes:
    """
    Physically redact PII text found in the original PDF.
    Works by searching for each PII value as a text string on each page,
    applying true redaction (scrubbing underlying text) and blacking it out.
    If no text is found (e.g. scanned image), applies a fallback redaction to the top header area.

    Returns: bytes of the redacted PDF.
    """
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")

    # Collect PII values to search for and redact
    pii_fields = ["patient_name", "doctor_name", "address", "dob", "phone", "sample_id"]
    pii_values = []
    for field in pii_fields:
        val = header.get(field)
        if val and isinstance(val, str) and len(val.strip()) > 2:
            # For multi-word strings, also add partial matches
            clean_val = val.strip()
            pii_values.append(clean_val)
            parts = clean_val.split()
            if len(parts) > 1:
                pii_values.extend([p for p in parts if len(p) > 2])

    total_redactions = 0

    for page in doc:
        for pii_val in pii_values:
            if len(pii_val) < 3:
                continue
            areas = page.search_for(pii_val)
            for rect in areas:
                # Add a small padding to ensure full coverage
                padded = rect + (-2, -2, 2, 2)
                page.add_redact_annot(padded, fill=(0, 0, 0))
                total_redactions += 1
        page.apply_redactions()

    # Fallback for scanned/image-based PDFs where no text was selectable
    if total_redactions == 0 and len(doc) > 0:
        first_page = doc[0]
        # Redact the top 22% of the first page, where patient info typically resides
        fallback_rect = fitz.Rect(0, 0, first_page.rect.width, first_page.rect.height * 0.22)
        first_page.add_redact_annot(fallback_rect, fill=(0, 0, 0))
        first_page.apply_redactions()

    pdf_out = doc.tobytes(garbage=4, deflate=True)
    doc.close()
    return pdf_out


def mask(pdf_bytes: bytes, header: dict) -> tuple:
    """
    Main entry point for Stage 2.

    Args:
        pdf_bytes: Original PDF bytes.
        header: Raw header dict extracted by pdf_extractor (contains real PII).

    Returns:
        (masked_header_dict, masked_pdf_bytes)
    """
    # Mask the header dict values
    masked_header = mask_header_dict(header)

    # Build a display string showing the masked header
    lines = []
    for k, v in masked_header.items():
        if v:
            lines.append(f"{k.replace('_', ' ').title()}: {v}")
    masked_header["display_text"] = "\n".join(lines)

    # Redact the PDF
    masked_pdf_bytes = redact_pdf(pdf_bytes, header)

    return masked_header, masked_pdf_bytes
