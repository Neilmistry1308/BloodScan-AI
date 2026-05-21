import React from 'react'
import html2pdf from 'html2pdf.js'

const REPORT_TYPE_LABELS = {
  'CBC': '🩸 CBC Panel',
  'Metabolic Panel': '🧪 Metabolic Panel',
  'Thyroid Panel': '🦋 Thyroid Panel',
  'Mixed': '📊 Multi-Panel Analysis',
}

export default function AISummary({ bloodMarkers, patientContext, prediction, confidence, markerImpacts = [], contextFlags = [], reportType = 'CBC', dietSuggestions = [] }) {
  let riskLevel = 'Low Risk'
  let riskColor = 'var(--success)'
  let riskBg = 'var(--success-bg)'

  if (prediction === 'Unhealthy') {
    if (confidence > 90) {
      riskLevel = 'Needs Attention'
      riskColor = 'var(--danger)'
      riskBg = 'var(--danger-bg)'
    } else if (confidence > 70) {
      riskLevel = 'Elevated Risk'
      riskColor = 'var(--warn)'
      riskBg = 'var(--warn-bg)'
    } else {
      riskLevel = 'Moderate Risk'
      riskColor = 'var(--warn)'
      riskBg = 'var(--warn-bg)'
    }
  } else {
    if (confidence < 70) {
      riskLevel = 'Moderate Risk'
      riskColor = 'var(--warn)'
      riskBg = 'var(--warn-bg)'
    }
  }

  const abnormalMarkers = markerImpacts.filter(m => m.entered && m.status !== 'Normal')
  const topConcerns = abnormalMarkers.slice(0, 4)
  const reportLabel = REPORT_TYPE_LABELS[reportType] || `📊 ${reportType}`

  const handleDownloadPDF = () => {
    const element = document.getElementById('printable-pdf-content')
    const opt = {
      margin:       [0.5, 0.5],
      filename:     `BloodScan_Report_${new Date().toISOString().split('T')[0]}.pdf`,
      image:        { type: 'jpeg', quality: 0.98 },
      html2canvas:  { 
        scale: 2, 
        useCORS: true, 
        letterRendering: true,
        backgroundColor: '#ffffff'
      },
      jsPDF:        { unit: 'in', format: 'letter', orientation: 'portrait' },
      pagebreak:    { mode: ['avoid-all', 'css', 'legacy'] }
    }
    
    // Make the printable content visible temporarily
    element.style.display = 'block'
    
    html2pdf().set(opt).from(element).save().then(() => {
      element.style.display = 'none'
    })
  }

  return (
    <div className="animate-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
      
      {/* Header with Export Button */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
        <h2 style={{ fontFamily: 'var(--font-display)', fontSize: '1.2rem', fontWeight: 700, color: 'var(--text-primary)' }}>
          Health Overview
        </h2>
        <button 
          onClick={handleDownloadPDF}
          className="btn-primary" 
          style={{ padding: '0.5rem 1rem', fontSize: '0.85rem', borderRadius: 'var(--radius-sm)', gap: '0.5rem' }}
        >
          📥 Export PDF Summary
        </button>
      </div>

      {/* Screen Version (Always Dark/Glass themed) */}
      <div id="screen-summary-content" style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(380px, 1fr))', gap: '1.2rem' }}>
          
          <div className="glass-card" style={{ padding: '2rem', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
            <p className="section-label">AI Assessment</p>
            <div style={{
              display: 'inline-flex', alignItems: 'center', gap: '0.4rem',
              padding: '0.3rem 0.7rem', background: 'rgba(99,102,241,0.08)',
              borderRadius: 'var(--radius-sm)', fontSize: '0.75rem', color: 'var(--accent)',
              fontWeight: 600, marginBottom: '1rem', alignSelf: 'flex-start',
            }}>
              {reportLabel}
            </div>
            
            {/* BMI Display */}
            {patientContext.bmi && (
              <div style={{ marginBottom: '1rem', padding: '0.8rem', background: 'var(--bg-input)', borderRadius: 'var(--radius-sm)' }}>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '0.2rem' }}>Body Mass Index (BMI)</p>
                <div style={{ display: 'flex', alignItems: 'baseline', gap: '0.5rem' }}>
                  <span style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--text-primary)' }}>{patientContext.bmi}</span>
                  <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--accent2)' }}>
                    {patientContext.bmi < 18.5 ? 'Underweight' : patientContext.bmi < 25 ? 'Normal' : patientContext.bmi < 30 ? 'Overweight' : 'Obese'}
                  </span>
                </div>
              </div>
            )}

            <div style={{ margin: '0.5rem 0 1.5rem' }}>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>Risk Level</p>
              <div style={{ display: 'inline-block', padding: '0.5rem 1rem', background: riskBg, color: riskColor, borderRadius: 'var(--radius-sm)', fontWeight: 700, fontSize: '1.1rem' }}>
                {riskLevel}
              </div>
            </div>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Model Confidence</p>
                <span style={{ fontWeight: 700, color: 'var(--text-primary)' }}>{confidence}%</span>
              </div>
              <div style={{ width: '100%', height: 8, background: 'var(--bg-input)', borderRadius: 4, overflow: 'hidden' }}>
                <div style={{ width: `${confidence}%`, height: '100%', background: 'linear-gradient(90deg, var(--accent), var(--accent2))', borderRadius: 4 }} />
              </div>
            </div>
          </div>

          <div className="glass-card" style={{ padding: '2rem', display: 'flex', flexDirection: 'column' }}>
            <p className="section-label">Top Health Concerns</p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', marginTop: '1rem', flex: 1 }}>
              {topConcerns.length > 0 ? topConcerns.map((m, i) => (
                <div key={i} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.8rem', background: 'var(--bg-input)', borderRadius: 'var(--radius-sm)' }}>
                  <div style={{ flex: 1, marginRight: '1rem' }}>
                    <p style={{ fontWeight: 600, fontSize: '0.9rem', color: 'var(--text-primary)' }}>{m.name}</p>
                    <p style={{ fontSize: '0.72rem', color: 'var(--danger)' }}>{m.status?.replace(/_/g, ' ')}</p>
                  </div>
                  <div style={{ textAlign: 'right', flexShrink: 0 }}>
                    <p style={{ fontWeight: 700, fontSize: '0.95rem' }}>{m.value} <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>{m.unit}</span></p>
                    <p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Normal: {m.range}</p>
                  </div>
                </div>
              )) : (
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--success)', background: 'var(--success-bg)', padding: '1rem', borderRadius: 'var(--radius-sm)' }}>
                  <span>✅</span>
                  <span style={{ fontSize: '0.85rem', fontWeight: 600 }}>No major abnormal markers detected.</span>
                </div>
              )}
            </div>
          </div>
        </div>

        <div className="glass-card" style={{ padding: '2rem' }}>
          <p className="section-label">Key Insights & Context Alerts</p>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginTop: '1rem' }}>
            {contextFlags.length > 0 ? contextFlags.map((flag, i) => (
              <div key={i} style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
                <div style={{ width: 32, height: 32, borderRadius: 8, background: 'var(--warn-bg)', color: 'var(--warn)', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>⚠️</div>
                <div><p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>{flag}</p></div>
              </div>
            )) : <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>No immediate alerts based on patient context.</p>}
          </div>
        </div>
      </div>

      {/* Printable Version (Hidden, optimized for PDF) */}
      <div id="printable-pdf-content" style={{ 
        display: 'none', 
        width: '100%', 
        padding: '20px', 
        background: '#ffffff', 
        color: '#000000',
        fontFamily: 'Arial, sans-serif'
      }}>
        <div style={{ borderBottom: '2px solid #6366f1', paddingBottom: '15px', marginBottom: '25px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <h1 style={{ color: '#6366f1', margin: 0, fontSize: '24px' }}>BloodScan AI Summary</h1>
            <p style={{ margin: '5px 0 0', color: '#666', fontSize: '12px' }}>Personalized Clinical Report · {new Date().toLocaleDateString()}</p>
          </div>
          <div style={{ textAlign: 'right' }}>
            <p style={{ margin: 0, fontWeight: 'bold' }}>Patient Analysis</p>
            <p style={{ margin: '2px 0 0', fontSize: '12px' }}>{patientContext.age}y · {patientContext.gender}</p>
          </div>
        </div>

        <div style={{ marginBottom: '30px' }}>
          <h2 style={{ fontSize: '18px', borderLeft: '4px solid #6366f1', paddingLeft: '10px', marginBottom: '15px' }}>Assessment</h2>
          <div style={{ display: 'flex', gap: '20px' }}>
            <div style={{ flex: 1, padding: '15px', border: '1px solid #ddd', borderRadius: '8px' }}>
              <p style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>Overall Status</p>
              <p style={{ fontSize: '18px', fontWeight: 'bold', color: prediction === 'Healthy' ? '#16a34a' : '#dc2626', margin: 0 }}>
                {prediction} ({confidence}% Confidence)
              </p>
            </div>
            {patientContext.bmi && (
              <div style={{ flex: 1, padding: '15px', border: '1px solid #ddd', borderRadius: '8px' }}>
                <p style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>Body Mass Index</p>
                <p style={{ fontSize: '16px', fontWeight: 'bold', margin: 0 }}>
                  {patientContext.bmi} ({patientContext.bmi < 18.5 ? 'Underweight' : patientContext.bmi < 25 ? 'Normal' : patientContext.bmi < 30 ? 'Overweight' : 'Obese'})
                </p>
              </div>
            )}
            <div style={{ flex: 1, padding: '15px', border: '1px solid #ddd', borderRadius: '8px' }}>
              <p style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>Report Type</p>
              <p style={{ fontSize: '16px', fontWeight: 'bold', margin: 0 }}>{reportType}</p>
            </div>
          </div>
        </div>

        {topConcerns.length > 0 && (
          <div style={{ marginBottom: '30px' }}>
            <h2 style={{ fontSize: '18px', borderLeft: '4px solid #dc2626', paddingLeft: '10px', marginBottom: '15px' }}>Abnormal Markers</h2>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
              <thead>
                <tr style={{ backgroundColor: '#f8fafc', borderBottom: '1px solid #ddd' }}>
                  <th style={{ padding: '10px', textAlign: 'left' }}>Marker</th>
                  <th style={{ padding: '10px', textAlign: 'center' }}>Value</th>
                  <th style={{ padding: '10px', textAlign: 'center' }}>Range</th>
                  <th style={{ padding: '10px', textAlign: 'right' }}>Status</th>
                </tr>
              </thead>
              <tbody>
                {topConcerns.map((m, i) => (
                  <tr key={i} style={{ borderBottom: '1px solid #eee' }}>
                    <td style={{ padding: '10px', fontWeight: 'bold' }}>{m.name}</td>
                    <td style={{ padding: '10px', textAlign: 'center' }}>{m.value} {m.unit}</td>
                    <td style={{ padding: '10px', textAlign: 'center', color: '#666' }}>{m.range}</td>
                    <td style={{ padding: '10px', textAlign: 'right', color: '#dc2626', fontWeight: 'bold' }}>{m.status?.replace(/_/g, ' ')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        <div style={{ marginBottom: '30px', pageBreakInside: 'avoid' }}>
          <h2 style={{ fontSize: '18px', borderLeft: '4px solid #6366f1', paddingLeft: '10px', marginBottom: '15px' }}>Diet & Nutrition Explanations</h2>
          {dietSuggestions.length > 0 ? dietSuggestions.map((s, i) => (
            <div key={i} style={{ padding: '15px', border: '1px solid #eee', borderRadius: '8px', marginBottom: '15px', pageBreakInside: 'avoid' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                <p style={{ fontWeight: 'bold', margin: 0 }}>{s.marker} ({s.status})</p>
              </div>
              <p style={{ fontSize: '12px', lineHeight: 1.5, margin: '0 0 12px 0', color: '#333' }}>{s.explanation}</p>
              <div style={{ display: 'flex', gap: '20px' }}>
                <div style={{ flex: 1 }}>
                  <p style={{ fontSize: '11px', fontWeight: 'bold', color: '#16a34a', margin: '0 0 5px 0' }}>✓ INCREASE</p>
                  <p style={{ fontSize: '12px', margin: 0 }}>{s.eat_more.join(', ')}</p>
                </div>
                <div style={{ flex: 1 }}>
                  <p style={{ fontSize: '11px', fontWeight: 'bold', color: '#dc2626', margin: '0 0 5px 0' }}>✗ LIMIT</p>
                  <p style={{ fontSize: '12px', margin: 0 }}>{s.avoid.join(', ')}</p>
                </div>
              </div>
            </div>
          )) : <p style={{ fontSize: '12px' }}>All markers are normal. Maintain a balanced diet.</p>}
        </div>

        <div style={{ marginTop: '40px', paddingTop: '15px', borderTop: '1px solid #ddd', textAlign: 'center' }}>
          <p style={{ fontSize: '10px', color: '#999', fontStyle: 'italic', margin: 0 }}>
            Disclaimer: This AI-generated report is for informational purposes only and is not a clinical diagnosis. 
            Always consult your physician before making medical or dietary decisions.
          </p>
        </div>
      </div>
    </div>
  )
}
