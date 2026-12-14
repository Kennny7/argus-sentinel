# ARGUS Sentinel - Tactical Dashboard Microservice

Multi-mode regional command center frontend with interactive Leaflet mapping (Live Incidents, Current Regional Crime Rates, RNN Future Forecast), autonomous web/RSS news scraper controls, Three.js 3D threat topology visualization, HITL verification console, and autonomous AI agent investigation.

## Quickstart Instructions

```bash
cd services/tactical-dashboard
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --host 0.0.0.0 --port 3000 --reload
```

Open your browser to: `http://localhost:3000`
