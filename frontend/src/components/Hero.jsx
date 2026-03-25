export default function Hero() {
  return (
    <section className="hero" id="hero">
      <div className="hero-bg">
        <div className="hero-grid" />
        <div className="hero-glow-1" />
        <div className="hero-glow-2" />
      </div>

      <div className="container">
        <div className="hero-content animate-fade-in-up">
          <div className="hero-eyebrow">
            <span className="dot dot-green" style={{ animation: 'pulse-glow 2s ease-in-out infinite' }} />
            AI-Powered · Real-Time Detection
          </div>

          <h1 className="hero-title">
            Detect Fake Docs.{' '}
            <span className="hero-title-gradient">Instantly.</span>
          </h1>

          <p className="hero-subtitle">
            Upload any document and our AI cross-checks OCR extraction,
            image forensics (ELA), and database validation to expose fraud
            with surgical precision.
          </p>

          <div className="hero-actions">
            <a href="#verify" className="btn btn-primary btn-lg">
              🔍 &nbsp;Verify a Document
            </a>
            <a href="#how-it-works" className="btn btn-outline btn-lg">
              How It Works
            </a>
          </div>

          <div className="hero-stats">
            <div className="hero-stat">
              <div className="hero-stat-value">98.7%</div>
              <div className="hero-stat-label">Detection Accuracy</div>
            </div>
            <div className="hero-stat-divider" />
            <div className="hero-stat">
              <div className="hero-stat-value">&lt;3s</div>
              <div className="hero-stat-label">Avg Process Time</div>
            </div>
            <div className="hero-stat-divider" />
            <div className="hero-stat">
              <div className="hero-stat-value">3-Layer</div>
              <div className="hero-stat-label">AI Analysis</div>
            </div>
            <div className="hero-stat-divider" />
            <div className="hero-stat">
              <div className="hero-stat-value">100%</div>
              <div className="hero-stat-label">Private &amp; Secure</div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
