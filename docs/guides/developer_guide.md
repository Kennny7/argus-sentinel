# ARGUS Sentinel - Developer Guide

Architectural specifications, extension patterns, data structures, and contribution standards for software engineers extending ARGUS Sentinel.

## 1. System Design Principles

- **Zero Cloud-Vendor Lock-In**: Built entirely with open-source components (FastAPI, scikit-learn, NumPy RNN, httpx/BeautifulSoup, Redpanda, Redis Streams, Leaflet, Three.js).
- **Loose Coupling via Microservices**: Every business capability resides in an isolated directory with its own `pyproject.toml`, Dockerfile, tests, and documentation.
- **Data Integrity Guarantee**: Zero null values across municipal datasets and intelligence dossiers.
- **Human Governance by Design**: Automated classifications and OSINT entity matches feed into an audited Human-in-the-Loop (HITL) pipeline.

## 2. Global Repository Layout

```text
argus-sentinel/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── LICENSE.md
├── README.md
├── assets/
│   └── branding/
│       ├── argus_banner.svg
│       └── argus_icon.svg
├── data/
│   ├── crime_records/
│   │   └── crime_settlement_data.json
│   ├── intelligence/
│   │   ├── 3d_topology_profiles.json
│   │   └── persons_of_interest.json
│   ├── news_cache/
│   │   └── scraped_news_seed.json
│   └── ontology/
│       └── urban_crime_ontology.json
├── docs/
│   ├── api/
│   ├── architecture/
│   ├── deployment/
│   ├── guides/
│   └── modules/
├── scripts/
│   └── generate_seeds.py
└── services/
    ├── crime-prediction-service/
    ├── gateway-api/
    ├── intelligence-hitl-service/
    ├── ontology-agent-service/
    ├── stream-ingestion-service/
    └── tactical-dashboard/
```

## 3. Microservice Network Communication

```mermaid
flowchart TD
    Client[Tactical Web UI :3000] -->|HTTP / WS| Gateway[Gateway API :8000]

    Gateway -->|Internal HTTP| PredSvc[Crime Prediction & RNN :8001]
    Gateway -->|Internal HTTP| IntelSvc[Intelligence & HITL :8002]
    Gateway -->|Internal HTTP| IngestSvc[News Scraper & Streams :8003]
    Gateway -->|Internal HTTP| OntoSvc[Ontology Agent :8004]

    IngestSvc -->|Publish| Redpanda[(Redpanda / Kafka :9092)]
    IngestSvc -->|Publish| RedisStore[(Redis :6379)]

    OntoSvc -->|HTTP REST| LLMHost[Local LLM Host :8080]
```

<details>
<summary>Click to Expand Extension and Implementation Recipes</summary>

### How to Add a New Crime Forecasting or NLP Model

1. Navigate to `services/crime-prediction-service/src/`.
2. Extend `rnn_forecaster.py`, `text_classifier.py`, or `model_trainer.py`.
3. Serialize weights to `artifacts/` via `joblib` or NumPy `.npz`.
4. Expose endpoints via `services/crime-prediction-service/src/main.py` and proxy them in `services/gateway-api/src/main.py`.

### How to Add a New News Scraping Source

1. Open `services/stream-ingestion-service/src/connectors/news_scraper.py`.
2. Add your RSS/Atom feed URL or site parser rule to `DEFAULT_FEEDS`.
3. Extracted articles are automatically normalized with crime type, regional sector, and severity score.

### How to Extend Knowledge Graph Ontology

1. Edit `data/ontology/urban_crime_ontology.json`.
2. Add new entity nodes or relationships to the `knowledge_triples` array.
3. The `CrimeOntologyGraphEngine` in `services/ontology-agent-service/src/graph_engine.py` automatically rebuilds the MultiDiGraph in NetworkX on subsequent requests.
</details>

## 4. Testing Standards

Run the full automated suite from the repository root using `uv`:

```bash
uv run --with pytest --with scikit-learn --with networkx --with fastapi --with httpx --with pydantic --with joblib --with numpy --with python-dotenv pytest tests/
```
