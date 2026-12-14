# ARGUS Sentinel - Gateway API Microservice

Central API Gateway, reverse proxy, and bidirectional WebSocket telemetry router for the ARGUS Sentinel platform.

## Quickstart Instructions

```bash
cd services/gateway-api
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

Interactive Swagger documentation: `http://localhost:8000/docs`
