import React from 'react'

const REPORT_TYPE_LABELS = {
  'CBC': '🩸 CBC Panel',
  'Metabolic Panel': '🧪 Metabolic Panel',
  'Thyroid Panel': '🦋 Thyroid Panel',
  'Mixed': '📊 Multi-Panel Analysis',
}

export default function AISummary({ bloodMarkers, patientContext, prediction, confidence, markerImpacts = [], contextFlags = [], reportType = 'CBC' }) {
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

  return (
    <div className="animate-in" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(380px, 1fr))', gap: '1.2rem' }}>
      
      {/* Risk Level & Confidence Card */}
      <div className="glass-card" style={{ padding: '2rem', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
        <p className="section-label">AI Assessment</p>
        
        {/* Report Type Badge */}
        <div style={{
          display: 'inline-flex', alignItems: 'center', gap: '0.4rem',
          padding: '0.3rem 0.7rem', background: 'rgba(99,102,241,0.08)',
          borderRadius: 'var(--radius-sm)', fontSize: '0.75rem', color: 'var(--accent)',
          fontWeight: 600, marginBottom: '1rem', alignSelf: 'flex-start',
        }}>
          {reportLabel}
        </div>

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

      {/* Top Health Concerns */}
      <div className="glass-card" style={{ padding: '2rem', display: 'flex', flexDirection: 'column' }}>
        <p className="section-label">Top Health Concerns</p>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', marginTop: '1rem', flex: 1 }}>
          {topConcerns.length > 0 ? topConcerns.map((m, i) => (
            <div key={i} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.8rem', background: 'var(--bg-input)', borderRadius: 'var(--radius-sm)' }}>
              <div style={{ flex: 1, marginRight: '1rem' }}>
                <p style={{ fontWeight: 600, fontSize: '0.9rem', color: 'var(--text-primary)' }}>{m.name}</p>
                <p style={{ fontSize: '0.72rem', color: 'var(--danger)' }}>{m.status?.replace(/_/g, ' ')}</p>
                {m.interpretation && (
                  <p style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '0.2rem', lineHeight: 1.4 }}>
                    {m.interpretation.substring(0, 100)}{m.interpretation.length > 100 ? '...' : ''}
                  </p>
                )}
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

      {/* Key Insights & Context Alerts */}
      <div className="glass-card" style={{ padding: '2rem', gridColumn: '1 / -1' }}>
        <p className="section-label">Key Insights & Context Alerts</p>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginTop: '1rem' }}>
          
          {contextFlags.length > 0 ? contextFlags.map((flag, i) => (
            <div key={i} style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
              <div style={{ width: 32, height: 32, borderRadius: 8, background: 'var(--warn-bg)', color: 'var(--warn)', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>⚠️</div>
              <div>
                <p style={{ fontWeight: 600, fontSize: '0.95rem', color: 'var(--text-primary)', marginBottom: '0.2rem' }}>Context Alert</p>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>{flag}</p>
              </div>
            </div>
          )) : (
            <div style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
              <div style={{ width: 32, height: 32, borderRadius: 8, background: 'rgba(99,102,241,0.1)', color: 'var(--accent)', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>💡</div>
              <div>
                <p style={{ fontWeight: 600, fontSize: '0.95rem', color: 'var(--text-primary)', marginBottom: '0.2rem' }}>Analysis Complete</p>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                  Your lifestyle factors do not currently trigger any immediate health alerts. Review the <strong>Biomarkers</strong> tab for a detailed breakdown, or your <strong>Lifestyle & Actions</strong> for next steps.
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
