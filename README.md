# AgroPredict — Starter (Full)

This package contains a full starter project for AgroPredict:
- Frontend: React + Tailwind
- Backend: Flask (predict, weather, disaster, logs)
- Local DB: SQLite used by default

## Quick Start (Windows PowerShell)

1. Frontend:
cd frontend
# install deps
npm install
# start dev server
npm start

2. Backend:
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
# (set OPENWEATHER_KEY env var before running)
$env:OPENWEATHER_KEY = "your_openweather_key"
python app.py

Frontend assumes backend runs at http://localhost:5000
