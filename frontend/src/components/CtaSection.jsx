export default function CtaSection() {
  return (
    <section className="section cta-section" id="about">
      <div className="cta-glow" />
      <div className="container" style={{ position: 'relative', zIndex: 1 }}>
        <div className="text-center">
          <div className="badge badge-blue" style={{ margin: '0 auto 1.5rem' }}>
            <span className="dot dot-blue" />
            Open Source · MIT License
          </div>
          <h2 className="section-title mx-auto" style={{ maxWidth: 700 }}>
            Ready to fight document fraud?
          </h2>
          <p className="section-subtitle mx-auto" style={{ marginBottom: '2.5rem' }}>
            DocVerify AI is fully open-source. Clone the repo, run both services,
            and start detecting forgeries in minutes — no cloud dependency needed.
          </p>
          <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', flexWrap: 'wrap' }}>
            <a href="#verify" className="btn btn-primary btn-lg">
              🔍 &nbsp;Try It Now
            </a>
            <a
              href="https://github.com"
              target="_blank"
              rel="noopener noreferrer"
              className="btn btn-outline btn-lg"
            >
              ⭐ &nbsp;Star on GitHub
            </a>
          </div>

          <div style={{ marginTop: '3rem', display: 'flex', gap: '0.75rem', flexWrap: 'wrap', justifyContent: 'center' }}>
            {['Node.js', 'Python FastAPI', 'EasyOCR', 'OpenCV', 'React + Vite', 'ELA Forensics'].map((t) => (
              <span key={t} style={{
                padding: '6px 14px',
                borderRadius: '9999px',
                border: '1px solid var(--color-border)',
                fontSize: '0.75rem',
                color: 'var(--color-text-muted)',
                fontWeight: 600,
                letterSpacing: '0.04em',
              }}>
                {t}
              </span>
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}
