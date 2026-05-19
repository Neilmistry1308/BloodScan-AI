# 🩸 BloodScan AI — CBC Health Predictor

An AI-powered blood report analysis application that predicts health status from Complete Blood Count (CBC) data using machine learning, rule-based clinical logic, and generative AI.

---

## 🛠️ Tech Stack

### Backend

| Technology | Version | Purpose |
|---|---|---|
| **Python** | 3.x | Core backend language |
| **FastAPI** | latest | REST API framework for serving predictions and AI endpoints |
| **Uvicorn** | latest (with `standard` extras) | ASGI server to run the FastAPI application |
| **Pydantic** | (bundled with FastAPI) | Request/response validation and data schemas |
| **XGBoost** | latest | Gradient-boosted tree classifier for health prediction |
| **scikit-learn** | latest | Data preprocessing, train/test splitting, scaling, and evaluation metrics |
| **Pandas** | latest | Data wrangling and manipulation of NHANES datasets |
| **NumPy** | latest | Numerical computations and array operations |
| **Joblib** | latest | Serializing/deserializing the trained ML model and scaler |
| **pyreadstat** | latest | Reading SAS `.xpt` transport files (NHANES raw data) |
| **Google Generative AI** | latest | Gemini 2.5 Flash integration for symptom analysis and AI summaries |
| **python-multipart** | latest | Handling multipart form data in FastAPI |
| **PyMuPDF** | latest | PDF parsing, text extraction, and generating redacted/anonymized reports |
| **RapidFuzz** | latest | Fuzzy string matching for robust biomarker extraction from unstructured text |
| **Presidio Analyzer/Anonymizer** | latest | Detecting and redacting Personally Identifiable Information (PII) from reports |
| **spaCy** | latest | NLP engine powering Presidio's Named Entity Recognition (NER) for PII detection |

| **python-dotenv** | latest | Loading environment variables securely from a `.env` file |

### Frontend

| Technology | Version | Purpose |
|---|---|---|
| **React** | ^18.2.0 | Component-based UI framework |
| **Vite** | ^5.0.0 | Lightning-fast dev server and build tool |
| **@vitejs/plugin-react** | ^4.2.0 | Vite plugin enabling React Fast Refresh and JSX support |
| **Axios** | ^1.6.0 | HTTP client for API communication with the backend |
| **Recharts** | ^2.10.0 | Charting library for biomarker visualizations |
| **Vanilla CSS** | — | Custom styling with CSS variables, glassmorphism, and dark mode support |

### Data & ML Pipeline

| Technology | Purpose |
|---|---|
| **NHANES CBC Dataset** (`CBC_L.xpt`) | Real-world clinical training data from the National Health and Nutrition Examination Survey |
| **XGBoost Classifier** | Trained model for binary health classification (Healthy / Unhealthy) |
| **StandardScaler** (scikit-learn) | Feature normalization for consistent model inputs |
| **Rule-Based Clinical Engine** | Weighted marker deviation scoring with critical overrides and context penalties |
| **Hybrid Prediction** | Blends XGBoost model output with rule-based scores for clinically robust results |

### DevOps & Tooling

| Technology | Purpose |
|---|---|
| **npm** | Frontend dependency management and script runner |
| **pip** + **venv** | Backend dependency management and virtual environment isolation |
| **`run.py`** (Python) | One-click launcher that boots both backend and frontend servers in parallel |

### APIs & External Services

| Service | Model | Purpose |
|---|---|---|
| **Google Gemini AI** | `gemini-2.5-flash` | Generates natural-language symptom analysis and personalized health summaries |

---

## 🚀 Quick Start

1. **Set up API Keys**:
   Create a `.env` file in the `backend/` directory and add your Google Gemini API key:
   ```env
   GEMINI_KEY=your_gemini_api_key_here
   ```

2. **Run the Application**:
   ```bash
   python run.py
   ```

   This single command will:
   - Create a Python virtual environment (if needed)
   - Install backend dependencies
   - Install frontend dependencies
   - Start the FastAPI backend on `http://localhost:8000`
   - Start the Vite dev server on `http://localhost:5173`
   - Open the app in your browser

