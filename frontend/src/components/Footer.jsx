export default function Footer() {
  return (
    <footer className="footer">
      <div className="container">
        <div className="footer-top">
          <div>
            <a href="#" className="nav-logo" style={{ marginBottom: '1rem', display: 'inline-flex' }}>
              <div className="nav-logo-icon">🛡️</div>
              DocVerify AI
            </a>
            <p className="footer-brand-desc">
              AI-powered document verification using OCR, image forensics, and
              real-time database cross-checking. Built with Python FastAPI +
              Node.js + React.
            </p>
          </div>

          <div style={{ display: 'flex', gap: '4rem', flexWrap: 'wrap' }}>
            <div className="footer-links-group">
              <h4>Product</h4>
              <ul>
                <li><a href="#features">Features</a></li>
                <li><a href="#how-it-works">How It Works</a></li>
                <li><a href="#verify">Live Demo</a></li>
                <li><a href="#about">About</a></li>
              </ul>
            </div>

            <div className="footer-links-group">
              <h4>Tech Stack</h4>
              <ul>
                <li><a href="#">React + Vite</a></li>
                <li><a href="#">Node.js Express</a></li>
                <li><a href="#">Python FastAPI</a></li>
                <li><a href="#">EasyOCR + OpenCV</a></li>
              </ul>
            </div>

            <div className="footer-links-group">
              <h4>API</h4>
              <ul>
                <li><a href="http://localhost:3000" target="_blank" rel="noopener noreferrer">Node Backend</a></li>
                <li><a href="http://localhost:8000/docs" target="_blank" rel="noopener noreferrer">Python FastAPI Docs</a></li>
                <li><a href="http://localhost:3000/health" target="_blank" rel="noopener noreferrer">Health Check</a></li>
              </ul>
            </div>
          </div>
        </div>

        <div className="footer-bottom">
          <p className="footer-copy">
            © 2026 DocVerify AI. Built for document integrity.
          </p>
          <div className="footer-socials">
            <a href="#" title="GitHub" aria-label="GitHub">⚙️</a>
            <a href="#" title="Twitter" aria-label="Twitter">𝕏</a>
            <a href="#" title="LinkedIn" aria-label="LinkedIn">in</a>
          </div>
        </div>
      </div>
    </footer>
  )
}
