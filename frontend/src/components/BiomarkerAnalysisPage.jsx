import React, { useState } from 'react'

const CATEGORIES = {
  'Immunity & Inflammation': [
    'WBC_Count', 'Lymphocyte_Percent', 'Monocyte_Percent', 'Neutrophil_Percent', 
    'Eosinophil_Percent', 'Basophil_Percent', 'Lymphocyte_Count', 'Monocyte_Count', 
    'Neutrophil_Count', 'Eosinophil_Count', 'Basophil_Count'
  ],
  'Oxygen Transport': [
    'RBC_Count', 'Hemoglobin', 'Hematocrit', 'Mean_Cell_Volume', 'Mean_Cell_Hgb_Conc', 
    'Mean_Cell_Hemoglobin', 'RBC_Distribution_Width', 'Nucleated_RBC'
  ],
  'Cardiac & Clotting': [
    'Platelet_Count', 'Mean_Platelet_Volume'
  ],
  'Metabolic Health': [
    'Glucose', 'HbA1c', 'Calcium', 'BUN', 'Creatinine', 'Uric_Acid',
    'Sodium', 'Potassium', 'Chloride'
  ],
  'Liver Function': [
    'AST', 'ALT', 'ALP'
  ],
  'Thyroid Function': [
    'TSH', 'Free_T3', 'Free_T4'
  ],
}

const STATUS_COLOR = {
  Normal:          'var(--success)',
  Borderline_Low:  'var(--warn)',
  Borderline_High: 'var(--warn)',
  Low:             'var(--danger)',
  High:            'var(--danger)',
  Critical_Low:    '#dc2626',
  Critical_High:   '#dc2626',
}

export default function BiomarkerAnalysisPage({ markerStatus, markerImpacts = [] }) {
  // Only show tabs that have entered markers
  const availableTabs = Object.entries(CATEGORIES).filter(([_, keys]) =>
    keys.some(k => markerStatus?.[k]?.value != null)
  ).map(([tab]) => tab)

  const [activeTab, setActiveTab] = useState(availableTabs[0] || Object.keys(CATEGORIES)[0])

  if (!markerStatus) return null

  const markersInTab = CATEGORIES[activeTab]
    ?.map(key => {
      const impactData = markerImpacts.find(m => m.marker === key) || {}
      return { 
        name: key, 
        ...markerStatus[key], 
        impact_score: impactData.impact_score || 0,
        interpretation: impactData.interpretation || '',
        z_deviation: impactData.z_deviation,
        severity: impactData.severity,
      }
    })
    .filter(m => m.value !== null)
    .sort((a, b) => {
       if (a.status !== 'Normal' && b.status === 'Normal') return -1
       if (a.status === 'Normal' && b.status !== 'Normal') return 1
       return b.impact_score - a.impact_score
    }) || []

  return (
    <div className="animate-in" style={{ minHeight: '600px' }}>
      
      <div className="glass-card" style={{ padding: '2rem', marginBottom: '1.2rem' }}>
        <p className="section-label">Biomarker Analysis</p>
        <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1.5rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '0.5rem' }}>
          Detailed Health Zones
        </h3>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
          Review where your specific blood values land on the clinical spectrum — with deviation scoring and context-aware interpretations.
        </p>
      </div>

      {/* Tabs */}
      <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem', flexWrap: 'wrap' }}>
        {availableTabs.map(tab => (
          <button key={tab} onClick={() => setActiveTab(tab)}
            style={{
              padding: '0.5rem 1rem', borderRadius: 'var(--radius-md)', fontSize: '0.8rem', fontWeight: 600,
              cursor: 'pointer', border: '1px solid',
              borderColor: activeTab === tab ? 'var(--accent)' : 'var(--border-glass)',
              background: activeTab === tab ? 'var(--bg-surface)' : 'transparent',
              color: activeTab === tab ? 'var(--accent)' : 'var(--text-secondary)',
              boxShadow: activeTab === tab ? '0 4px 12px rgba(0,0,0,0.05)' : 'none',
              transition: 'var(--transition)'
            }}>
            {tab}
          </button>
        ))}
      </div>

      {markersInTab.length === 0 ? (
        <div className="glass-card" style={{ padding: '4rem 2rem', textAlign: 'center' }}>
          <p style={{ color: 'var(--text-muted)' }}>No markers entered in this category.</p>
        </div>
      ) : (
        <div style={{ columns: '340px', columnGap: '1.2rem' }}>
          {markersInTab.map((d, i) => {
            // Robust range parsing: handles commas, "Normal: lo - hi", "< hi", "> lo"
            let lo = 0, hi = 1
            const cleanStr = (d.range || '').trim().replace(/,/g, '')
            const nums = cleanStr.match(/[\d.]+/g)
            
            if (nums && nums.length >= 2) {
              lo = parseFloat(nums[0])
              hi = parseFloat(nums[1])
            } else if (nums && nums.length === 1) {
              if (cleanStr.includes('<') || cleanStr.includes('≤')) {
                hi = parseFloat(nums[0])
                lo = 0
              } else if (cleanStr.includes('>') || cleanStr.includes('≥')) {
                lo = parseFloat(nums[0])
                hi = lo * 2
              } else {
                lo = 0
                hi = parseFloat(nums[0])
              }
            }
            if (isNaN(lo)) lo = 0
            if (isNaN(hi)) hi = lo + 1
            const band = hi - lo || 1

            let pct = 20 + ((d.value - lo) / band) * 60
            const displayPct = Math.max(2, Math.min(98, pct))
            const color = STATUS_COLOR[d.status] || 'var(--success)'
            const isCritical = d.status?.startsWith('Critical')

            // Severity indicator
            let severityLabel = ''
            if (d.severity != null) {
              if (d.severity === 0) severityLabel = 'Within Range'
              else if (d.severity < 0.3) severityLabel = 'Mildly Abnormal'
              else if (d.severity < 0.7) severityLabel = 'Moderately Abnormal'
              else if (d.severity < 1.0) severityLabel = 'Significantly Abnormal'
              else severityLabel = 'Severely Abnormal'
            }

            return (
              <div key={i} className="glass-card" style={{
                padding: '1.5rem', display: 'flex', flexDirection: 'column',
                marginBottom: '1.2rem', breakInside: 'avoid', WebkitColumnBreakInside: 'avoid',
                borderLeft: isCritical ? '4px solid #dc2626' : undefined,
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.8rem' }}>
                  <div>
                    <h4 style={{ fontWeight: 700, color: 'var(--text-primary)', fontSize: '1.05rem', marginBottom: '0.2rem' }}>{d.name.replace(/_/g, ' ')}</h4>
                    <span style={{
                      color: color, fontSize: '0.75rem', fontWeight: 700, textTransform: 'uppercase',
                      letterSpacing: '0.05em', padding: '0.2rem 0.5rem',
                      background: `color-mix(in srgb, ${color} 15%, transparent)`, borderRadius: 12
                    }}>
                      {d.status.replace(/_/g, ' ')}
                    </span>
                    {severityLabel && d.status !== 'Normal' && (
                      <span style={{
                        fontSize: '0.65rem', color: 'var(--text-muted)', marginLeft: '0.5rem',
                        fontStyle: 'italic',
                      }}>
                        {severityLabel}
                      </span>
                    )}
                  </div>
                  <div style={{ textAlign: 'right' }}>
                    <span style={{ fontWeight: 800, color: 'var(--text-primary)', fontSize: '1.4rem', lineHeight: 1 }}>{d.value}</span>
                    <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem', marginLeft: '0.3rem' }}>{d.unit}</span>
                  </div>
                </div>

                {/* Range bar */}
                <div style={{ position: 'relative', height: 40, display: 'flex', alignItems: 'center', marginBottom: '1rem', marginTop: '1rem' }}>
                  <div style={{
                    position: 'absolute', left: 0, right: 0, height: 8,
                    background: 'linear-gradient(to right, var(--danger) 0%, var(--warn) 15%, var(--success) 20%, var(--success) 80%, var(--warn) 85%, var(--danger) 100%)',
                    borderRadius: 4, opacity: 0.8
                  }} />
                  <div style={{ position: 'absolute', left: '20%', top: '100%', transform: 'translateX(-50%)', fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '0.2rem', fontWeight: 600 }}>{lo}</div>
                  <div style={{ position: 'absolute', left: '80%', top: '100%', transform: 'translateX(-50%)', fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '0.2rem', fontWeight: 600 }}>{hi}</div>
                  <div style={{ 
                    position: 'absolute', left: `${displayPct}%`, width: 16, height: 16, 
                    background: 'var(--bg-surface)', border: `3px solid var(--text-primary)`, borderRadius: '50%',
                    transform: 'translate(-50%, 0)', boxShadow: `0 2px 6px rgba(0,0,0,0.3)`, zIndex: 10,
                    transition: 'left 0.8s cubic-bezier(0.2, 0.8, 0.2, 1)'
                  }} />
                </div>

                {/* Structured Interpretation (from backend) */}
                {d.interpretation && d.status !== 'Normal' && (
                  <div style={{ background: 'var(--bg-input)', padding: '0.8rem', borderRadius: 'var(--radius-sm)', marginTop: 'auto' }}>
                    <p style={{ fontSize: '0.8rem', color: 'var(--text-primary)', marginBottom: 0, fontWeight: 500, lineHeight: 1.5 }}>
                      <span style={{ color: 'var(--accent)', marginRight: '0.4rem' }}>🩺</span>
                      {d.interpretation}
                    </p>
                  </div>
                )}
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
