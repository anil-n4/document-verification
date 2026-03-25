function ProgressBar({ value, color }) {
  return (
    <div className="progress-bar">
      <div
        className="progress-fill"
        style={{ width: `${Math.round(value * 100)}%`, background: color }}
      />
    </div>
  )
}

function verdictMeta(decision) {
  const d = (decision || '').toLowerCase()
  if (d.includes('genuine') || d.includes('authentic'))
    return { cls: 'genuine', icon: '✅', color: 'var(--color-success)', barColor: '#22c55e', label: 'Genuine' }
  if (d.includes('suspicious') || d.includes('review'))
    return { cls: 'suspicious', icon: '⚠️', color: 'var(--color-warning)', barColor: '#f59e0b', label: 'Suspicious' }
  return { cls: 'forged', icon: '🚫', color: 'var(--color-danger)', barColor: '#ef4444', label: 'Forged' }
}

export default function ResultPanel({ result, preview, onReset }) {
  const meta = verdictMeta(result.decision)
  const confidence = result.confidence_score ?? 0
  const risk = result.risk_percentage ?? 0
  const scores = result.module_scores ?? {}
  const extracted = result.extracted_data ?? {}

  const moduleLabels = { ocr: 'OCR Confidence', ela: 'ELA Integrity', database: 'DB Match' }

  return (
    <div>
      {/* Header verdict */}
      <div className={`result-panel animate-fade-in`}>
        <div className={`result-header ${meta.cls}`}>
          <span className="result-icon">{meta.icon}</span>
          <div>
            <div className="result-title" style={{ color: meta.color }}>
              {meta.label}
            </div>
            <div className="result-subtitle">
              Confidence {Math.round(confidence * 100)}% · Risk {risk}% ·{' '}
              Processed in {Math.round(result.processing_time_ms ?? 0)}ms
            </div>
          </div>
          {result.requires_manual_review && (
            <div className="badge badge-amber" style={{ marginLeft: 'auto' }}>
              Manual Review Required
            </div>
          )}
        </div>

        <div className="result-body">
          {/* Left column */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
            {/* Confidence */}
            <div className="result-metric">
              <h4>Confidence Score</h4>
              <div className="result-metric-value" style={{ color: meta.color }}>
                {Math.round(confidence * 100)}%
              </div>
              <div style={{ marginTop: '0.75rem' }}>
                <ProgressBar value={confidence} color={meta.barColor} />
              </div>
            </div>

            {/* Module scores */}
            <div>
              <h4 style={{ fontSize: 'var(--font-size-xs)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.08em', color: 'var(--color-text-muted)', marginBottom: '1rem' }}>
                Module Scores
              </h4>
              <div className="module-scores">
                {Object.entries(scores).map(([key, val]) => (
                  <div className="module-score-row" key={key}>
                    <div className="module-score-header">
                      <span>{moduleLabels[key] ?? key}</span>
                      <span>{Math.round(val * 100)}%</span>
                    </div>
                    <ProgressBar value={val} color={val > 0.65 ? '#22c55e' : val > 0.4 ? '#f59e0b' : '#ef4444'} />
                  </div>
                ))}
              </div>
            </div>

            {/* Extracted fields */}
            {Object.keys(extracted).length > 0 && (
              <div>
                <h4 style={{ fontSize: 'var(--font-size-xs)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.08em', color: 'var(--color-text-muted)', marginBottom: '0.75rem' }}>
                  Extracted Data
                </h4>
                <div className="result-info-grid">
                  {Object.entries(extracted).map(([k, v]) => (
                    <div className="result-info-row" key={k}>
                      <span>{k}</span>
                      <span>{v || '—'}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Right column */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
            {/* Heatmap */}
            {result.heatmap_base64 && (
              <div>
                <h4 style={{ fontSize: 'var(--font-size-xs)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.08em', color: 'var(--color-text-muted)', marginBottom: '0.75rem' }}>
                  Forgery Heatmap (ELA)
                </h4>
                <div className="heatmap-box">
                  <img
                    src={`data:image/png;base64,${result.heatmap_base64}`}
                    alt="ELA Forgery Heatmap"
                  />
                </div>
              </div>
            )}

            {/* OCR Text */}
            {result.ocr_text && (
              <div>
                <h4 style={{ fontSize: 'var(--font-size-xs)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.08em', color: 'var(--color-text-muted)', marginBottom: '0.75rem' }}>
                  Raw OCR Text
                </h4>
                <pre style={{
                  background: 'rgba(255,255,255,0.03)',
                  border: '1px solid var(--color-border)',
                  borderRadius: 'var(--radius-md)',
                  padding: '1rem',
                  fontSize: 'var(--font-size-xs)',
                  color: 'var(--color-text-secondary)',
                  whiteSpace: 'pre-wrap',
                  wordBreak: 'break-word',
                  maxHeight: '180px',
                  overflowY: 'auto',
                  fontFamily: 'monospace',
                }}>
                  {result.ocr_text}
                </pre>
              </div>
            )}

            {/* Explanations */}
            {result.explanations?.length > 0 && (
              <div>
                <h4 style={{ fontSize: 'var(--font-size-xs)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.08em', color: 'var(--color-text-muted)', marginBottom: '0.75rem' }}>
                  AI Explanations
                </h4>
                <ul className="explanation-list">
                  {result.explanations.map((ex, i) => (
                    <li key={i} className="explanation-item">{ex}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>

        <div className="result-footer">
          <div style={{ display: 'flex', gap: '0.75rem', justifyContent: 'flex-end' }}>
            <button className="btn btn-outline" onClick={onReset} id="verify-another-btn">
              🔄 &nbsp;Verify Another
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
