import { useState, useRef, useCallback } from 'react';
import axios from 'axios';

const API = 'http://localhost:8000';

const STEPS = [
  { id: 1, label: 'Reading PDF',          icon: '📄' },
  { id: 2, label: 'Extracting Parameters', icon: '🔬' },
  { id: 3, label: 'Masking PII',           icon: '🔒' },
  { id: 4, label: 'Populating Form',       icon: '✅' },
];

const STATUS_COLORS = {
  Low:             { bg: 'var(--status-low-bg)',    text: 'var(--status-low-text)',    label: '↓ Low'    },
  Borderline_Low:  { bg: 'var(--status-low-bg)',    text: 'var(--status-low-text)',    label: '↓ Borderline Low' },
  High:            { bg: 'var(--status-high-bg)',   text: 'var(--status-high-text)',   label: '↑ High'   },
  Borderline_High: { bg: 'var(--status-high-bg)',   text: 'var(--status-high-text)',   label: '↑ Borderline High' },
  Critical_Low:    { bg: 'var(--status-low-bg)',    text: 'var(--status-low-text)',    label: '⬇ Critical Low' },
  Critical_High:   { bg: 'var(--status-high-bg)',   text: 'var(--status-high-text)',   label: '⬆ Critical High' },
  Normal:          { bg: 'var(--status-normal-bg)', text: 'var(--status-normal-text)', label: '✓ Normal' },
  Abnormal:        { bg: 'var(--status-low-bg)',    text: 'var(--status-low-text)',    label: '⚠ Abnormal'},
  Unknown:         { bg: 'rgba(255,255,255,0.08)',  text: 'var(--text-muted)',         label: '— Unknown' },
  Missing:         { bg: 'rgba(255,255,255,0.04)',  text: 'var(--text-muted)',         label: '—'         },
};

export default function PdfUploadBlock({ onExtracted }) {
  const [dragging, setDragging]       = useState(false);
  const [uploading, setUploading]     = useState(false);
  const [currentStep, setCurrentStep] = useState(0);
  const [results, setResults]         = useState([]);    // Array of results from multiple PDFs
  const [error, setError]             = useState('');
  const [showParams, setShowParams]   = useState(false);
  const [showHeader, setShowHeader]   = useState(false);
  const [uploadProgress, setUploadProgress] = useState('');
  const inputRef = useRef(null);

  /* ── Drag handlers ── */
  const onDragOver  = useCallback(e => { e.preventDefault(); setDragging(true);  }, []);
  const onDragLeave = useCallback(e => { e.preventDefault(); setDragging(false); }, []);
  const onDrop      = useCallback(e => {
    e.preventDefault();
    setDragging(false);
    const files = Array.from(e.dataTransfer.files || []).filter(f => f.name.toLowerCase().endsWith('.pdf'));
    if (files.length > 0) handleFiles(files);
  }, []);

  /* ── Process multiple files ── */
  const handleFiles = async (files) => {
    const pdfFiles = files.filter(f => f.name.toLowerCase().endsWith('.pdf'));
    if (pdfFiles.length === 0) {
      setError('Please upload PDF files.');
      return;
    }
    if (pdfFiles.length > 3) {
      setError('Maximum 3 PDF reports at a time.');
      return;
    }

    setError('');
    setUploading(true);
    setUploadProgress(`Processing ${pdfFiles.length} report(s) concurrently...`);

    // Animate steps
    for (let step = 1; step <= 4; step++) {
      setCurrentStep(step);
      if (step < 4) await new Promise(r => setTimeout(r, 400));
    }

    const errors = [];

    const promises = pdfFiles.map(async (file) => {
      try {
        const form = new FormData();
        form.append('file', file);
        const { data } = await axios.post(`${API}/upload-report`, form, {
          headers: { 'Content-Type': 'multipart/form-data' },
        });
        data._fileName = file.name;
        
        // Update results incrementally
        setResults(prev => [...prev, data]);
        // Call onExtracted for EACH file — App.jsx merges non-null values
        // 4th arg: report_ranges ({schema_field: {unit, lo, hi}}) so App can pass it to /predict
        onExtracted(data.blood_markers, data.raw_parameters, data.masked_header, data.report_ranges);
        return { success: true };
      } catch (err) {
        const msg = err.response?.data?.detail || `Failed to process ${file.name}`;
        return { success: false, msg };
      }
    });

    const outcomes = await Promise.all(promises);
    outcomes.forEach(o => {
      if (!o.success) errors.push(o.msg);
    });

    if (errors.length > 0) {
      setError(errors.join(' | '));
    }

    setUploadProgress('');
    setUploading(false);
    setCurrentStep(0);

    // Scroll to form
    setTimeout(() => {
      document.getElementById('manual-entry-form')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 400);
  };

  /* ── File input handler ── */
  const handleFileInput = (e) => {
    const files = Array.from(e.target.files || []);
    if (files.length > 0) handleFiles(files);
    // Reset input so same file can be re-uploaded
    e.target.value = '';
  };

  /* ── Download masked PDF ── */
  const downloadMaskedPdf = (result) => {
    if (!result?.masked_pdf_b64) return;
    const byteChars  = atob(result.masked_pdf_b64);
    const byteArr    = new Uint8Array([...byteChars].map(c => c.charCodeAt(0)));
    const blob       = new Blob([byteArr], { type: 'application/pdf' });
    const url        = URL.createObjectURL(blob);
    const a          = document.createElement('a');
    a.href           = url;
    a.download       = `anonymized_${result._fileName || 'report'}.pdf`;
    a.click();
    URL.revokeObjectURL(url);
  };

  /* ── Render status badge ── */
  const StatusBadge = ({ status }) => {
    const cfg = STATUS_COLORS[status] || STATUS_COLORS.Unknown;
    return (
      <span className="param-status-badge" style={{ background: cfg.bg, color: cfg.text }}>
        {cfg.label}
      </span>
    );
  };

  /* ── Aggregated stats ── */
  const totalFilled = results.reduce((sum, r) => sum + (r.filled_cbc_fields ?? 0), 0);
  const totalParams = results.reduce((sum, r) => sum + (r.raw_parameters?.length ?? 0) + (r.unmapped_tests?.length ?? 0), 0);

  /* ── All params from all uploads ── */
  const allParams = results.flatMap(r => [
    ...(r.raw_parameters || []).map(p => ({ ...p, _source: r._fileName })),
    ...(r.unmapped_tests || []).map(p => ({ ...p, _source: r._fileName })),
  ]);

  return (
    <div className="pdf-upload-block">
      {/* Header */}
      <div className="pdf-block-header">
        <div className="pdf-block-title">
          <span className="pdf-block-icon">📋</span>
          <div>
            <h3>Upload Lab Report PDFs</h3>
            <p>Auto-extract and fill parameters — supports up to 3 reports at once</p>
          </div>
        </div>
        <div className="pdf-block-badges">
          <span className="pdf-feature-badge">🔒 PII Masked</span>
          <span className="pdf-feature-badge">🧬 LOINC Mapped</span>
          <span className="pdf-feature-badge">📑 Multi-Report</span>
        </div>
      </div>

      {/* Drop Zone — always visible for adding more PDFs */}
      {!uploading && (
        <div
          className={`pdf-drop-zone ${dragging ? 'dragging' : ''}`}
          onDragOver={onDragOver}
          onDragLeave={onDragLeave}
          onDrop={onDrop}
          onClick={() => inputRef.current?.click()}
          role="button"
          tabIndex={0}
          onKeyDown={e => e.key === 'Enter' && inputRef.current?.click()}
        >
          <input
            ref={inputRef}
            type="file"
            accept=".pdf"
            multiple
            style={{ display: 'none' }}
            onChange={handleFileInput}
          />
          <div className="pdf-drop-content">
            <div className="pdf-drop-icon">{results.length > 0 ? '➕' : '📂'}</div>
            <p className="pdf-drop-primary">
              {results.length > 0 ? 'Drop additional report PDFs here' : 'Drag & drop your lab report PDFs here'}
            </p>
            <p className="pdf-drop-secondary">or <span className="pdf-browse-link">click to browse</span></p>
            <p className="pdf-drop-hint">
              Select up to 3 PDFs at once (CBC, Metabolic, Thyroid) · Max 20 MB each
            </p>
          </div>
        </div>
      )}

      {/* Processing Stepper */}
      {uploading && (
        <div className="pdf-stepper">
          {STEPS.map(step => {
            const isDone    = currentStep > step.id;
            const isActive  = currentStep === step.id;
            return (
              <div key={step.id} className={`pdf-step ${isDone ? 'done' : ''} ${isActive ? 'active' : ''}`}>
                <div className="pdf-step-icon">
                  {isDone ? '✓' : isActive ? <span className="step-spinner" /> : step.icon}
                </div>
                <span className="pdf-step-label">{step.label}</span>
                {step.id < STEPS.length && <div className={`pdf-step-connector ${isDone ? 'done' : ''}`} />}
              </div>
            );
          })}
          {uploadProgress && (
            <p style={{ textAlign: 'center', fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.5rem' }}>
              {uploadProgress}
            </p>
          )}
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="pdf-error-banner">
          <span>⚠️</span>
          <span>{error}</span>
          <button className="pdf-retry-btn" onClick={() => { setError(''); inputRef.current?.click(); }}>
            Try Again
          </button>
        </div>
      )}

      {/* Success Result Panel — shows aggregate from all uploads */}
      {results.length > 0 && (
        <div className="pdf-result-panel">
          {/* Summary bar */}
          <div className="pdf-result-summary">
            <div className="pdf-result-stat">
              <span className="stat-value">{results.length}</span>
              <span className="stat-label">Reports uploaded</span>
            </div>
            <div className="pdf-result-stat">
              <span className="stat-value">{totalFilled}</span>
              <span className="stat-label">Fields filled</span>
            </div>
            <div className="pdf-result-stat">
              <span className="stat-value">{totalParams}</span>
              <span className="stat-label">Parameters extracted</span>
            </div>
            <div className="pdf-result-stat">
              <span className="stat-value">
                {results.map(r => r.report_type).filter((v, i, a) => a.indexOf(v) === i).join(', ')}
              </span>
              <span className="stat-label">Report types</span>
            </div>
          </div>

          <div className="pdf-result-notice">
            ✅ Values auto-filled below. Review and adjust any field before running analysis.
          </div>

          {/* Per-report cards */}
          {results.map((result, idx) => (
            <div key={idx} style={{
              background: 'var(--bg-input)', padding: '0.8rem 1rem', borderRadius: 'var(--radius-sm)',
              marginBottom: '0.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center',
            }}>
              <div>
                <p style={{ fontWeight: 600, fontSize: '0.85rem', color: 'var(--text-primary)' }}>
                  📄 {result._fileName || `Report ${idx + 1}`}
                </p>
                <p style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
                  {result.report_type} · {result.filled_cbc_fields} fields · {result.page_count} page(s)
                </p>
              </div>
              <button
                className="pdf-action-btn secondary"
                style={{ padding: '0.3rem 0.7rem', fontSize: '0.72rem' }}
                onClick={() => downloadMaskedPdf(result)}
              >
                📥 Download
              </button>
            </div>
          ))}

          {/* Action buttons */}
          <div className="pdf-result-actions">
            <button className="pdf-action-btn secondary" onClick={() => setShowParams(v => !v)}>
              {showParams ? '▲' : '▼'} All Extracted Parameters ({allParams.length})
            </button>
            <button className="pdf-action-btn ghost" onClick={() => { setResults([]); setError(''); }}>
              Clear All
            </button>
          </div>

          {/* All extracted parameters table */}
          {showParams && allParams.length > 0 && (
            <div className="pdf-param-table-wrapper">
              <h4>🧬 All Extracted Parameters</h4>
              <div className="pdf-param-table-scroll">
                <table className="pdf-param-table">
                  <thead>
                    <tr>
                      <th>Test</th>
                      <th>Value</th>
                      <th>Unit</th>
                      <th>Reference Range</th>
                      <th>Status</th>
                      <th>Schema Field</th>
                      <th>Source</th>
                    </tr>
                  </thead>
                  <tbody>
                    {allParams.map((p, i) => (
                      <tr key={i} className={`param-row ${(p.status || '').toLowerCase()}`}>
                        <td className="param-name">{p.test_name}</td>
                        <td className="param-value">{p.value ?? '—'}</td>
                        <td className="param-unit">{p.unit || '—'}</td>
                        <td className="param-range">{p.reference_range_raw || '—'}</td>
                        <td><StatusBadge status={p.status} /></td>
                        <td className="param-loinc" style={{ color: p.schema_field ? 'var(--success)' : 'var(--text-muted)' }}>
                          {p.schema_field || '(unmapped)'}
                        </td>
                        <td className="param-loinc" style={{ fontSize: '0.7rem' }}>{p._source || '—'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
