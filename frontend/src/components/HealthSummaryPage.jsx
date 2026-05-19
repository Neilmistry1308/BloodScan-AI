import React from 'react'
import ResultBanner from './ResultBanner'

export default function HealthSummaryPage({ result }) {
  if (!result) return null;

  const getRiskLevel = (score) => {
    if (score < 0.25) return { label: 'Low Risk', color: 'var(--success)', bg: 'var(--success-bg)' }
    if (score < 0.6) return { label: 'Moderate Risk', color: 'var(--warn)', bg: 'var(--warn-bg)' }
    return { label: 'Elevated Risk', color: 'var(--danger)', bg: 'var(--danger-bg)' }
  }

  const risk = getRiskLevel(result.rule_score)

  return (
    <div className="animate-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <ResultBanner result={result} />
      
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.5rem' }}>
        <div className="glass-card" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center' }}>
          <p className="section-label">Risk Level</p>
          <div style={{ background: risk.bg, color: risk.color, padding: '0.8rem 1.8rem', borderRadius: 100, fontWeight: 700, fontSize: '1.25rem', marginTop: '0.5rem' }}>
            {risk.label}
          </div>
        </div>

        <div className="glass-card" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center' }}>
          <p className="section-label">Confidence Score</p>
          <div style={{ fontSize: '3rem', fontWeight: 800, color: 'var(--text-primary)', lineHeight: 1, marginTop: '0.5rem' }}>
            {result.confidence}%
          </div>
        </div>
      </div>

      <div className="glass-card" style={{ padding: '1.8rem' }}>
        <p className="section-label">Key Health Concerns</p>
        {result.override_reason ? (
           <p style={{ color: 'var(--danger)', fontWeight: 600, padding: '1.2rem', background: 'var(--danger-bg)', borderRadius: 'var(--radius-sm)', border: '1px solid rgba(239,68,68,0.2)' }}>
             🚨 {result.override_reason}
           </p>
        ) : (
           <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>✅ No immediate critical concerns detected by the AI model based on your blood markers.</p>
        )}

        {result.context_flags && result.context_flags.length > 0 && (
          <div style={{ marginTop: '1.8rem' }}>
            <p style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '0.8rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Immediate Alerts</p>
            <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
              {result.context_flags.map((flag, i) => (
                <li key={i} style={{ display: 'flex', alignItems: 'center', gap: '1rem', padding: '1rem', background: 'var(--bg-input)', borderRadius: 'var(--radius-sm)', fontSize: '0.95rem', color: 'var(--text-secondary)' }}>
                  <span style={{ fontSize: '1.2rem' }}>⚠️</span> {flag}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  )
}
