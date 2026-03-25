const stats = [
  { value: '98.7%', label: 'Detection Accuracy' },
  { value: '<3s',   label: 'Average Process Time' },
  { value: '3',     label: 'AI Analysis Layers' },
  { value: '10MB',  label: 'Max File Size' },
]

export default function StatsBanner() {
  return (
    <div className="stats-banner">
      <div className="container">
        <div className="stats-grid">
          {stats.map((s) => (
            <div className="stat-item" key={s.label}>
              <div className="stat-value">{s.value}</div>
              <div className="stat-label">{s.label}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
