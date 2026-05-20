"""
pdf_extractor.py
Stage 1 — Convert PDF to images and extract parameters via Gemini Vision API.
Handles both digitally generated and scanned/image-based PDFs.
"""
import io
import json
import base64
import re
import fitz  # PyMuPDF
import time
import random


# ── Gemini extraction prompt ────────────────────────────────────────────────
EXTRACTION_PROMPT = """You are a clinical data extraction assistant analyzing a multi-page lab report document.

Extract ALL test parameters visible across all provided pages. Return a single valid JSON object with exactly two keys:

1. "parameters": an array of objects, each with:
   - "test_name": string (exact name as printed, e.g. "Hemoglobin", "WBC", "Glucose")
   - "value": a plain number (integer or float) ONLY.
              * IMPORTANT: Capture the EXACT number as printed.
              * NEVER add, remove, or move decimal points.
              * If the report says "81", write 81 (do NOT write 8.1).
              * If the report says "8.1", write 8.1 (do NOT write 81).
              * NEVER include units, spaces, or text in this field.
              * If the value is qualitative, use a string (e.g. "Negative", "Reactive").

   - "unit": the unit string EXACTLY as printed on the report (e.g. "g/dL", "10^3/uL", "%", "mg/dL").
             If units are printed in the column header but NOT per-row, apply that header unit to every row in that column.
             If NO unit is present anywhere for a row, use null. NEVER invent or guess a unit.
   - "reference_range": string exactly as printed (e.g. "13.5 - 17.5", "< 1.0", "Negative") or null.
                        Include ONLY the numeric range or qualifier — do NOT include units in this field.

2. "header": an object with these fields (use null if not found):
   - "patient_name": string
   - "doctor_name": string
   - "address": string
   - "dob": string
   - "age": string
   - "gender": string
   - "report_date": string
   - "lab_name": string
   - "sample_id": string
   - "phone": string

Rules:
- Include ALL rows from every table on all pages, even if the reference range is missing.
- If a field spans merged cells or has multiple sub-rows, list each sub-row as a separate parameter object.
- Do NOT include column headers as parameter entries.
- "value" must be a plain number — NEVER write "14.5 g/dL"; write 14.5 and put "g/dL" in "unit".
- Do NOT hallucinate units. Only capture what is explicitly printed on the document.
- Return ONLY the JSON object, no markdown fences, no extra text.
"""


def _pdf_to_images(pdf_bytes: bytes, dpi: int = 150) -> list:
    """
    Convert each page of a PDF to a PNG image (bytes).
    Returns a list of (page_number, image_bytes) tuples.
    """
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    images = []
    mat = fitz.Matrix(dpi / 72, dpi / 72)  # scale matrix for DPI
    for page_num, page in enumerate(doc):
        pix = page.get_pixmap(matrix=mat, colorspace=fitz.csRGB)
        images.append((page_num, pix.tobytes("png")))
    doc.close()
    return images


def _call_gemini_vision(image_bytes_list: list, gemini_model) -> dict:
    """
    Send all page images to Gemini Vision and return the parsed JSON response.
    """
    import google.generativeai as genai
    from google.generativeai.types import HarmCategory, HarmBlockThreshold

    from google.api_core.exceptions import ResourceExhausted

    parts = [EXTRACTION_PROMPT]
    for img_bytes in image_bytes_list:
        parts.append({
            "mime_type": "image/png",
            "data": base64.b64encode(img_bytes).decode("utf-8"),
        })

    max_retries = 3
    base_delay = 30

    for attempt in range(max_retries):
        try:
            response = gemini_model.generate_content(
                parts,
                safety_settings={
                    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
                },
                generation_config={"temperature": 0.0},
            )

            raw_text = response.text.strip()

            # Robust JSON extraction: Find the first '{' and last '}'
            match = re.search(r'(\{.*\})', raw_text, re.DOTALL)
            if match:
                json_text = match.group(1)
            else:
                json_text = raw_text

            try:
                return json.loads(json_text)
            except json.JSONDecodeError:
                # Attempt to fix common artifacts: trailing commas, unquoted keys (rare but possible)
                fixed_text = re.sub(r',\s*([\]}])', r'\1', json_text)
                try:
                    return json.loads(fixed_text)
                except json.JSONDecodeError as e:
                    # Log the failed raw text for debugging
                    log_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'output.txt')
                    with open(log_file, 'a') as f:
                        f.write(f"\n[pdf_extractor] JSON parse failed. Raw text:\n{raw_text}\n")
                    raise e

        except (ResourceExhausted, Exception) as e:
            is_429 = isinstance(e, ResourceExhausted) or "429" in str(e) or "quota" in str(e).lower()
            if is_429:
                if "quota" in str(e).lower() and attempt < max_retries - 1:
                    delay = base_delay + random.uniform(2, 5)
                    print(f"[pdf_extractor] Gemini Quota Hit. Retrying in {delay:.1f}s... (Attempt {attempt+1}/{max_retries})")
                    time.sleep(delay)
                    base_delay *= 2
                    continue
                raise RuntimeError(
                    "Gemini API quota exceeded or rate limited. "
                    "If you are on the Free Tier, you may have hit the daily limit (20-50 requests). "
                    "Please wait a while or check your API key status at https://aistudio.google.com/"
                )
            raise e





def extract(pdf_bytes: bytes, gemini_model) -> dict:
    """
    Main entry point for Stage 1.

    Args:
        pdf_bytes: Raw PDF file bytes.
        gemini_model: Initialized Gemini GenerativeModel instance.

    Returns:
        dict with keys:
          - "parameters": list of raw parameter dicts from Gemini
          - "header": dict of patient/report metadata (pre-masking)
          - "page_count": int
    """
    pages = _pdf_to_images(pdf_bytes)
    if not pages:
        raise ValueError("PDF produced no pages — file may be empty or corrupted.")

    errors = []
    
    # Extract just the image bytes from the pages
    image_bytes_list = [img_bytes for _, img_bytes in pages]

    try:
        result = _call_gemini_vision(image_bytes_list, gemini_model)
    except json.JSONDecodeError as e:
        errors.append(f"JSON parse error — {e}")
        result = {}
    except Exception as e:
        errors.append(f"Gemini error — {e}")
        result = {}

    if not result:
        raise RuntimeError(
            f"Extraction failed for the document. Errors: {errors}"
        )

    # Deduplicate parameters by test_name (keep first occurrence)
    deduped_params = []
    seen_tests = set()
    for param in result.get("parameters", []):
        name_key = (param.get("test_name") or "").strip().lower()
        if name_key and name_key not in seen_tests:
            seen_tests.add(name_key)
            deduped_params.append(param)
            
    result["parameters"] = deduped_params
    result["page_count"] = len(pages)
    result["extraction_errors"] = errors

    return result
