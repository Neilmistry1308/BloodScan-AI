import React, { useState } from 'react'
import axios from 'axios'

const COMMON_SYMPTOMS = [
  'Headache', 'Fatigue and weakness', 'Dizziness', 'Shortness of breath',
  'Fever', 'Chest pain', 'Nausea', 'Joint pain', 'Skin rash', 'Hair loss',
  'Frequent infections', 'Bruising easily', 'Pale skin', 'Swollen lymph nodes',
]

export default function SymptomChecker({ bloodMarkers, patientContext, prediction, confidence }) {
  const [symptoms, setSymptoms] = useState('')
  const [analysis, setAnalysis] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const addSymptom = (s) => {
    setSymptoms(prev => prev ? `${prev}, ${s}` : s)
  }

  const handleCheck = async () => {
    if (!symptoms.trim()) return
    setError(''); setAnalysis(null); setLoading(true)
    try {
      const { data } = await axios.post('/api/symptom-check', {
        symptoms,
        blood_markers: bloodMarkers,
        patient_context: patientContext,
        prediction,
        confidence,
      })
      setAnalysis(data.analysis)
    } catch (e) {
      setError(e.response?.data?.detail || 'Symptom analysis failed. Check backend connection.')
    } finally {
      setLoading(false)
    }
  }

  // Simple markdown-ish renderer
  const renderMarkdown = (text) => {
    if (!text) return null
    return text.split('\n').map((line, i) => {
      if (line.startsWith('## ')) return (
        <h4 key={i} style={{ fontFamily: 'var(--font-display)', fontSize: '0.92rem', fontWeight: 700, color: 'var(--accent2)', margin: '1.1rem 0 0.4rem', borderBottom: '1px solid rgba(34,211,238,0.2)', paddingBottom: '0.3rem' }}>
          {line.replace('## ', '')}
        </h4>
      )
      if (line.startsWith('**') && line.endsWith('**')) return (
        <p key={i} style={{ fontWeight: 700, color: '#f0f4ff', margin: '0.6rem 0 0.2rem', fontSize: '0.85rem' }}>{line.replace(/\*\*/g, '')}</p>
      )
      if (line.startsWith('- ') || line.startsWith('* ')) return (
        <div key={i} style={{ display: 'flex', gap: '0.5rem', margin: '0.18rem 0', paddingLeft: '0.5rem' }}>
          <span style={{ color: 'var(--accent)', flexShrink: 0 }}>•</span>
          <span style={{ fontSize: '0.82rem', color: '#94a3b8', lineHeight: 1.6 }}>{line.replace(/^[-*] /, '').replace(/\*\*/g, '')}</span>
        </div>
      )
      if (line.trim() === '') return <div key={i} style={{ height: 4 }} />
      return <p key={i} style={{ fontSize: '0.83rem', color: '#94a3b8', lineHeight: 1.7, margin: '0.15rem 0' }}>{line.replace(/\*\*/g, '')}</p>
    })
  }

  return (
    <div className="glass-card animate-in" style={{ padding: '1.4rem' }}>
      <p className="section-label">Symptom Checker</p>
      <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.3rem' }}>
        What Are You Experiencing?
      </h3>
      <p style={{ fontSize: '0.77rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
        Describe your symptoms and our AI will explain possible causes based on your blood report and suggest solutions.
      </p>

      {/* Quick symptom chips */}
      <div style={{ marginBottom: '0.8rem' }}>
        <p style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginBottom: '0.4rem', fontWeight: 500 }}>Quick add:</p>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem' }}>
          {COMMON_SYMPTOMS.map(s => (
            <button key={s} onClick={() => addSymptom(s)}
              style={{
                padding: '0.22rem 0.65rem', borderRadius: 20, fontSize: '0.72rem',
                border: '1px solid var(--border-glass)', background: 'transparent',
                color: 'var(--text-secondary)', cursor: 'pointer', transition: 'all 0.2s',
              }}
              onMouseEnter={e => { e.target.style.borderColor = 'var(--accent)'; e.target.style.color = 'var(--accent)' }}
              onMouseLeave={e => { e.target.style.borderColor = 'var(--border-glass)'; e.target.style.color = 'var(--text-secondary)' }}>
              {s}
            </button>
          ))}
        </div>
      </div>

      {/* Text area */}
      <textarea
        id="symptom-input"
        value={symptoms}
        onChange={e => setSymptoms(e.target.value)}
        placeholder="e.g. I have a severe headache, feel dizzy, and very tired. I also have pale skin..."
        rows={3}
        style={{
          width: '100%', background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border-glass)',
          borderRadius: 10, color: 'var(--text-primary)', fontFamily: 'var(--font-body)',
          fontSize: '0.875rem', padding: '0.75rem', outline: 'none', resize: 'vertical',
          transition: 'border-color 0.2s', marginBottom: '0.8rem', lineHeight: 1.6,
        }}
        onFocus={e => e.target.style.borderColor = 'var(--accent)'}
        onBlur={e => e.target.style.borderColor = 'var(--border-glass)'}
      />

      <button id="symptom-check-btn" onClick={handleCheck} disabled={loading || !symptoms.trim()}
        className="btn-primary" style={{ width: '100%', padding: '0.75rem' }}>
        {loading
          ? <><div className="spinner" style={{ width: 16, height: 16 }} /> Analyzing with Gemini AI ...</>
          : '🤖 Analyze My Symptoms'}
      </button>

      {error && (
        <div style={{ marginTop: '0.7rem', padding: '0.6rem 0.9rem', background: 'var(--danger-bg)', border: '1px solid rgba(239,68,68,0.25)', borderRadius: 8, color: 'var(--danger)', fontSize: '0.82rem' }}>
          ⚠ {error}
        </div>
      )}

      {/* Analysis result */}
      {analysis && (
        <div style={{ marginTop: '1.2rem', padding: '1rem 1.1rem', background: 'rgba(99,102,241,0.05)', border: '1px solid rgba(99,102,241,0.15)', borderRadius: 12 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.8rem' }}>
            <span style={{ fontSize: '1rem' }}>🤖</span>
            <span style={{ fontFamily: 'var(--font-display)', fontSize: '0.85rem', fontWeight: 700, color: 'var(--accent)' }}>Gemini AI Analysis</span>
            <span style={{ marginLeft: 'auto', fontSize: '0.7rem', color: 'var(--text-muted)' }}>gemini-2.5-flash</span>
          </div>
          <div style={{ maxHeight: 480, overflowY: 'auto', paddingRight: '0.3rem' }}>
            {renderMarkdown(analysis)}
          </div>
        </div>
      )}
    </div>
  )
}
