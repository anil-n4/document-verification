const steps = [
  { icon: '📤', title: 'Upload Document', desc: 'Drag & drop or browse a JPG, PNG or WEBP image of your document.' },
  { icon: '🔤', title: 'OCR Extraction', desc: 'AI reads every field — name, ID, date — from the document image.' },
  { icon: '🔬', title: 'Forensic Analysis', desc: 'ELA heatmap highlights tampered regions with pixel-level precision.' },
  { icon: '✅', title: 'Instant Verdict', desc: 'Genuine, Suspicious, or Forged — with a full confidence breakdown.' },
]

export default function HowItWorks() {
  return (
    <section className="section" id="how-it-works" style={{ background: 'var(--color-bg-alt)' }}>
      <div className="container">
        <div className="text-center" style={{ marginBottom: '3.5rem' }}>
          <p className="section-label">The Pipeline</p>
          <h2 className="section-title">How It Works</h2>
          <p className="section-subtitle mx-auto">
            From raw image to verified verdict in four clean steps.
          </p>
        </div>

        <div className="how-steps">
          {steps.map((s, i) => (
            <div key={s.title} className={`how-step animate-fade-in-up delay-${(i + 1) * 100}`}>
              <div className="how-step-circle">{s.icon}</div>
              <h3>{s.title}</h3>
              <p>{s.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
