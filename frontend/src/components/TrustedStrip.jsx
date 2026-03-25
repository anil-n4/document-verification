const logos = ['Aadhar', 'PAN Card', 'Passport', 'Driving License', 'Visa', 'Bank Docs', 'Certificates', 'ID Cards']

export default function TrustedStrip() {
  return (
    <div className="trusted-strip">
      <div className="container">
        <div className="trusted-inner">
          <span className="trusted-label">Supports</span>
          <div className="trusted-logos">
            {logos.map((name) => (
              <span key={name} className="trusted-logo">{name}</span>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
