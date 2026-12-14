# ARGUS Sentinel - News Scraper & Stream Ingestion Microservice

Multi-mode ingestion engine supporting autonomous internet RSS/HTML news scraping, raw text NLP extraction, Apache Kafka / Redpanda, Redis Streams, and GeoJSON CAD dispatches.

## Quickstart Instructions

```bash
cd services/stream-ingestion-service
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --host 0.0.0.0 --port 8003 --reload
```

Interactive Swagger documentation: `http://localhost:8003/docs`
