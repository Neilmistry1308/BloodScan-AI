import React, { useState } from 'react'

const STATUS_STYLE = {
  Normal:  { cls: 'badge-normal',  dot: '#10b981' },
  Low:     { cls: 'badge-low',     dot: '#f59e0b' },
  High:    { cls: 'badge-high',    dot: '#ef4444' },
  Missing: { cls: 'badge-missing', dot: '#4b5a72' },
}

export default function MarkerStatusTable({ markerStatus }) {
  const [filter, setFilter] = useState('All')

  const entries = Object.entries(markerStatus)
  const filtered = filter === 'All'
    ? entries
    : entries.filter(([, m]) => m.status === filter)

  const counts = entries.reduce((acc, [, m]) => {
    acc[m.status] = (acc[m.status] || 0) + 1; return acc
  }, {})

  return (
    <div className="glass-card animate-in" style={{ padding: '1.4rem' }}>
      <p className="section-label">Marker Analysis</p>
      <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1rem', fontWeight: 600, marginBottom: '1rem', color: 'var(--text-primary)' }}>
        Per-Marker Status — All 21 Parameters
      </h3>

      {/* Filter tabs */}
      <div style={{ display: 'flex', gap: '0.4rem', marginBottom: '0.9rem', flexWrap: 'wrap' }}>
        {['All', 'Normal', 'Low', 'High', 'Missing'].map(f => (
          <button key={f} onClick={() => setFilter(f)}
            style={{
              padding: '0.3rem 0.75rem', borderRadius: 20, fontSize: '0.75rem', fontWeight: 600,
              cursor: 'pointer', border: '1px solid',
              borderColor: filter === f ? 'transparent' : 'var(--border-glass)',
              background: filter === f
                ? (f === 'Normal' ? 'var(--success)' : f === 'High' ? 'var(--danger)' : f === 'Low' ? 'var(--warn)' : 'var(--accent)')
                : 'transparent',
              color: filter === f ? '#fff' : 'var(--text-secondary)',
              transition: 'all 0.2s'
            }}>
            {f} {f !== 'All' && counts[f] ? `(${counts[f]})` : f === 'All' ? `(${entries.length})` : ''}
          </button>
        ))}
      </div>

      {/* Table */}
      <div style={{ overflowX: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.83rem' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid var(--border-glass)' }}>
              {['Marker', 'Value', 'Unit', 'Reference Range', 'Status'].map(h => (
                <th key={h} style={{ textAlign: 'left', padding: '0.5rem 0.6rem', color: 'var(--text-muted)', fontWeight: 600, fontSize: '0.72rem', textTransform: 'uppercase', letterSpacing: '0.06em' }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {filtered.map(([key, m]) => {
              const style = STATUS_STYLE[m.status] || STATUS_STYLE.Missing
              return (
                <tr key={key} style={{ borderBottom: '1px solid rgba(255,255,255,0.04)', transition: 'background 0.15s' }}
                  onMouseEnter={e => e.currentTarget.style.background = 'rgba(255,255,255,0.03)'}
                  onMouseLeave={e => e.currentTarget.style.background = 'transparent'}>
                  <td style={{ padding: '0.55rem 0.6rem', color: 'var(--text-primary)', fontWeight: 500 }}>
                    <span style={{ display: 'inline-block', width: 7, height: 7, borderRadius: '50%', background: style.dot, marginRight: '0.5rem', verticalAlign: 'middle' }} />
                    {key.replace(/_/g, ' ')}
                  </td>
                  <td style={{ padding: '0.55rem 0.6rem', color: 'var(--text-primary)', fontWeight: 600 }}>
                    {m.value !== null ? m.value : '—'}
                  </td>
                  <td style={{ padding: '0.55rem 0.6rem', color: 'var(--text-muted)', fontSize: '0.75rem' }}>{m.unit}</td>
                  <td style={{ padding: '0.55rem 0.6rem', color: 'var(--text-muted)' }}>{m.range}</td>
                  <td style={{ padding: '0.55rem 0.6rem' }}>
                    <span className={`badge ${style.cls}`}>{m.status}</span>
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
