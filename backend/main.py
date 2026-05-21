"""
FastAPI backend — Blood Health Predictor (v3)
Run: uvicorn main:app --reload --port 8000
"""
import os, json, sys, base64
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import joblib
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Optional, List
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

import pdf_extractor
import phi_masker
import parameter_normalizer
import schema_mapper

from label_generator import (
    get_per_marker_status, compute_rule_score, MARKER_WEIGHTS,
    get_weights_for_report_type, NORMAL_RANGES
)
from clinical_interpretations import get_interpretation
from preprocessor import preprocess_single_input, BLOOD_FEATURES

# ── Paths ──────────────────────────────────────────────────────────────────
BASE      = os.path.dirname(os.path.abspath(__file__))
MODEL_P   = os.path.join(BASE, 'models', 'xgb_model.pkl')
SCALER_P  = os.path.join(BASE, 'models', 'scaler.pkl')
IMP_P     = os.path.join(BASE, 'models', 'feature_importances.json')
DIET_P    = os.path.join(BASE, 'data', 'diet_suggestions.json')
ACTIONS_P = os.path.join(BASE, 'data', 'lifestyle_actions.json')

GEMINI_KEY  = os.environ.get("GEMINI_KEY")
GEMINI_MODEL = "gemini-2.5-flash"

# ── App ────────────────────────────────────────────────────────────────────
app = FastAPI(title="Blood Health Predictor API", version="3.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

model = None
scaler = None  # Add scaler global
feature_importances: dict = {}
diet_data: dict = {}
lifestyle_actions: dict = {}
gemini_model = None


@app.on_event("startup")
def load_artifacts():
    global model, scaler, feature_importances, diet_data, lifestyle_actions, gemini_model
    if os.path.exists(MODEL_P):
        model = joblib.load(MODEL_P)
        print("[startup] XGBoost model loaded.")
    if os.path.exists(SCALER_P):
        scaler = joblib.load(SCALER_P)
        print("[startup] Scaler loaded.")
    if os.path.exists(IMP_P):
        with open(IMP_P, encoding='utf-8-sig') as f:
            feature_importances = json.load(f)
    if os.path.exists(DIET_P):
        with open(DIET_P, encoding='utf-8-sig') as f:
            diet_data = json.load(f)
    if os.path.exists(ACTIONS_P):
        with open(ACTIONS_P, encoding='utf-8-sig') as f:
            lifestyle_actions = json.load(f)
        print(f"[startup] Loaded lifestyle actions for {len(lifestyle_actions)} markers.")
    try:
        genai.configure(api_key=GEMINI_KEY)
        gemini_model = genai.GenerativeModel(GEMINI_MODEL)
        key_masked = f"{GEMINI_KEY[:8]}...{GEMINI_KEY[-4:]}" if GEMINI_KEY else "MISSING"
        print(f"[startup] Gemini ({GEMINI_MODEL}) ready. Key: {key_masked}")
    except Exception as e:
        print(f"[startup] Gemini init warning: {e}")


# ── Schemas ────────────────────────────────────────────────────────────────
class BloodMarkers(BaseModel):
    # CBC (21)
    WBC_Count:              Optional[float] = None
    Lymphocyte_Percent:     Optional[float] = None
    Monocyte_Percent:       Optional[float] = None
    Neutrophil_Percent:     Optional[float] = None
    Eosinophil_Percent:     Optional[float] = None
    Basophil_Percent:       Optional[float] = None
    Lymphocyte_Count:       Optional[float] = None
    Monocyte_Count:         Optional[float] = None
    Neutrophil_Count:       Optional[float] = None
    Eosinophil_Count:       Optional[float] = None
    Basophil_Count:         Optional[float] = None
    RBC_Count:              Optional[float] = None
    Hemoglobin:             Optional[float] = None
    Hematocrit:             Optional[float] = None
    Mean_Cell_Volume:       Optional[float] = None
    Mean_Cell_Hgb_Conc:     Optional[float] = None
    Mean_Cell_Hemoglobin:   Optional[float] = None
    RBC_Distribution_Width: Optional[float] = None
    Platelet_Count:         Optional[float] = None
    Mean_Platelet_Volume:   Optional[float] = None
    Nucleated_RBC:          Optional[float] = None
    # Metabolic (12)
    Glucose:                Optional[float] = None
    Calcium:                Optional[float] = None
    BUN:                    Optional[float] = None
    Creatinine:             Optional[float] = None
    AST:                    Optional[float] = None
    ALT:                    Optional[float] = None
    ALP:                    Optional[float] = None
    Sodium:                 Optional[float] = None
    Potassium:              Optional[float] = None
    Chloride:               Optional[float] = None
    Uric_Acid:              Optional[float] = None
    HbA1c:                  Optional[float] = None
    # Thyroid (3)
    TSH:                    Optional[float] = None
    Free_T3:                Optional[float] = None
    Free_T4:                Optional[float] = None


class PatientContext(BaseModel):
    age:               Optional[int]  = 30
    gender:            Optional[str]  = "Male"
    smoking_status:    Optional[str]  = "Never"
    alcohol_use:       Optional[str]  = "None"
    physical_activity: Optional[str]  = "Moderate"
    diabetes:          Optional[bool] = False
    hypertension:      Optional[bool] = False
    height:            Optional[float] = 170
    weight:            Optional[float] = 70
    bmi:               Optional[float] = 24.2


class PredictRequest(BaseModel):
    blood_markers:   BloodMarkers
    patient_context: PatientContext
    report_type:     Optional[str]  = None
    report_ranges:   Optional[dict] = None  # {schema_field: {unit, lo, hi}} from uploaded report


class SymptomRequest(BaseModel):
    symptoms:        str
    blood_markers:   BloodMarkers
    patient_context: PatientContext
    prediction:      Optional[str] = None
    confidence:      Optional[float] = None
    report_ranges:   Optional[dict] = None  # Add this field


# ── Helpers ────────────────────────────────────────────────────────────────
def _detect_report_type_from_data(blood_data: dict) -> str:
    """Auto-detect report type from which markers have values."""
    cbc_keys = {'WBC_Count', 'Hemoglobin', 'Hematocrit', 'Platelet_Count', 'RBC_Count'}
    met_keys = {'Glucose', 'Creatinine', 'BUN', 'Calcium', 'AST', 'ALT', 'Sodium', 'Potassium', 'HbA1c'}
    thy_keys = {'TSH', 'Free_T3', 'Free_T4'}

    has_cbc = any(blood_data.get(k) is not None for k in cbc_keys)
    has_met = any(blood_data.get(k) is not None for k in met_keys)
    has_thy = any(blood_data.get(k) is not None for k in thy_keys)

    panels = []
    if has_cbc: panels.append("CBC")
    if has_met: panels.append("Metabolic Panel")
    if has_thy: panels.append("Thyroid Panel")

    if len(panels) == 0: return "CBC"
    if len(panels) == 1: return panels[0]
    return "Mixed"


# _build_report_ranges() removed — report_display_meta now comes directly
# from schema_mapper.map_to_schema() which captures raw pre-conversion data.


def _hybrid_predict(blood_data, context_data, rule_result, report_ranges=None):
    """
    Hybrid prediction engine:
    1. XGBoost model prediction (trained on 21 CBC features)
    2. Rule-based weighted deviation score from ALL entered fields
    3. Patient context penalty
    4. Critical override if any key marker is severely out of range
    Returns (is_healthy, confidence, override_reason)
    """
    # XGBoost prediction (CBC features only)
    from schema_mapper import convert_for_ml
    ml_blood_data = convert_for_ml(blood_data, report_ranges)
    X = preprocess_single_input(ml_blood_data, scaler)
    prob = model.predict_proba(X)[0]
    xgb_pred = int(model.predict(X)[0])
    xgb_conf = float(max(prob)) * 100

    final_score = rule_result['final_score']
    critical    = rule_result['critical_override']
    n_entered   = rule_result['n_entered']

    # If only 0-1 markers entered, trust the model more
    if n_entered <= 1:
        return bool(xgb_pred == 1), round(xgb_conf, 1), None

    # Critical override: any high-weight marker severely out of range
    if critical:
        confidence = min(90.0 + final_score * 5, 99.5)
        return False, round(confidence, 1), "One or more critical blood markers are significantly outside normal range."

    # Rule-based thresholds
    if final_score >= 0.6:
        confidence = min(75 + final_score * 15, 98.0)
        return False, round(confidence, 1), "Multiple entered markers show abnormal values with patient risk factors."

    if final_score >= 0.25:
        rule_says_unhealthy = final_score >= 0.25
        if rule_says_unhealthy and xgb_pred == 1:
            confidence = 62.0 + final_score * 10
            return False, round(confidence, 1), "Borderline markers detected. Patient context raises concern."
        is_healthy = bool(xgb_pred == 1)
        return is_healthy, round(xgb_conf * 0.6 + (100 - final_score * 50) * 0.4, 1), None

    return bool(xgb_pred == 1), round(xgb_conf, 1), None


def _get_diet_suggestions(marker_statuses: dict, context_data: dict = None) -> list:
    """Build diet suggestion list from abnormal markers and BMI."""
    suggestions = []
    
    # 1. Marker-based suggestions
    for marker, info in marker_statuses.items():
        status = info.get('status', 'Normal')
        if status in ('Normal', 'Missing'):
            continue
        lookup_status = status.replace('Critical_', '')

        if marker in lifestyle_actions and lookup_status in lifestyle_actions[marker]:
            entry = lifestyle_actions[marker][lookup_status]
            suggestions.append({
                'marker': marker.replace('_', ' '),
                'status': status,
                'title':  f"{marker.replace('_', ' ')} — {status.replace('_', ' ')}",
                'explanation': '',
                'eat_more': entry.get('eat_more', []),
                'avoid':    entry.get('avoid', []),
                'tags':     entry.get('tags', []),
                'lifestyle': entry.get('lifestyle', []),
                'urgency':  entry.get('urgency', 'monitor'),
                'recheck_days': entry.get('recheck_days', 30),
            })
        elif marker in diet_data and lookup_status in diet_data[marker]:
            entry = diet_data[marker][lookup_status]
            suggestions.append({
                'marker': marker.replace('_', ' '),
                'status': status,
                'title':  entry.get('title', ''),
                'explanation': entry.get('explanation', ''),
                'eat_more': entry.get('eat_more', []),
                'avoid':    entry.get('avoid', []),
                'tags':     [],
                'lifestyle': [],
                'urgency':  'monitor',
                'recheck_days': 30,
            })
            
    # 2. BMI-based suggestions
    if context_data and 'bmi' in context_data:
        bmi = context_data['bmi']
        bmi_status = "Normal"
        if bmi < 18.5: bmi_status = "Low"
        elif 25 <= bmi < 30: bmi_status = "Overweight"
        elif bmi >= 30: bmi_status = "Obese"
        
        if bmi_status != "Normal" and "BMI" in diet_data and bmi_status in diet_data["BMI"]:
            entry = diet_data["BMI"][bmi_status]
            suggestions.append({
                'marker': "Body Mass Index",
                'status': bmi_status,
                'title':  entry.get('title', f"BMI — {bmi_status}"),
                'explanation': entry.get('explanation', ''),
                'eat_more': entry.get('eat_more', []),
                'avoid':    entry.get('avoid', []),
                'tags':     ["Weight Management"],
                'lifestyle': ["Regular monitoring", "Consult a nutritionist"],
                'urgency':  'monitor',
                'recheck_days': 90,
            })

    return suggestions


def _build_marker_impacts(blood_data, marker_statuses, rule_scores,
                          xgb_importances, context_data, report_type):
    """Build detailed marker impact data with deviation info and interpretations."""
    impacts = []
    per_marker = rule_scores.get('per_marker', {})
    deviations = rule_scores.get('deviations', {})
    weights = get_weights_for_report_type(report_type)

    # Collect all entered markers (not just those in xgb_importances)
    all_markers = set()
    for marker in NORMAL_RANGES:
        if blood_data.get(marker) is not None:
            all_markers.add(marker)

    for marker in all_markers:
        info = marker_statuses.get(marker, {})
        dev = per_marker.get(marker, None)
        dev_info = deviations.get(marker, {})
        xgb_imp = xgb_importances.get(marker, 0.0)
        weight = weights.get(marker, 1.0)
        entered = blood_data.get(marker) is not None
        dev_abs = abs(dev) if dev is not None else 0.0

        # Combined impact score
        impact_score = float(xgb_imp) * 100
        if entered and dev_abs > 0:
            impact_score = max(impact_score, dev_abs * 10)
            impact_score = impact_score * (1 + dev_abs)

        # Get structured interpretation
        status = info.get('status', 'Missing')
        interpretation = get_interpretation(marker, status, context_data) if status not in ('Normal', 'Missing') else ""

        impacts.append({
            'marker':       marker,
            'name':         marker.replace('_', ' '),
            'xgb_importance': round(float(xgb_imp) * 100, 2),
            'impact_score': round(impact_score, 2),
            'deviation':    round(dev, 3) if dev is not None else None,
            'deviation_pct': info.get('deviation_pct'),
            'z_deviation':  dev_info.get('z_score'),
            'severity':     dev_info.get('severity'),
            'status':       status,
            'value':        blood_data.get(marker),
            'range':        info.get('range', ''),
            'unit':         info.get('unit', ''),
            'weight':       weight,
            'entered':      entered,
            'interpretation': interpretation,
        })

    impacts.sort(key=lambda x: x['impact_score'], reverse=True)
    return impacts[:15]


# ── Endpoints ──────────────────────────────────────────────────────────────
@app.get("/health")
def health_check():
    return {"status": "ok", "model_loaded": model is not None,
            "gemini_ready": gemini_model is not None}


@app.post("/predict")
def predict(request: PredictRequest):
    if model is None:
        raise HTTPException(status_code=503,
            detail="Model not loaded. Run: python src/train_model.py")

    blood_data   = request.blood_markers.dict()
    context_data = request.patient_context.dict()
    gender       = context_data.get('gender', 'Male')
    age          = context_data.get('age', 30)

    # Auto-detect report type if not provided
    report_type = request.report_type or _detect_report_type_from_data(blood_data)

    # Report-extracted ranges/units (from PDF upload, None when manually entered)
    report_ranges = request.report_ranges or None

    # Rule-based score from entered fields + context + report type
    rule_result = compute_rule_score(blood_data, context_data, report_type, report_ranges)

    # Hybrid prediction
    is_healthy, confidence, override_reason = _hybrid_predict(
        blood_data, context_data, rule_result, report_ranges
    )

    # Marker status (gender-aware, age-adjusted, report-type-weighted)
    # Uses report ranges/units for display when a PDF was uploaded
    marker_status = get_per_marker_status(
        blood_data, gender, age, report_type, report_ranges
    )

    # Marker impact data for chart
    marker_impacts = _build_marker_impacts(
        blood_data, marker_status, rule_result, feature_importances,
        context_data, report_type
    )

    # Diet/lifestyle suggestions from abnormal markers
    diet_suggestions = _get_diet_suggestions(marker_status, context_data)

    # Context impact summary
    ctx_penalty = rule_result['context_penalty']
    context_flags = []
    if context_data.get('diabetes'):       context_flags.append("Diabetes increases metabolic risk")
    if context_data.get('hypertension'):   context_flags.append("Hypertension adds cardiovascular load")
    if context_data.get('smoking_status') == 'Current': context_flags.append("Active smoking elevates WBC and reduces oxygen efficiency")
    if context_data.get('alcohol_use') == 'Heavy':      context_flags.append("Heavy alcohol use impacts platelets, liver markers, and MCV")
    if context_data.get('physical_activity') == 'Low':  context_flags.append("Sedentary lifestyle increases inflammation risk")
    if context_data.get('age', 30) > 65:  context_flags.append("Age > 65 requires adjusted thresholds and closer monitoring")

    return {
        "prediction":      "Healthy" if is_healthy else "Unhealthy",
        "confidence":      confidence,
        "override_reason": override_reason,
        "rule_score":      round(rule_result['final_score'], 3),
        "context_penalty": round(ctx_penalty, 3),
        "context_flags":   context_flags,
        "per_marker_status": marker_status,
        "marker_impacts":  marker_impacts,
        "diet_suggestions": diet_suggestions,
        "report_type_used": report_type,
        "deviations":      rule_result.get('deviations', {}),
    }


@app.post("/symptom-check")
def symptom_check(request: SymptomRequest):
    blood_data   = request.blood_markers.dict()
    context_data = request.patient_context.dict()
    gender       = context_data.get('gender', 'Male')
    age          = context_data.get('age', 30)
    
    # Use provided report_ranges if available
    report_ranges = request.report_ranges or None
    report_type = _detect_report_type_from_data(blood_data)
    
    marker_status = get_per_marker_status(
        blood_data, gender, age, report_type, report_ranges
    )

    abnormal = [
        f"- {k.replace('_',' ')}: {v['value']} {v['unit']} (Status: {v['status']}, Range: {v['range']})"
        for k, v in marker_status.items()
        if v['status'] not in ('Normal', 'Missing') and v['value'] is not None
    ]
    entered = [
        f"- {k.replace('_',' ')}: {v['value']} {v['unit']} ({v['status']})"
        for k, v in marker_status.items()
        if v['value'] is not None
    ]
    context_str = (
        f"Age: {context_data.get('age')}, Gender: {context_data.get('gender')}, "
        f"Smoking: {context_data.get('smoking_status')}, Alcohol: {context_data.get('alcohol_use')}, "
        f"Activity: {context_data.get('physical_activity')}, "
        f"Diabetes: {context_data.get('diabetes')}, Hypertension: {context_data.get('hypertension')}"
    )

    entered_block = "\n".join(entered) if entered else "No blood values entered."
    abnormal_block = "\n".join(abnormal) if abnormal else "No abnormal markers detected."
    pred_block = f"Overall Health Prediction: {request.prediction} (Confidence: {request.confidence}%)" if request.prediction else "Prediction not yet run."

    prompt = f"""You are a compassionate health assistant. A patient has shared their blood report and is experiencing symptoms. Analyze the results in context of their symptoms and provide a very brief response.

PATIENT CONTEXT:
{context_str}

ABNORMAL MARKERS:
{abnormal_block}

{pred_block}

PATIENT SYMPTOMS:
"{request.symptoms}"

CRITICAL INSTRUCTION: Your ENTIRE response MUST be extremely concise and no longer than 11 to 12 lines in total. Use brief bullet points. 

Please provide a structured response covering ONLY these 3 sections:

## Probable Link
(1-2 brief lines connecting symptoms to their blood report or context)

## Immediate Actions
(2-3 short bullet points on what to do right now for relief, including diet)

## Medical Advice
(1-2 brief lines on if/when to seek a doctor)

Keep the tone warm and non-alarming. Do not give a medical diagnosis. DO NOT exceed 12 lines total."""

    try:
        if gemini_model is None:
            raise HTTPException(status_code=503, detail="Gemini AI is not available. Check your API key.")
        response = gemini_model.generate_content(prompt)
        return {"analysis": response.text, "status": "success"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gemini error: {str(e)}")



# ── PDF Upload Endpoint ────────────────────────────────────────────────────
@app.post("/upload-report")
async def upload_report(file: UploadFile = File(...)):
    """
    Full PDF ingestion pipeline:
    1. Extract parameters via Gemini Vision
    2. Mask PII/PHI with presidio + regex
    3. Normalize parameters (ranges, LOINC, status)
    4. Map to BloodMarkers schema for auto-filling the form
    """
    if gemini_model is None:
        raise HTTPException(status_code=503, detail="Gemini AI is not available. Check your API key.")

    filename = file.filename or ""
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    pdf_bytes = await file.read()
    if len(pdf_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(pdf_bytes) > 20 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File too large. Maximum size is 20 MB.")

    try:
        # Stage 1: Extract via Gemini Vision
        extraction = pdf_extractor.extract(pdf_bytes, gemini_model)
        raw_params  = extraction.get("parameters", [])
        raw_header  = extraction.get("header", {})
        page_count  = extraction.get("page_count", 1)
        extr_errors = extraction.get("extraction_errors", [])

        if not raw_params:
            raise HTTPException(
                status_code=422,
                detail="No lab parameters could be extracted from this PDF. "
                       "Please ensure it is a valid lab report."
            )

        # Stage 2: Mask PII
        masked_header, masked_pdf_bytes = phi_masker.mask(pdf_bytes, raw_header)

        # Stage 3: Normalize parameters
        normalized = parameter_normalizer.normalize(raw_params)

        # Stage 4: Map to BloodMarkers schema
        # report_display_meta contains raw (pre-conversion) value/unit/lo/hi per field
        # — exactly what was printed on the report, no defaults imposed.
        blood_markers_dict, unmapped, report_type, report_display_meta = schema_mapper.map_to_schema(normalized)

        filled_count = sum(1 for v in blood_markers_dict.values() if v is not None)

        return {
            "blood_markers":     blood_markers_dict,
            "raw_parameters":    normalized,
            "unmapped_tests":    unmapped,
            "masked_header":     masked_header,
            "masked_pdf_b64":    base64.b64encode(masked_pdf_bytes).decode("utf-8"),
            "report_type":       report_type,
            "page_count":        page_count,
            "filled_cbc_fields": filled_count,
            "extraction_errors": extr_errors,
            "report_ranges":     report_display_meta,
        }

    except Exception as e:
        import traceback
        err_msg = str(e)
        if isinstance(e, HTTPException):
            err_msg = e.detail

        with open(os.path.join(BASE, 'output.txt'), 'a') as f:
            f.write(f"\n--- {filename} ---\n")
            f.write(f"ERROR: {err_msg}\n")
            f.write(traceback.format_exc())
            f.write("-" * 40 + "\n")
        
        if isinstance(e, HTTPException):
            raise e
        if isinstance(e, ValueError):
            raise HTTPException(status_code=422, detail=str(e))
        if isinstance(e, RuntimeError):
            raise HTTPException(status_code=502, detail=str(e))
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")
