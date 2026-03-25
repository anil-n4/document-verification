import { useState, useRef, useCallback } from 'react'
import ResultPanel from './ResultPanel'

const API_URL = 'http://localhost:3000/analyze'

export default function UploadSection() {
  const [file, setFile]           = useState(null)
  const [preview, setPreview]     = useState(null)
  const [dragOver, setDragOver]   = useState(false)
  const [loading, setLoading]     = useState(false)
  const [result, setResult]       = useState(null)
  const [error, setError]         = useState(null)
  const inputRef                  = useRef(null)

  const handleFile = useCallback((f) => {
    if (!f) return
    setFile(f)
    setResult(null)
    setError(null)
    const reader = new FileReader()
    reader.onload = (e) => setPreview(e.target.result)
    reader.readAsDataURL(f)
  }, [])

  const onDrop = (e) => {
    e.preventDefault()
    setDragOver(false)
    const dropped = e.dataTransfer.files[0]
    if (dropped) handleFile(dropped)
  }

  const onInputChange = (e) => {
    if (e.target.files[0]) handleFile(e.target.files[0])
  }

  const reset = () => {
    setFile(null)
    setPreview(null)
    setResult(null)
    setError(null)
    if (inputRef.current) inputRef.current.value = ''
  }

  const verify = async () => {
    if (!file) return
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const fd = new FormData()
      fd.append('file', file)
      const res = await fetch(API_URL, { method: 'POST', body: fd })
      const json = await res.json()
      if (!res.ok || !json.success) {
        throw new Error(json.error || `Server responded with ${res.status}`)
      }
      setResult(json.data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="section upload-section" id="verify">
      <div className="container">
        <div className="text-center" style={{ marginBottom: '3.5rem' }}>
          <p className="section-label">Live Verification</p>
          <h2 className="section-title">Upload &amp; Verify Now</h2>
          <p className="section-subtitle mx-auto">
            Drop any document image and get a real-time AI verdict in seconds.
          </p>
        </div>

        <div className="upload-container">
          {/* Left — instructions */}
          <div className="upload-info">
            <div className="badge badge-blue" style={{ marginBottom: '1rem' }}>
              <span className="dot dot-blue" />
              Free · No Sign-up · Secure
            </div>
            <h3 style={{ fontSize: 'var(--font-size-3xl)', fontWeight: 800, letterSpacing: '-0.03em', marginBottom: '0.75rem' }}>
              Instant Document<br />Intelligence
            </h3>
            <p style={{ color: 'var(--color-text-secondary)', lineHeight: 1.7, marginBottom: '2rem' }}>
              Our three-layer AI pipeline examines text integrity, image forensics,
              and database records simultaneously — giving you a transparent,
              explainable decision in under five seconds.
            </p>

            <div className="upload-steps">
              {[
                ['Select file', 'JPG · PNG · WEBP up to 10 MB'],
                ['Click Verify', 'Sends to Node.js → Python AI pipeline'],
                ['Read verdict', 'Genuine / Suspicious / Forged + full breakdown'],
              ].map(([title, sub], i) => (
                <div className="upload-step" key={title}>
                  <div className="upload-step-num">{i + 1}</div>
                  <div className="upload-step-text">
                    <h4>{title}</h4>
                    <p>{sub}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Right — drop zone / results */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            {/* Drop zone */}
            {!preview ? (
              <div
                className={`drop-zone ${dragOver ? 'drag-over' : ''}`}
                onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
                onDragLeave={() => setDragOver(false)}
                onDrop={onDrop}
                onClick={() => inputRef.current?.click()}
                role="button"
                tabIndex={0}
                onKeyDown={(e) => e.key === 'Enter' && inputRef.current?.click()}
                id="drop-zone"
              >
                <input
                  ref={inputRef}
                  type="file"
                  accept="image/jpeg,image/jpg,image/png,image/webp"
                  onChange={onInputChange}
                  id="file-input"
                />
                <div className="drop-zone-icon">📄</div>
                <h3>Drop your document here</h3>
                <p>or click to browse — JPG, PNG, WEBP accepted</p>
                <button className="btn btn-primary" onClick={(e) => { e.stopPropagation(); inputRef.current?.click() }}>
                  Browse File
                </button>
              </div>
            ) : (
              /* Preview box */
              <div className="preview-box animate-fade-in">
                <img src={preview} alt="Document preview" className="preview-img" />
                <div className="preview-overlay">
                  <span style={{ fontSize: 'var(--font-size-sm)', color: 'rgba(255,255,255,0.8)' }}>
                    📎 {file?.name}
                  </span>
                </div>
              </div>
            )}

            {/* Actions */}
            {file && !loading && !result && (
              <div style={{ display: 'flex', gap: '0.75rem' }}>
                <button className="btn btn-primary btn-lg" style={{ flex: 1 }} onClick={verify} id="verify-btn">
                  🔍 &nbsp;Verify Document
                </button>
                <button className="btn btn-outline" onClick={reset} id="reset-btn">
                  ✕
                </button>
              </div>
            )}

            {/* Loading */}
            {loading && (
              <div className="processing-state animate-fade-in">
                <div className="spinner spinner-lg" style={{ margin: '0 auto' }} />
                <h3>Analysing Document…</h3>
                <p>Running OCR · ELA forensics · Database validation</p>
              </div>
            )}

            {/* Error */}
            {error && (
              <div className="error-box animate-fade-in">
                <span style={{ fontSize: '1.2rem' }}>⚠️</span>
                <div>
                  <strong>Error:</strong> {error}
                  <br />
                  <span style={{ opacity: 0.7 }}>Make sure both Node.js (port 3000) and Python (port 8000) services are running.</span>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Results below */}
        {result && (
          <div style={{ marginTop: '3rem' }} className="animate-fade-in-up">
            <ResultPanel result={result} preview={preview} onReset={reset} />
          </div>
        )}
      </div>
    </section>
  )
}
