import React from 'react'

// Helper to parse the Gemini markdown response
const parseMarkdownToSections = (text) => {
  if (!text) return []
  const sections = []
  let currentSection = null
  
  text.split('\n').forEach(line => {
    const trimmed = line.trim()
    if (trimmed.startsWith('## ')) {
      if (currentSection) sections.push(currentSection)
      currentSection = { title: trimmed.replace('## ', ''), items: [], content: '' }
    } else if (trimmed.startsWith('- ') || trimmed.startsWith('* ')) {
      if (currentSection) {
        currentSection.items.push(trimmed.replace(/^[-*] /, '').replace(/\*\*/g, ''))
      }
    } else if (trimmed !== '') {
      if (currentSection) {
        currentSection.content += trimmed + ' '
      }
    }
  })
  if (currentSection) sections.push(currentSection)
  return sections
}

const getIconForTitle = (title) => {
  const t = title.toLowerCase()
  if (t.includes('immediate')) return '⚡'
  if (t.includes('short')) return '🎯'
  if (t.includes('long') || t.includes('prevention')) return '🛡️'
  if (t.includes('link') || t.includes('probable')) return '🔍'
  if (t.includes('medical') || t.includes('advice')) return '🩺'
  return '💡'
}

export default function ActionPlanPage({ actionPlan, symptomAnalysis, prediction }) {

  const planSections = parseMarkdownToSections(actionPlan)
  const symptomSections = parseMarkdownToSections(symptomAnalysis)

  return (
    <div className="animate-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem', minHeight: '600px' }}>
      
      <div className="glass-card" style={{ padding: '2rem' }}>
        <p className="section-label">Action Plan</p>
        <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1.5rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '0.5rem' }}>
          Your Personalized Roadmap
        </h3>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
          Structured recommendations based on your blood report and lifestyle factors.
        </p>
      </div>

      {/* Symptom Analysis Block (Only if symptoms were entered) */}
      {symptomSections.length > 0 && (
        <div className="glass-card" style={{ padding: '1.5rem', border: '1px solid var(--warn)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1.2rem' }}>
            <span style={{ fontSize: '1.4rem' }}>🗣️</span>
            <h4 style={{ fontFamily: 'var(--font-display)', fontSize: '1.1rem', fontWeight: 700, color: 'var(--warn)' }}>Symptom Analysis</h4>
          </div>
          
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '1.2rem' }}>
            {symptomSections.map((sec, i) => (
              <div key={i} style={{ background: 'var(--warn-bg)', padding: '1rem', borderRadius: 'var(--radius-sm)' }}>
                <p style={{ fontWeight: 600, color: 'var(--warn)', fontSize: '0.9rem', marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                  <span>{getIconForTitle(sec.title)}</span> {sec.title}
                </p>
                {sec.content && <p style={{ fontSize: '0.85rem', color: 'var(--text-primary)', marginBottom: '0.5rem' }}>{sec.content}</p>}
                {sec.items.length > 0 && (
                  <ul style={{ paddingLeft: '1.2rem', margin: 0, fontSize: '0.85rem', color: 'var(--text-primary)' }}>
                    {sec.items.map((item, idx) => (
                      <li key={idx} style={{ marginBottom: '0.3rem' }}>{item}</li>
                    ))}
                  </ul>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Main Action Plan Block */}
      {!actionPlan ? (
        <div className="glass-card" style={{ padding: '4rem 2rem', textAlign: 'center' }}>
          <div className="spinner" style={{ margin: '0 auto 1rem' }} />
          <p style={{ color: 'var(--text-muted)' }}>Generating personalized action plan...</p>
        </div>
      ) : planSections.length === 0 ? (
        <div className="glass-card" style={{ padding: '4rem 2rem', textAlign: 'center', borderTop: '4px solid var(--success)' }}>
          <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>🌱</div>
          <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1.8rem', color: 'var(--success)', marginBottom: '1.5rem' }}>Optimal Health Maintained!</h3>
          <p style={{ fontSize: '1.2rem', color: 'var(--text-primary)', fontStyle: 'italic', maxWidth: '600px', margin: '0 auto', lineHeight: 1.6 }}>
            "{actionPlan.replace(/"/g, '')}"
          </p>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1.2rem' }}>
          {planSections.map((sec, i) => {
            const isImmediate = sec.title.toLowerCase().includes('immediate')
            const bgClass = isImmediate ? 'var(--accent-glow)' : 'var(--bg-input)'
            const borderColor = isImmediate ? 'var(--accent)' : 'var(--border-glass)'

            return (
              <div key={i} className="glass-card" style={{ padding: '1.8rem', display: 'flex', flexDirection: 'column', borderTop: `4px solid ${borderColor}` }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '1.2rem' }}>
                  <div style={{ width: 40, height: 40, borderRadius: 10, background: bgClass, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '1.2rem' }}>
                    {getIconForTitle(sec.title)}
                  </div>
                  <h4 style={{ fontWeight: 700, fontSize: '1.1rem', color: 'var(--text-primary)' }}>{sec.title}</h4>
                </div>
                
                <ul style={{ paddingLeft: '1rem', margin: 0, fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: 1.6, flex: 1 }}>
                  {sec.items.map((item, idx) => (
                    <li key={idx} style={{ marginBottom: '0.8rem' }}>{item}</li>
                  ))}
                </ul>
              </div>
            )
          })}
        </div>
      )}

    </div>
  )
}
