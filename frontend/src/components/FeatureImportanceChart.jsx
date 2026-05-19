import React from 'react'

const STATUS_COLOR = {
  Normal:          '#10b981',
  Borderline_Low:  '#f59e0b',
  Borderline_High: '#f97316',
  Low:             '#3b82f6',
  High:            '#ef4444',
}

export default function FeatureImportanceChart({ impacts }) {
  if (!impacts?.length) return null

  // Filter only entered markers and sort them: abnormal first, then by impact_score
  const data = impacts
    .filter(d => d.entered && d.value !== null && d.range)
    .sort((a, b) => {
      const aAbnormal = a.status !== 'Normal' ? 1 : 0;
      const bAbnormal = b.status !== 'Normal' ? 1 : 0;
      if (aAbnormal !== bAbnormal) return bAbnormal - aAbnormal;
      return b.impact_score - a.impact_score;
    })

  if (data.length === 0) {
    return (
      <div className="glass-card animate-in" style={{ padding: '1.4rem' }}>
        <p className="section-label">Detailed Analysis</p>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>No markers entered to display ranges.</p>
      </div>
    )
  }

  return (
    <div className="glass-card animate-in" style={{ padding: '1.4rem' }}>
      <p className="section-label">Detailed Analysis</p>
      <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.3rem' }}>
        Biomarker Clinical Ranges
      </h3>
      <p style={{ fontSize: '0.77rem', color: 'var(--text-muted)', marginBottom: '1.8rem' }}>
        Visualizes exactly where your values fall relative to the clinical normal range. Shows top markers by importance.
      </p>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
        {data.map((d, i) => {
          const [loStr, hiStr] = d.range.split(' - ')
          const lo = parseFloat(loStr)
          const hi = parseFloat(hiStr)
          const band = hi - lo
          
          let pct = 20 + ((d.value - lo) / band) * 60;
          const displayPct = Math.max(2, Math.min(98, pct))
          const color = STATUS_COLOR[d.status] || '#10b981'

          return (
            <div key={i} style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end' }}>
                <div>
                  <span style={{ fontWeight: 600, color: 'var(--text-primary)', fontSize: '0.85rem' }}>{d.name}</span>
                  <span style={{ color: color, fontSize: '0.7rem', marginLeft: '0.6rem', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.05em' }}>{d.status.replace('_', ' ')}</span>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <span style={{ fontWeight: 700, color: '#fff', fontSize: '0.95rem' }}>{d.value}</span>
                  <span style={{ color: '#94a3b8', fontSize: '0.75rem', marginLeft: '0.2rem' }}>{d.unit}</span>
                </div>
              </div>

              {/* Range Track */}
              <div style={{ position: 'relative', height: 28, display: 'flex', alignItems: 'center', marginTop: '0.2rem' }}>
                {/* Background track */}
                <div style={{ position: 'absolute', left: 0, right: 0, height: 6, background: 'rgba(255,255,255,0.06)', borderRadius: 3 }} />
                
                {/* Normal Zone (20% to 80%) */}
                <div style={{ 
                  position: 'absolute', left: '20%', right: '20%', height: '100%', 
                  background: 'rgba(16, 185, 129, 0.12)', borderLeft: '1px solid rgba(16,185,129,0.4)', borderRight: '1px solid rgba(16,185,129,0.4)',
                  borderRadius: 4
                }} />

                {/* Range Labels */}
                <div style={{ position: 'absolute', left: '20%', top: '100%', transform: 'translateX(-50%)', fontSize: '0.7rem', color: '#64748b', marginTop: '0.2rem', fontWeight: 500 }}>{lo}</div>
                <div style={{ position: 'absolute', left: '80%', top: '100%', transform: 'translateX(-50%)', fontSize: '0.7rem', color: '#64748b', marginTop: '0.2rem', fontWeight: 500 }}>{hi}</div>

                {/* Value Dot */}
                <div style={{ 
                  position: 'absolute', left: `${displayPct}%`, width: 16, height: 16, 
                  background: color, borderRadius: '50%', transform: 'translate(-50%, 0)',
                  boxShadow: `0 0 12px ${color}90, 0 0 0 2px #050d1a`, zIndex: 10,
                  transition: 'left 0.5s ease-out'
                }} />
              </div>
              <div style={{ height: '0.8rem' }} />
            </div>
          )
        })}
      </div>

      <div style={{ marginTop: '1.5rem', padding: '0.8rem', background: 'rgba(255,255,255,0.02)', border: '1px solid var(--border-glass)', borderRadius: 10, fontSize: '0.75rem', color: 'var(--text-muted)', display: 'flex', gap: '1.2rem', flexWrap: 'wrap' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <div style={{ width: 14, height: 14, background: 'rgba(16, 185, 129, 0.2)', border: '1px solid rgba(16,185,129,0.5)', borderRadius: 3 }} />
          <span>Normal Clinical Range</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <div style={{ width: 10, height: 10, borderRadius: '50%', background: '#ef4444' }} />
          <span>High / Out of Bounds</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <div style={{ width: 10, height: 10, borderRadius: '50%', background: '#3b82f6' }} />
          <span>Low / Out of Bounds</span>
        </div>
      </div>
    </div>
  )
}
