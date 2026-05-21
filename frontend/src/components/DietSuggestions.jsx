import React from 'react'

function FoodPill({ item, type }) {
  const isEat = type === 'eat'
  return (
    <span style={{
      display: 'inline-flex', alignItems: 'center', gap: '0.4rem',
      padding: '0.4rem 0.8rem', borderRadius: 'var(--radius-sm)', fontSize: '0.8rem', fontWeight: 600,
      background: isEat ? 'var(--success-bg)' : 'var(--danger-bg)',
      border: `1px solid ${isEat ? 'var(--success)' : 'var(--danger)'}`,
      color: isEat ? 'var(--success)' : 'var(--danger)',
    }}>
      {isEat ? '✓' : '✗'} {item}
    </span>
  )
}

function TagPill({ tag }) {
  const label = tag.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
  return (
    <span style={{
      display: 'inline-flex', padding: '0.2rem 0.6rem', borderRadius: 12,
      fontSize: '0.7rem', fontWeight: 600, background: 'rgba(99,102,241,0.1)',
      color: 'var(--accent)', border: '1px solid rgba(99,102,241,0.2)',
    }}>
      #{label}
    </span>
  )
}

const URGENCY_CONFIG = {
  urgent:       { label: '🔴 Urgent', color: '#dc2626', bg: 'rgba(220,38,38,0.1)' },
  action_needed:{ label: '🟠 Action Needed', color: '#ea580c', bg: 'rgba(234,88,12,0.1)' },
  watch:        { label: '🟡 Watch', color: '#d97706', bg: 'rgba(217,119,6,0.1)' },
  monitor:      { label: '🟢 Monitor', color: 'var(--success)', bg: 'var(--success-bg)' },
}

const CATEGORY_ICONS = {
  exercise: '🏃', medical: '🩺', meal_planning: '🍽️', hydration: '💧',
  sleep: '😴', lifestyle: '🌱', supplementation: '💊', stress: '🧘',
  monitoring: '📊', safety: '🛡️', kitchen_hack: '🍳', weight: '⚖️',
  hygiene: '🧼', sunlight: '☀️', nutrition: '🥗',
}

export default function DietSuggestions({ suggestions }) {
  const hasSuggestions = Array.isArray(suggestions) && suggestions.length > 0

  // Separate by urgency
  const urgent = hasSuggestions ? suggestions.filter(s => s.urgency === 'urgent' || s.urgency === 'action_needed') : []
  const watchItems = hasSuggestions ? suggestions.filter(s => s.urgency === 'watch' || s.urgency === 'monitor') : []

  // Aggregate all foods and tags
  const recommendedFoods = new Set()
  const avoidFoods = new Set()
  const allTags = new Set()
  const allLifestyle = []

  if (hasSuggestions) {
    suggestions.forEach(s => {
      if (s?.eat_more) s.eat_more.forEach(f => { if (f) recommendedFoods.add(f) })
      if (s?.avoid) s.avoid.forEach(f => { if (f) avoidFoods.add(f) })
      if (s?.tags) s.tags.forEach(t => allTags.add(t))
      if (s?.lifestyle) s.lifestyle.forEach(a => {
        // Normalize: if string, convert to object. Ensure we have a valid action string.
        const actionObj = typeof a === 'string' 
          ? { action: a, category: 'general', impact: 'moderate' } 
          : a
        
        if (actionObj && actionObj.action && actionObj.action.trim()) {
          if (!allLifestyle.find(x => x.action === actionObj.action)) {
            allLifestyle.push(actionObj)
          }
        }
      })
    })
  } else {
    ['Leafy Greens', 'Whole Grains', 'Lean Protein', 'Nuts and Seeds', 'Fresh Fruits', 'Plenty of Water'].forEach(f => recommendedFoods.add(f))
    ;['Excessive Added Sugar', 'Highly Processed Foods', 'Trans Fats', 'Excessive Sodium', 'Heavy Alcohol'].forEach(f => avoidFoods.add(f))
  }

  // Group lifestyle actions by category
  const actionsByCategory = {}
  allLifestyle.forEach(a => {
    const cat = a.category || 'general'
    if (!actionsByCategory[cat]) actionsByCategory[cat] = []
    actionsByCategory[cat].push(a)
  })

  return (
    <div className="animate-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem', minHeight: '600px' }}>
      
      <div className="glass-card" style={{ padding: '2rem' }}>
        <p className="section-label">Lifestyle & Actions</p>
        <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1.5rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '0.5rem' }}>
          {hasSuggestions ? 'Your Personalized Action Plan' : 'Maintenance Wellness Plan'}
        </h3>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
          Targeted diet, exercise, and lifestyle strategies based on your lab results.
        </p>
        {allTags.size > 0 && (
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem', marginTop: '0.8rem' }}>
            {Array.from(allTags).slice(0, 12).map((t, i) => <TagPill key={i} tag={t} />)}
          </div>
        )}
      </div>

      {/* Urgent Actions */}
      {urgent.length > 0 && (
        <div className="glass-card" style={{ padding: '1.5rem', borderLeft: '4px solid #ea580c' }}>
          <h4 style={{ fontWeight: 700, fontSize: '1.1rem', color: '#ea580c', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            ⚡ Priority Actions
          </h4>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '0.8rem' }}>
            {urgent.map((s, i) => {
              const urg = URGENCY_CONFIG[s.urgency] || URGENCY_CONFIG.monitor
              return (
                <div key={i} style={{ background: 'var(--bg-input)', padding: '1rem', borderRadius: 'var(--radius-sm)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                    <p style={{ fontWeight: 700, fontSize: '0.9rem', color: 'var(--text-primary)' }}>{s.marker}</p>
                    <span style={{ fontSize: '0.7rem', fontWeight: 600, padding: '0.15rem 0.5rem', borderRadius: 8, background: urg.bg, color: urg.color }}>{urg.label}</span>
                  </div>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.3rem' }}>
                    Status: {s.status?.replace(/_/g, ' ')} {s.recheck_days && `· Recheck in ${s.recheck_days} days`}
                  </p>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Lifestyle Actions (grouped by category) */}
      {allLifestyle.length > 0 && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1.2rem' }}>
          {Object.entries(actionsByCategory).map(([cat, actions]) => (
            <div key={cat} className="glass-card" style={{ padding: '1.5rem', borderTop: `3px solid var(--accent)` }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
                <span style={{ fontSize: '1.3rem' }}>{CATEGORY_ICONS[cat] || '📋'}</span>
                <h4 style={{ fontWeight: 700, fontSize: '1rem', color: 'var(--text-primary)', textTransform: 'capitalize' }}>
                  {cat.replace(/_/g, ' ')}
                </h4>
              </div>
              <ul style={{ paddingLeft: '1rem', margin: 0, fontSize: '0.88rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                {actions.map((a, i) => (
                  <li key={i} style={{ marginBottom: '0.6rem', display: 'flex', alignItems: 'flex-start', gap: '0.4rem' }}>
                    <span style={{
                      flexShrink: 0, fontSize: '0.6rem', marginTop: '0.3rem',
                      color: a.impact === 'critical' ? '#dc2626' : a.impact === 'high' ? '#ea580c' : 'var(--text-muted)',
                    }}>
                      {a.impact === 'critical' ? '🔴' : a.impact === 'high' ? '🟠' : '🟢'}
                    </span>
                    {a.action}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1.2rem' }}>
        {/* Recommended Foods */}
        <div className="glass-card" style={{ padding: '1.8rem', borderTop: '4px solid var(--success)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1.2rem' }}>
            <span style={{ fontSize: '1.5rem' }}>🥦</span>
            <h4 style={{ fontWeight: 700, fontSize: '1.1rem', color: 'var(--text-primary)' }}>Recommended Foods</h4>
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
            {Array.from(recommendedFoods).map((f, i) => <FoodPill key={i} item={f} type="eat" />)}
          </div>
        </div>

        {/* Avoid Foods */}
        <div className="glass-card" style={{ padding: '1.8rem', borderTop: '4px solid var(--danger)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1.2rem' }}>
            <span style={{ fontSize: '1.5rem' }}>🍔</span>
            <h4 style={{ fontWeight: 700, fontSize: '1.1rem', color: 'var(--text-primary)' }}>Foods to Limit</h4>
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
            {Array.from(avoidFoods).map((f, i) => <FoodPill key={i} item={f} type="avoid" />)}
          </div>
        </div>
      </div>
    </div>
  )
}
