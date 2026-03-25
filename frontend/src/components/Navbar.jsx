import { useState, useEffect } from 'react'

export default function Navbar() {
  const [scrolled, setScrolled] = useState(false)

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20)
    window.addEventListener('scroll', onScroll)
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  return (
    <nav className={`navbar ${scrolled ? 'scrolled' : ''}`}>
      <div className="container">
        <div className="nav-inner">
          <a href="#" className="nav-logo">
            <div className="nav-logo-icon">🛡️</div>
            DocVerify AI
          </a>

          <ul className="nav-links">
            <li><a href="#features">Features</a></li>
            <li><a href="#how-it-works">How It Works</a></li>
            <li><a href="#verify">Verify</a></li>
            <li><a href="#about">About</a></li>
          </ul>

          <div className="nav-cta">
            <a href="#verify" className="btn btn-primary">
              Verify Document
            </a>
          </div>
        </div>
      </div>
    </nav>
  )
}
