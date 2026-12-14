# ARGUS Sentinel - Crime Prediction & RNN Forecasting Microservice

Real-time incident severity classification, regression scoring, NLP text crime classification, spatial hotspot forecasting, and Elman RNN temporal crime-rate forecasting.

## Quickstart Instructions

```bash
cd services/crime-prediction-service
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --host 0.0.0.0 --port 8001 --reload
```

Interactive Swagger documentation: `http://localhost:8001/docs`
