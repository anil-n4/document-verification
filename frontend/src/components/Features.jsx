const features = [
  {
    icon: '🔤',
    title: 'OCR Text Extraction',
    desc: 'EasyOCR scans every character on the document — name, ID number, dates — and cross-validates against our database for instant identity confirmation.',
  },
  {
    icon: '🔬',
    title: 'Error-Level Analysis',
    desc: 'ELA forensic imaging exposes JPEG re-compression artifacts that betray digital tampering, cut-and-paste edits, and photo manipulation invisible to the naked eye.',
  },
  {
    icon: '🗄️',
    title: 'Database Validation',
    desc: 'Extracted entities are checked in real-time against our verified CSV database. Unrecognised IDs are instantly flagged for manual review.',
  },
  {
    icon: '🧠',
    title: 'Decision Engine',
    desc: 'A multi-module confidence scorer weighs OCR, ELA, and DB signals together, emitting a single Genuine / Suspicious / Forged verdict with full transparency.',
  },
  {
    icon: '🌡️',
    title: 'Forgery Heatmap',
    desc: 'A colour-coded heatmap overlays the uploaded image, pinpointing the exact regions where manipulation was detected — so you see exactly what triggered the alert.',
  },
  {
    icon: '⚡',
    title: 'Sub-5s Processing',
    desc: 'The Python FastAPI AI service backed by a Node.js Express gateway handles the full pipeline in under five seconds, even for high-resolution scans.',
  },
]

export default function Features() {
  return (
    <section className="section" id="features">
      <div className="container">
        <div className="text-center" style={{ marginBottom: '3.5rem' }}>
          <p className="section-label">What We Detect</p>
          <h2 className="section-title mx-auto" style={{ maxWidth: 700 }}>
            Three AI layers. One clear verdict.
          </h2>
          <p className="section-subtitle mx-auto">
            DocVerify AI combines optical character recognition, image forensics, and
            live database cross-checking into a seamless pipeline.
          </p>
        </div>

        <div className="features-grid">
          {features.map((f, i) => (
            <div key={f.title} className={`card feature-card animate-fade-in-up delay-${(i % 3 + 1) * 100}`}>
              <div className="feature-icon">{f.icon}</div>
              <h3 className="feature-title">{f.title}</h3>
              <p className="feature-desc">{f.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
