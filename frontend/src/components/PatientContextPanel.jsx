import React from 'react'

const SMOKING   = ['Never', 'Former', 'Current']
const ALCOHOL   = ['None', 'Moderate', 'Heavy']
const ACTIVITY  = ['Low', 'Moderate', 'High']

export default function PatientContextPanel({ ctx, setCtx }) {
  const set = (k, v) => setCtx(p => ({ ...p, [k]: v }))

  return (
    <div className="glass-card" style={{ padding: '1.4rem' }}>
      <p className="section-label">Patient Context</p>
      <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1rem', fontWeight: 600, marginBottom: '1.1rem', color: 'var(--text-primary)' }}>
        Personal &amp; Lifestyle Info
      </h3>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.9rem' }}>
        {/* Age */}
        <div style={{ gridColumn: '1 / -1' }}>
          <label className="field-label">Age — <span style={{ color: 'var(--accent2)' }}>{ctx.age} yrs</span></label>
          <input
            id="ctx-age"
            type="range" min={1} max={100} value={ctx.age}
            onChange={e => set('age', +e.target.value)}
            style={{ width: '100%', accentColor: 'var(--accent)' }}
          />
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '0.2rem' }}>
            <span>1</span><span>100</span>
          </div>
        </div>

        {/* Gender */}
        <div>
          <label className="field-label">Gender</label>
          <div className="toggle-wrap">
            {['Male', 'Female'].map(g => (
              <button key={g} id={`ctx-gender-${g}`}
                className={`toggle-btn${ctx.gender === g ? ' active' : ''}`}
                onClick={() => set('gender', g)}>{g}</button>
            ))}
          </div>
        </div>

        {/* Diabetes */}
        <div>
          <label className="field-label">Diabetes</label>
          <div className="toggle-wrap">
            {['No', 'Yes'].map(v => (
              <button key={v} id={`ctx-diabetes-${v}`}
                className={`toggle-btn${(ctx.diabetes ? 'Yes' : 'No') === v ? ' active' : ''}`}
                onClick={() => set('diabetes', v === 'Yes')}>{v}</button>
            ))}
          </div>
        </div>

        {/* Smoking */}
        <div>
          <label className="field-label">Smoking Status</label>
          <select id="ctx-smoking" className="form-input" value={ctx.smoking_status}
            onChange={e => set('smoking_status', e.target.value)}>
            {SMOKING.map(s => <option key={s}>{s}</option>)}
          </select>
        </div>

        {/* Hypertension */}
        <div>
          <label className="field-label">Hypertension</label>
          <div className="toggle-wrap">
            {['No', 'Yes'].map(v => (
              <button key={v} id={`ctx-hypertension-${v}`}
                className={`toggle-btn${(ctx.hypertension ? 'Yes' : 'No') === v ? ' active' : ''}`}
                onClick={() => set('hypertension', v === 'Yes')}>{v}</button>
            ))}
          </div>
        </div>

        {/* Alcohol */}
        <div>
          <label className="field-label">Alcohol Use</label>
          <select id="ctx-alcohol" className="form-input" value={ctx.alcohol_use}
            onChange={e => set('alcohol_use', e.target.value)}>
            {ALCOHOL.map(a => <option key={a}>{a}</option>)}
          </select>
        </div>

        {/* Activity */}
        <div>
          <label className="field-label">Physical Activity</label>
          <select id="ctx-activity" className="form-input" value={ctx.physical_activity}
            onChange={e => set('physical_activity', e.target.value)}>
            {ACTIVITY.map(a => <option key={a}>{a}</option>)}
          </select>
        </div>
      </div>
    </div>
  )
}
