# ARGUS Sentinel - Threat Intelligence, 3D Topology & HITL Microservice

OSINT vector and text entity matching, 3D spatial threat topology profiling, and Human-In-The-Loop (HITL) verification engine.

## Quickstart Instructions

```bash
cd services/intelligence-hitl-service
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --host 0.0.0.0 --port 8002 --reload
```

Interactive Swagger documentation: `http://localhost:8002/docs`
