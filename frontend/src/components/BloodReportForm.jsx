import React, { useState } from 'react'

const FIELD_GROUPS = {
  'CBC Panel': [
    { key: 'WBC_Count', label: 'WBC Count', units: ['10³/µL', '/cmm', '10⁹/L'], placeholder: '4.5 – 11.0', step: '0.01' },
    { key: 'Lymphocyte_Percent', label: 'Lymphocyte %', units: ['%'], placeholder: '20 – 40', step: '0.1' },
    { key: 'Monocyte_Percent', label: 'Monocyte %', units: ['%'], placeholder: '2 – 8', step: '0.1' },
    { key: 'Neutrophil_Percent', label: 'Neutrophil %', units: ['%'], placeholder: '50 – 70', step: '0.1' },
    { key: 'Eosinophil_Percent', label: 'Eosinophil %', units: ['%'], placeholder: '1 – 4', step: '0.1' },
    { key: 'Basophil_Percent', label: 'Basophil %', units: ['%'], placeholder: '0 – 1', step: '0.1' },
    { key: 'Lymphocyte_Count', label: 'Lymphocyte Count', units: ['10³/µL', '/cmm', '10⁹/L'], placeholder: '1.0 – 4.8', step: '0.01' },
    { key: 'Monocyte_Count', label: 'Monocyte Count', units: ['10³/µL', '/cmm', '10⁹/L'], placeholder: '0.2 – 0.8', step: '0.01' },
    { key: 'Neutrophil_Count', label: 'Neutrophil Count', units: ['10³/µL', '/cmm', '10⁹/L'], placeholder: '1.8 – 7.7', step: '0.01' },
    { key: 'Eosinophil_Count', label: 'Eosinophil Count', units: ['10³/µL', '/cmm', '10⁹/L'], placeholder: '0 – 0.4', step: '0.01' },
    { key: 'Basophil_Count', label: 'Basophil Count', units: ['10³/µL', '/cmm', '10⁹/L'], placeholder: '0 – 0.1', step: '0.01' },
    { key: 'RBC_Count', label: 'RBC Count', units: ['10⁶/µL', '/cmm', '10¹²/L'], placeholder: '4.0 – 6.0', step: '0.01' },
    { key: 'Hemoglobin', label: 'Hemoglobin', units: ['g/dL', 'g/L', 'mmol/L'], placeholder: '11.5 – 17.5', step: '0.1' },
    { key: 'Hematocrit', label: 'Hematocrit', units: ['%'], placeholder: '35 – 52', step: '0.1' },
    { key: 'Mean_Cell_Volume', label: 'Mean Cell Volume', units: ['fL'], placeholder: '80 – 100', step: '0.1' },
    { key: 'Mean_Cell_Hgb_Conc', label: 'MCH Concentration', units: ['g/dL', 'g/L'], placeholder: '32 – 36', step: '0.1' },
    { key: 'Mean_Cell_Hemoglobin', label: 'Mean Cell Hemoglobin', units: ['pg'], placeholder: '27 – 33', step: '0.1' },
    { key: 'RBC_Distribution_Width', label: 'RBC Dist. Width', units: ['%'], placeholder: '11.5 – 14.5', step: '0.1' },
    { key: 'Platelet_Count', label: 'Platelet Count', units: ['10³/µL', '/cmm', '10⁹/L'], placeholder: '150 – 400', step: '1' },
    { key: 'Mean_Platelet_Volume', label: 'Mean Platelet Volume', units: ['fL'], placeholder: '7.5 – 12.5', step: '0.1' },
    { key: 'Nucleated_RBC', label: 'Nucleated RBC', units: ['/100 WBC'], placeholder: '0 – 0.5', step: '0.01' },
  ],
  'Metabolic Panel': [
    { key: 'Glucose', label: 'Glucose (Fasting)', units: ['mg/dL', 'mmol/L', 'mg/L'], placeholder: '70 – 100', step: '1' },
    { key: 'Calcium', label: 'Calcium', units: ['mg/dL', 'mmol/L'], placeholder: '8.5 – 10.5', step: '0.1' },
    { key: 'BUN', label: 'Blood Urea Nitrogen', units: ['mg/dL', 'mmol/L', 'mg/L'], placeholder: '7 – 20', step: '1' },
    { key: 'Creatinine', label: 'Creatinine', units: ['mg/dL', 'µmol/L', 'mg/L'], placeholder: '0.6 – 1.2', step: '0.01' },
    { key: 'AST', label: 'AST (SGOT)', units: ['U/L'], placeholder: '10 – 40', step: '1' },
    { key: 'ALT', label: 'ALT (SGPT)', units: ['U/L'], placeholder: '7 – 56', step: '1' },
    { key: 'ALP', label: 'Alkaline Phosphatase', units: ['U/L'], placeholder: '44 – 147', step: '1' },
    { key: 'Sodium', label: 'Sodium', units: ['mEq/L', 'mmol/L'], placeholder: '136 – 145', step: '1' },
    { key: 'Potassium', label: 'Potassium', units: ['mEq/L', 'mmol/L'], placeholder: '3.5 – 5.0', step: '0.1' },
    { key: 'Chloride', label: 'Chloride', units: ['mEq/L', 'mmol/L'], placeholder: '96 – 106', step: '1' },
    { key: 'Uric_Acid', label: 'Uric Acid', units: ['mg/dL', 'µmol/L', 'mmol/L'], placeholder: '3.4 – 7.0', step: '0.1' },
    { key: 'HbA1c', label: 'HbA1c', units: ['%'], placeholder: '4.0 – 5.6', step: '0.1' },
  ],
  'Thyroid Panel': [
    { key: 'TSH', label: 'TSH', units: ['mIU/L', 'µIU/mL'], placeholder: '0.4 – 4.0', step: '0.01' },
    { key: 'Free_T3', label: 'Free T3', units: ['pg/mL', 'pmol/L', 'ng/dL'], placeholder: '2.3 – 4.1', step: '0.01' },
    { key: 'Free_T4', label: 'Free T4', units: ['ng/dL', 'pmol/L', 'µg/dL'], placeholder: '0.8 – 1.8', step: '0.01' },
  ],
}

export default function BloodReportForm({ values, setValues, reportRanges, setReportRanges }) {
  const [showManual, setShowManual] = useState(false)

  const handleChange = (key, val) =>
    setValues(p => ({ ...p, [key]: val === '' ? '' : parseFloat(val) }))

  const handleUnitChange = (key, unit) => {
    setReportRanges(prev => ({
      ...(prev || {}),
      [key]: { ...(prev?.[key] || {}), unit }
    }))
  }

  // Count filled fields per group
  const getFilledCount = (fields) =>
    fields.filter(f => values[f.key] !== undefined && values[f.key] !== '' && values[f.key] !== null).length

  const totalFilled = Object.values(FIELD_GROUPS).flat().filter(f =>
    values[f.key] !== undefined && values[f.key] !== '' && values[f.key] !== null
  ).length

  const renderFieldGrid = (fields, onlyFilled = false) => {
    const filtered = onlyFilled
      ? fields.filter(f => values[f.key] !== undefined && values[f.key] !== '' && values[f.key] !== null)
      : fields
    if (filtered.length === 0) return null
    return (
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '0.75rem' }}>
        {filtered.map(({ key, label, units, placeholder, step }) => {
          const hasValue = values[key] !== undefined && values[key] !== '' && values[key] !== null
          const currentUnit = reportRanges?.[key]?.unit || units[0]

          return (
            <div key={key}>
              <label className="field-label" htmlFor={`field-${key}`}>
                {label}
              </label>
              <div style={{ display: 'flex', gap: '0.25rem' }}>
                <input
                  id={`field-${key}`}
                  type="number"
                  step={step}
                  className={`form-input ${hasValue ? 'field-autofill-flash' : ''}`}
                  key={`input-${key}-${hasValue ? 'filled' : 'empty'}`}
                  placeholder={placeholder}
                  value={values[key] ?? ''}
                  onChange={e => handleChange(key, e.target.value)}
                  style={{ flex: 1, minWidth: 0 }}
                />
                <select
                  value={currentUnit}
                  onChange={(e) => handleUnitChange(key, e.target.value)}
                  style={{
                    padding: '0 0.5rem',
                    fontSize: '0.75rem',
                    borderRadius: 'var(--radius-sm)',
                    border: '1px solid var(--border-glass)',
                    background: 'var(--bg-input)',
                    color: 'var(--text-secondary)',
                    outline: 'none',
                    cursor: 'pointer'
                  }}
                  title="Select unit"
                >
                  {units.map(u => (
                    <option key={u} value={u}>{u}</option>
                  ))}
                </select>
              </div>
            </div>
          )
        })}
      </div>
    )
  }


  return (
    <div className="glass-card" style={{ padding: '1.4rem' }}>
      <p className="section-label">Blood Report</p>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.8rem' }}>
        <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1rem', fontWeight: 600, color: 'var(--text-primary)', margin: 0 }}>
          Lab Markers
          {totalFilled > 0 && (
            <span style={{ fontSize: '0.75rem', color: 'var(--accent)', marginLeft: '0.5rem', fontWeight: 500 }}>
              ({totalFilled} filled)
            </span>
          )}
        </h3>
        <button
          type="button"
          onClick={() => setShowManual(!showManual)}
          style={{
            padding: '0.3rem 0.8rem', fontSize: '0.75rem', borderRadius: 'var(--radius-sm)',
            border: '1px solid var(--border-focus)', background: 'var(--bg-input)',
            color: 'var(--text-secondary)', cursor: 'pointer', fontWeight: 600,
          }}
        >
          {showManual ? '▲ Hide Manual Entry' : '▼ Show Manual Entry'}
        </button>
      </div>

      {/* Always show filled markers from PDF */}
      {!showManual && totalFilled > 0 && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {Object.entries(FIELD_GROUPS).map(([group, fields]) => {
            const filledCount = getFilledCount(fields)
            if (filledCount === 0) return null
            return (
              <div key={group}>
                <p style={{
                  fontSize: '0.78rem', fontWeight: 700, color: 'var(--accent)',
                  textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: '0.5rem',
                  display: 'flex', alignItems: 'center', gap: '0.4rem'
                }}>
                  <span style={{
                    width: 6, height: 6, borderRadius: '50%',
                    background: 'var(--accent)', display: 'inline-block'
                  }} />
                  {group} ({filledCount} markers)
                </p>
                {renderFieldGrid(fields, true)}
              </div>
            )
          })}
        </div>
      )}

      {/* Empty state when no markers filled */}
      {!showManual && totalFilled === 0 && (
        <div style={{
          padding: '2rem', textAlign: 'center', borderRadius: 'var(--radius-sm)',
          border: '1px dashed var(--border-glass)', color: 'var(--text-muted)', fontSize: '0.85rem'
        }}>
          <p style={{ marginBottom: '0.5rem' }}>📄 Upload a PDF report to auto-fill markers</p>
          <p>or click <strong>"Show Manual Entry"</strong> to enter values by hand</p>
        </div>
      )}

      {/* Manual entry: all fields grouped */}
      {showManual && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
          {Object.entries(FIELD_GROUPS).map(([group, fields]) => (
            <div key={group}>
              <p style={{
                fontSize: '0.78rem', fontWeight: 700, color: 'var(--accent2)',
                textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: '0.5rem',
                borderBottom: '1px solid var(--border-glass)', paddingBottom: '0.3rem'
              }}>
                {group} ({fields.length} markers)
              </p>
              {renderFieldGrid(fields, false)}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
