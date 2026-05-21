import React, { useState, useEffect } from 'react'

export default function BMIPanel({ ctx, setCtx }) {
  const [heightUnit, setHeightUnit] = useState('cm') // cm, ft, m
  const [weightUnit, setWeightUnit] = useState('kg') // kg, lbs

  const [localHeight, setLocalHeight] = useState(ctx.height || 170)
  const [localWeight, setLocalWeight] = useState(ctx.weight || 70)
  
  // Feet/Inches specific state
  const [feet, setFeet] = useState(5)
  const [inches, setInches] = useState(7)

  const set = (k, v) => setCtx(p => ({ ...p, [k]: v }))

  // Synchronize local state with ctx if updated externally
  useEffect(() => {
    if (heightUnit === 'cm') setLocalHeight(ctx.height || 170)
    if (weightUnit === 'kg') setLocalWeight(ctx.weight || 70)
  }, [ctx.height, ctx.weight])

  const calculateBMI = () => {
    let hInM = 0
    let wInKg = 0

    // Convert Height to Meters
    if (heightUnit === 'cm') {
      hInM = localHeight / 100
    } else if (heightUnit === 'm') {
      hInM = localHeight
    } else if (heightUnit === 'ft') {
      hInM = (feet * 0.3048) + (inches * 0.0254)
    }

    // Convert Weight to KG
    if (weightUnit === 'kg') {
      wInKg = localWeight
    } else if (weightUnit === 'lbs') {
      wInKg = localWeight * 0.453592
    }

    if (hInM <= 0 || wInKg <= 0) return 0
    return (wInKg / (hInM * hInM)).toFixed(1)
  }

  const bmi = calculateBMI()

  useEffect(() => {
    set('bmi', parseFloat(bmi))
    
    // Always store canonical values (cm, kg) in context for analysis
    let hInCm = 0
    let wInKg = 0

    if (heightUnit === 'cm') hInCm = localHeight
    else if (heightUnit === 'm') hInCm = localHeight * 100
    else if (heightUnit === 'ft') hInCm = (feet * 30.48) + (inches * 2.54)

    if (weightUnit === 'kg') wInKg = localWeight
    else if (weightUnit === 'lbs') wInKg = localWeight * 0.453592

    set('height', Math.round(hInCm))
    set('weight', Math.round(wInKg * 10) / 10)
  }, [localHeight, localWeight, feet, inches, heightUnit, weightUnit, bmi])

  const getBMICategory = (val) => {
    if (val < 18.5) return { label: 'Underweight', color: 'var(--warn)' }
    if (val < 25) return { label: 'Normal', color: 'var(--success)' }
    if (val < 30) return { label: 'Overweight', color: 'var(--warn)' }
    return { label: 'Obese', color: 'var(--danger)' }
  }

  const category = getBMICategory(bmi)

  return (
    <div className="glass-card" style={{ padding: '1.4rem' }}>
      <p className="section-label">BMI Calculator</p>
      <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1rem', fontWeight: 600, marginBottom: '1.1rem', color: 'var(--text-primary)' }}>
        Body Composition
      </h3>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
        
        {/* Height Section */}
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
            <label className="field-label" style={{ marginBottom: 0 }}>Height</label>
            <select 
              value={heightUnit} 
              onChange={(e) => setHeightUnit(e.target.value)}
              className="form-input"
              style={{ width: 'auto', padding: '0.2rem 0.5rem', fontSize: '0.75rem', height: 'auto' }}
            >
              <option value="cm">cm</option>
              <option value="ft">ft / in</option>
              <option value="m">meters</option>
            </select>
          </div>

          {heightUnit === 'cm' && (
            <>
              <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '0.5rem' }}>
                <span style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--accent)' }}>{localHeight} cm</span>
              </div>
              <input
                type="range" min={100} max={250} value={localHeight}
                onChange={e => setLocalHeight(+e.target.value)}
                style={{ width: '100%', accentColor: 'var(--accent)' }}
              />
            </>
          )}

          {heightUnit === 'm' && (
            <>
              <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '0.5rem' }}>
                <span style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--accent)' }}>{localHeight.toFixed(2)} m</span>
              </div>
              <input
                type="range" min={1.0} max={2.5} step={0.01} value={localHeight}
                onChange={e => setLocalHeight(+e.target.value)}
                style={{ width: '100%', accentColor: 'var(--accent)' }}
              />
            </>
          )}

          {heightUnit === 'ft' && (
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.8rem' }}>
              <div>
                <label className="field-label" style={{ fontSize: '0.7rem' }}>Feet</label>
                <input type="number" className="form-input" value={feet} onChange={e => setFeet(+e.target.value)} min={3} max={8} />
              </div>
              <div>
                <label className="field-label" style={{ fontSize: '0.7rem' }}>Inches</label>
                <input type="number" className="form-input" value={inches} onChange={e => setInches(+e.target.value)} min={0} max={11} />
              </div>
            </div>
          )}
        </div>

        {/* Weight Section */}
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
            <label className="field-label" style={{ marginBottom: 0 }}>Weight</label>
            <select 
              value={weightUnit} 
              onChange={(e) => setWeightUnit(e.target.value)}
              className="form-input"
              style={{ width: 'auto', padding: '0.2rem 0.5rem', fontSize: '0.75rem', height: 'auto' }}
            >
              <option value="kg">kg</option>
              <option value="lbs">lbs</option>
            </select>
          </div>
          
          <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '0.5rem' }}>
            <span style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--accent)' }}>
              {localWeight} {weightUnit}
            </span>
          </div>
          
          <input
            type="range" 
            min={weightUnit === 'kg' ? 30 : 66} 
            max={weightUnit === 'kg' ? 200 : 440} 
            value={localWeight}
            onChange={e => setLocalWeight(+e.target.value)}
            style={{ width: '100%', accentColor: 'var(--accent)' }}
          />
        </div>

        {/* Result */}
        <div style={{ 
          marginTop: '0.5rem', padding: '1rem', background: 'var(--bg-input)', 
          borderRadius: 'var(--radius-sm)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' 
        }}>
          <div>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.2rem' }}>Calculated BMI</p>
            <p style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--text-primary)', margin: 0 }}>{bmi}</p>
          </div>
          <div style={{ textAlign: 'right' }}>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.2rem' }}>Category</p>
            <p style={{ fontSize: '0.9rem', fontWeight: 700, color: category.color, margin: 0 }}>{category.label}</p>
          </div>
        </div>
      </div>
    </div>
  )
}
