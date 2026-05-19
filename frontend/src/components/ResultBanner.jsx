import React from 'react'

export default function ResultBanner({ result }) {
  const healthy = result.prediction === 'Healthy'
  const color   = healthy ? 'var(--success)' : 'var(--danger)'
  const bg      = healthy ? 'var(--success-bg)' : 'var(--danger-bg)'
  const anim    = healthy ? 'pulse-glow 2.5s ease-in-out infinite' : 'pulse-glow-danger 2.5s ease-in-out infinite'
  const emoji   = healthy ? '✅' : '⚠️'

  const allMarkers = Object.values(result.per_marker_status)
  const enteredMarkers = allMarkers.filter(m => m.status !== 'Missing' && m.value != null)
  const totalMarkers = enteredMarkers.length
  const abnormal = enteredMarkers
    .filter(m => m.status !== 'Normal').length

  return (
    <div className="glass-card animate-in"
      style={{ padding: '2rem', textAlign: 'center', border: `1px solid ${color}`, animation: anim, background: bg }}>

      <div style={{ fontSize: '3.5rem', lineHeight: 1, marginBottom: '0.6rem' }}>{emoji}</div>

      <h2 style={{
        fontFamily: 'var(--font-display)', fontSize: '2.6rem', fontWeight: 800,
        color, letterSpacing: '-0.02em', marginBottom: '0.4rem'
      }}>
        {result.prediction}
      </h2>

      <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', marginBottom: '1.2rem' }}>
        Model confidence:&nbsp;
        <span style={{ color, fontWeight: 700, fontSize: '1.15rem' }}>{result.confidence}%</span>
      </p>

      {/* Confidence bar */}
      <div style={{ background: 'rgba(255,255,255,0.06)', borderRadius: 99, height: 8, overflow: 'hidden', margin: '0 auto 1.2rem', maxWidth: 280 }}>
        <div style={{
          width: `${result.confidence}%`, height: '100%',
          background: `linear-gradient(90deg, ${color}, ${healthy ? '#6ee7b7' : '#fca5a5'})`,
          borderRadius: 99, transition: 'width 0.8s ease'
        }} />
      </div>

      {/* Summary pills */}
      <div style={{ display: 'flex', gap: '0.6rem', justifyContent: 'center', flexWrap: 'wrap' }}>
        <span style={{ background: 'rgba(255,255,255,0.06)', border: '1px solid var(--border-glass)', borderRadius: 20, padding: '0.3rem 0.85rem', fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
          {totalMarkers - abnormal} / {totalMarkers} markers normal
        </span>
        {abnormal > 0 && (
          <span style={{ background: 'var(--danger-bg)', border: '1px solid rgba(239,68,68,0.3)', borderRadius: 20, padding: '0.3rem 0.85rem', fontSize: '0.8rem', color: 'var(--danger)' }}>
            {abnormal} abnormal marker{abnormal > 1 ? 's' : ''}
          </span>
        )}
      </div>
    </div>
  )
}
