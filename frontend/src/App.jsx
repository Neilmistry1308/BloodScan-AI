import React, { useState, useEffect } from 'react'
import axios from 'axios'
import PatientContextPanel    from './components/PatientContextPanel'
import BMIPanel               from './components/BMIPanel'
import BloodReportForm        from './components/BloodReportForm'
import ResultBanner           from './components/ResultBanner'
import PdfUploadBlock         from './components/PdfUploadBlock'
// Import pages/components that we will create/refactor shortly
import AISummary              from './components/AISummary'
import BiomarkerAnalysisPage  from './components/BiomarkerAnalysisPage'
import DietSuggestions        from './components/DietSuggestions'

const DEFAULT_CTX = {
  age: 30, gender: 'Male', smoking_status: 'Never',
  alcohol_use: 'None', physical_activity: 'Moderate',
  diabetes: false, hypertension: false,
  height: 170, weight: 70, bmi: 24.2
}
const DEFAULT_BLOOD = {}

export default function App() {
  const [theme, setTheme] = useState('light')
  const [currentPage, setCurrentPage] = useState('upload') // upload, summary, biomarkers, diet
  
  const [ctx,    setCtx]    = useState(DEFAULT_CTX)
  const [blood,  setBlood]  = useState(DEFAULT_BLOOD)
  const [symptoms, setSymptoms] = useState('') // Moved from SymptomChecker
  
  const [result, setResult] = useState(null)
  const [symptomAnalysis, setSymptomAnalysis] = useState(null)
  const [reportRanges, setReportRanges] = useState(null)  // {schema_field: {unit, lo, hi}} from uploaded PDF

  const [loading,setLoading]= useState(false)
  const [error,  setError]  = useState('')

  // Toggle Dark Mode
  useEffect(() => {
    if (theme === 'dark') {
      document.documentElement.classList.add('dark')
    } else {
      document.documentElement.classList.remove('dark')
    }
  }, [theme])

  const toggleTheme = () => setTheme(prev => prev === 'light' ? 'dark' : 'light')

  const handlePdfExtracted = (extractedBlood, rawParams, header, reportRangesFromPdf) => {
    // Only merge non-null values from this PDF — preserves previously entered/uploaded data
    setBlood(prev => {
      const merged = { ...prev }
      for (const [key, val] of Object.entries(extractedBlood)) {
        if (val !== null && val !== undefined) {
          merged[key] = val
        }
      }
      return merged
    })

    // Merge report_ranges (schema_field → {unit, lo, hi}) from this PDF
    // Later uploads win for the same field
    if (reportRangesFromPdf && Object.keys(reportRangesFromPdf).length > 0) {
      setReportRanges(prev => ({ ...(prev || {}), ...reportRangesFromPdf }))
    }

    // Update patient context with age and gender if available
    if (header) {
      setCtx(prev => {
        let newCtx = { ...prev };
        
        if (header.age) {
          const parsedAge = parseInt(header.age.toString().replace(/[^0-9]/g, ''), 10);
          if (!isNaN(parsedAge)) newCtx.age = parsedAge;
        } else if (header.dob) {
          // Fallback: estimate age from DOB if age isn't explicitly extracted
          const birthYearMatch = header.dob.match(/\b(19|20)\d{2}\b/);
          if (birthYearMatch) {
            const currentYear = new Date().getFullYear();
            newCtx.age = currentYear - parseInt(birthYearMatch[0], 10);
          }
        }
        
        if (header.gender) {
          const g = header.gender.toLowerCase();
          if (g.includes('female')) {
            newCtx.gender = 'Female';
          } else if (g.includes('male')) {
            newCtx.gender = 'Male';
          }
        }
        
        return newCtx;
      });
    }
  }

  const handleAnalyze = async () => {
    setError(''); setResult(null); setSymptomAnalysis(null); setLoading(true)
    try {
      const payload = {
        blood_markers:   blood,
        patient_context: {
          age:               ctx.age,
          gender:            ctx.gender,
          smoking_status:    ctx.smoking_status,
          alcohol_use:       ctx.alcohol_use,
          physical_activity: ctx.physical_activity,
          diabetes:          ctx.diabetes,
          hypertension:      ctx.hypertension,
          height:            ctx.height,
          weight:            ctx.weight,
          bmi:               ctx.bmi,
        },
        // Pass report_ranges from the uploaded PDF so displayed units/ranges match the report
        report_ranges: reportRanges || undefined,
      }
      
      // Main Prediction
      const { data } = await axios.post('/api/predict', payload)
      setResult(data)
      
      // Symptom Check & AI Summary (Parallel)
      const requests = []

      if (symptoms.trim()) {
        requests.push(
          axios.post('/api/symptom-check', {
            symptoms,
            blood_markers: blood,
            patient_context: payload.patient_context,
            prediction: data.prediction,
            confidence: data.confidence,
            report_ranges: reportRanges || undefined,
          }).then(res => setSymptomAnalysis(res.data.analysis)).catch(err => console.error("Symptom check failed", err))
        )
      }

      await Promise.all(requests)

      // Move to Summary Page automatically
      setCurrentPage('summary')
      
    } catch (e) {
      setError(e.response?.data?.detail || 'Could not connect to the backend. Make sure the server is running.')
    } finally {
      setLoading(false)
    }
  }

  const navPages = [
    { id: 'upload', label: '1. Input Data' },
    { id: 'summary', label: '2. Health Summary' },
    { id: 'biomarkers', label: '3. Biomarkers' },
    { id: 'diet', label: '4. Lifestyle & Actions' },
  ]

  return (
    <div style={{ minHeight: '100vh', padding: '0 0 4rem' }}>

      {/* ── Header ─────────────────────────────────────────── */}
      <header style={{
        padding: '1.5rem 2rem', display: 'flex', alignItems: 'center',
        justifyContent: 'space-between', borderBottom: '1px solid var(--border-glass)',
        backdropFilter: 'blur(20px)', position: 'sticky', top: 0, zIndex: 100,
        background: 'var(--bg-glass)'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.7rem' }}>
          <div style={{
            width: 38, height: 38, borderRadius: 10,
            background: 'linear-gradient(135deg,#6366f1,#22d3ee)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: '1.2rem', boxShadow: '0 0 18px var(--accent-glow)'
          }}>🩸</div>
          <div>
            <h1 style={{ fontFamily: 'var(--font-display)', fontSize: '1.1rem', fontWeight: 700, color: 'var(--text-primary)', lineHeight: 1 }}>
              BloodScan <span style={{ color: 'var(--accent)' }}>AI</span>
            </h1>
            <p style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: 2 }}>CBC Health Predictor</p>
          </div>
        </div>
        
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--success)', display: 'inline-block', boxShadow: '0 0 8px var(--success-glow)' }} />
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>XGBoost Active</span>
          </div>
          <button className="theme-toggle" onClick={toggleTheme} aria-label="Toggle Theme">
            {theme === 'light' ? '🌙' : '☀️'}
          </button>
        </div>
      </header>

      {/* ── Navigation Tabs ────────────────────────────────── */}
      <div style={{ borderBottom: '1px solid var(--border-glass)', background: 'var(--bg-surface)', padding: '0 2rem', overflowX: 'auto' }}>
        <div style={{ display: 'flex', gap: '0.5rem', maxWidth: 1200, margin: '0 auto' }}>
          {navPages.map(page => (
            <button 
              key={page.id}
              className={`nav-tab ${currentPage === page.id ? 'active' : ''}`}
              onClick={() => setCurrentPage(page.id)}
              disabled={page.id !== 'upload' && !result}
            >
              {page.label}
            </button>
          ))}
        </div>
      </div>

      {/* ── Hero (Only show on Upload page) ────────────────── */}
      {currentPage === 'upload' && (
        <div className="animate-in" style={{ textAlign: 'center', padding: '3rem 1rem 2rem' }}>
          <p style={{ fontSize: '0.75rem', fontWeight: 600, letterSpacing: '0.15em', textTransform: 'uppercase', color: 'var(--accent2)', marginBottom: '0.7rem' }}>
            Powered by NHANES Data · XGBoost
          </p>
          <h2 style={{
            fontFamily: 'var(--font-display)', fontSize: 'clamp(1.8rem, 5vw, 3rem)',
            fontWeight: 800, letterSpacing: '-0.03em', lineHeight: 1.1,
            background: 'linear-gradient(135deg, #f0f4ff 30%, #6366f1 80%)',
            WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent',
            marginBottom: '0.8rem'
          }}>
            AI Blood Report Analysis
          </h2>
          <p style={{ color: 'var(--text-secondary)', maxWidth: 520, margin: '0 auto', lineHeight: 1.6, fontSize: '0.95rem' }}>
            Upload your blood report, enter your lifestyle details, and describe any symptoms.
            Our AI provides a personalized health breakdown.
          </p>
        </div>
      )}

      {/* ── Main content ────────────────────────────────────── */}
      <main style={{ maxWidth: 1200, margin: '2rem auto 0', padding: '0 1.5rem', display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>

        {/* ── PAGE 1: Upload & Input ──────────────────────── */}
        {currentPage === 'upload' && (
          <div className="animate-in">
            {/* PDF Upload Block (Full Width) */}
            <div style={{ marginBottom: '2rem' }}>
              <PdfUploadBlock onExtracted={handlePdfExtracted} />
            </div>

            <div id="manual-entry-form" style={{ display: 'grid', gridTemplateColumns: '320px 1fr', gap: '1.2rem', alignItems: 'start' }}>
              
              {/* Left Column: Context & Symptoms */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
                <PatientContextPanel ctx={ctx} setCtx={setCtx} />
                <BMIPanel ctx={ctx} setCtx={setCtx} />
                
                {/* Symptom Input (Moved here) */}
                <div className="glass-card" style={{ padding: '1.4rem' }}>
                  <p className="section-label">Optional</p>
                  <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.3rem' }}>
                    Current Symptoms
                  </h3>
                  <p style={{ fontSize: '0.77rem', color: 'var(--text-muted)', marginBottom: '0.8rem' }}>
                    Describe anything you're feeling right now (e.g. fatigue, headaches).
                  </p>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem', marginBottom: '0.8rem' }}>
                    {['Fatigue', 'Headache', 'Fever', 'Nausea', 'Dizziness'].map(sym => (
                      <button key={sym} type="button" 
                        onClick={() => setSymptoms(prev => prev ? `${prev}, ${sym}` : sym)}
                        style={{
                          padding: '0.2rem 0.6rem', fontSize: '0.7rem', borderRadius: '12px',
                          border: '1px solid var(--border-focus)', background: 'var(--bg-input)',
                          color: 'var(--text-secondary)', cursor: 'pointer', transition: 'var(--transition)'
                        }}
                        onMouseEnter={e => e.currentTarget.style.borderColor = 'var(--accent)'}
                        onMouseLeave={e => e.currentTarget.style.borderColor = 'var(--border-focus)'}
                      >
                        + {sym}
                      </button>
                    ))}
                  </div>
                  <textarea
                    value={symptoms}
                    onChange={e => setSymptoms(e.target.value)}
                    placeholder="e.g. I have a severe headache and feel dizzy..."
                    rows={4}
                    className="form-textarea"
                  />
                </div>
              </div>

              {/* Right Column: Blood Form */}
              <BloodReportForm values={blood} setValues={setBlood} reportRanges={reportRanges} setReportRanges={setReportRanges} />
            </div>

            {/* Analyze button */}
            <div style={{ display: 'flex', justifyContent: 'center', flexDirection: 'column', alignItems: 'center', gap: '0.8rem', marginTop: '2rem' }}>
              <button className="btn-primary" style={{ minWidth: 240, fontSize: '1.1rem', padding: '1rem 2.5rem' }}
                onClick={handleAnalyze} disabled={loading}>
                {loading
                  ? <><div className="spinner" /> Analyzing ...</>
                  : '🔬 Analyze Health Data'}
              </button>
              {error && (
                <div style={{ background: 'var(--danger-bg)', border: '1px solid rgba(239,68,68,0.3)', borderRadius: 'var(--radius-sm)', padding: '0.7rem 1.2rem', color: 'var(--danger)', fontSize: '0.85rem', maxWidth: 500, textAlign: 'center' }}>
                  ⚠️ {error}
                </div>
              )}
            </div>
          </div>
        )}

        {/* ── PAGE 2: AI Health Summary ────────────────────── */}
        {currentPage === 'summary' && result && (
          <div className="animate-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
            <ResultBanner result={result} />
            <AISummary 
              bloodMarkers={blood}
              patientContext={ctx}
              prediction={result.prediction}
              confidence={result.confidence}
              markerImpacts={result.marker_impacts}
              contextFlags={result.context_flags}
              reportType={result.report_type_used || 'CBC'}
              dietSuggestions={result.diet_suggestions || []}
            />
          </div>
        )}

        {/* ── PAGE 3: Biomarker Analysis ───────────────────── */}
        {currentPage === 'biomarkers' && result && (
          <div className="animate-in">
            <BiomarkerAnalysisPage 
              markerImpacts={result.marker_impacts} 
              markerStatus={result.per_marker_status} 
              bloodMarkers={blood} 
            />
          </div>
        )}


        {/* ── PAGE 4: Diet & Nutrition ─────────────────────── */}
        {currentPage === 'diet' && result && (
          <div className="animate-in">
            <DietSuggestions suggestions={result.diet_suggestions} />
          </div>
        )}

      </main>

      {/* ── Footer ─────────────────────────────────────────── */}
      <footer style={{ textAlign: 'center', padding: '2rem', marginTop: '2rem', color: 'var(--text-muted)', fontSize: '0.75rem', borderTop: '1px solid var(--border-glass)' }}>
        BloodScan AI · Trained on NHANES CBC Data · For informational purposes only — not a medical diagnosis
      </footer>

      {/* ── Responsive media queries ─────────── */}
      <style>{`
        @media (max-width: 900px) {
          main > div > div { grid-template-columns: 1fr !important; }
        }
      `}</style>
    </div>
  )
}
