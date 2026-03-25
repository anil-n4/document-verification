# DocVerify AI — Fake Document Detection System

AI-powered document verification using OCR, image forensics (ELA), and real-time database cross-checking.

## Architecture

```
React Frontend (Vite)  →  Node.js (Express)  →  Python (FastAPI AI)
   Port 5173                Port 3000               Port 8000
```

## Project Structure

```
fake-doc-detection1/
├── frontend/              # React + Vite frontend (NEW)
│   ├── src/
│   │   ├── components/
│   │   │   ├── Navbar.jsx
│   │   │   ├── Hero.jsx
│   │   │   ├── TrustedStrip.jsx
│   │   │   ├── Features.jsx
│   │   │   ├── HowItWorks.jsx
│   │   │   ├── UploadSection.jsx
│   │   │   ├── ResultPanel.jsx
│   │   │   ├── StatsBanner.jsx
│   │   │   ├── CtaSection.jsx
│   │   │   └── Footer.jsx
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── index.html
│   └── vite.config.js
│
├── backend-node/          # Node.js Express gateway
│   ├── server.js
│   └── package.json
│
├── ai-python/             # Python FastAPI AI service
│   ├── main.py
│   ├── requirements.txt
│   └── modules/
│       ├── ocr_extraction.py
│       ├── forgery_detection.py
│       ├── decision_engine.py
│       ├── confidence_scorer.py
│       ├── preprocessing.py
│       └── validation.py
│
└── document-verification/ # Legacy documentation only
```

## Quick Start

### 1. Start Python AI Service (Terminal 1)
```bash
cd ai-python
pip install -r requirements.txt
python main.py
# → http://localhost:8000
```

### 2. Start Node.js Backend (Terminal 2)
```bash
cd backend-node
npm install
npm start
# → http://localhost:3000
```

### 3. Start React Frontend (Terminal 3)
```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

## API Endpoints

| Service    | Port | Endpoint        | Description              |
|------------|------|-----------------|--------------------------|
| Node.js    | 3000 | `POST /analyze` | Upload & analyze doc     |
| Node.js    | 3000 | `GET /health`   | Check both services      |
| Python     | 8000 | `POST /process` | AI processing (internal) |
| Python     | 8000 | `GET /docs`     | FastAPI Swagger UI       |

## Response Format

```json
{
  "success": true,
  "data": {
    "decision": "Genuine",
    "confidence_score": 0.87,
    "risk_percentage": 13,
    "ocr_text": "...",
    "extracted_data": { "Name": "John Doe", "ID Number": "123456789" },
    "module_scores": { "ocr": 0.92, "ela": 0.85, "database": 0.6 },
    "explanations": ["OCR confidence high", "No ELA anomalies detected"],
    "heatmap_base64": "...",
    "processing_time_ms": 2100
  }
}
```
