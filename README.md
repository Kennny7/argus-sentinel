<p align="center">
  <img src="assets/branding/argus_banner.svg" alt="ARGUS Sentinel Banner" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-ARGUS%20SENTINEL-00e5ff?style=for-the-badge&logoColor=white" alt="ARGUS Sentinel">
  <img src="https://img.shields.io/badge/Architecture-Microservices-00ff9d?style=for-the-badge" alt="Microservices">
  <img src="https://img.shields.io/badge/Cost-100%25%20Free%20%26%20Open%20Source-blue?style=for-the-badge" alt="100% Free and Open Source">
  <img src="https://img.shields.io/badge/Package_Manager-uv-blueviolet?style=for-the-badge" alt="uv">
  <img src="https://img.shields.io/badge/Orchestration-Docker%20Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker Compose">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License">
</p>

<p align="center">
  <a href="#quickstart-for-beginners"><img src="https://img.shields.io/badge/Guide-Newbie%20Quickstart-00ff9d?style=flat-square" alt="Newbie Quickstart"></a>
  <a href="docs/guides/developer_guide.md"><img src="https://img.shields.io/badge/Guide-Developer%20Manual-00e5ff?style=flat-square" alt="Developer Manual"></a>
  <a href="docs/architecture/system_architecture.md"><img src="https://img.shields.io/badge/Architecture-System%20Design-blue?style=flat-square" alt="System Design"></a>
  <a href="docs/architecture/ontology_design.md"><img src="https://img.shields.io/badge/Ontology-Knowledge%20Graph-blueviolet?style=flat-square" alt="Knowledge Graph"></a>
  <a href="docs/api/openapi_specs.md"><img src="https://img.shields.io/badge/API-OpenAPI%20Specs-orange?style=flat-square" alt="OpenAPI Specs"></a>
  <a href="docs/deployment/docker_deployment.md"><img src="https://img.shields.io/badge/Deployment-Docker%20Compose-red?style=flat-square" alt="Docker Deployment"></a>
</p>

---

## Navigation & Quick Links

| Resource | Path | Description |
|---|---|---|
| **Newbie Quickstart** | [docs/guides/newbie_guide.md](docs/guides/newbie_guide.md) | Step-by-step setup tutorial assuming zero prior experience |
| **Developer Manual** | [docs/guides/developer_guide.md](docs/guides/developer_guide.md) | Deep dive into codebase extension, data schemas, and tests |
| **System Architecture** | [docs/architecture/system_architecture.md](docs/architecture/system_architecture.md) | Topology diagrams, data flows, and resilience specifications |
| **Ontology & Graph Design** | [docs/architecture/ontology_design.md](docs/architecture/ontology_design.md) | Relational triples, entity definitions, and reasoning agent |
| **OpenAPI Specifications** | [docs/api/openapi_specs.md](docs/api/openapi_specs.md) | Exhaustive REST endpoint contracts and WebSocket payloads |
| **Docker Deployment** | [docs/deployment/docker_deployment.md](docs/deployment/docker_deployment.md) | Production hardening, container scaling, and volume management |

---

## Overview

**ARGUS SENTINEL** is an open-source, microservices-based regional crime intelligence, autonomous web news scraping, and predictive forecasting platform built for municipal safety analysis.

Designed as a **100% free, open-source microservices ecosystem**, ARGUS Sentinel processes unstructured text, police blotters, CAD dispatches, and live scraped internet news to map current regional crime rates and forecast future crime trends:

1. **RNN Temporal Crime-Rate Forecaster**: Trains a Recurrent Neural Network (Elman RNN with Backpropagation Through Time) on regional daily crime-rate sequences to forecast multi-step future crime rates, trend directions (`RISING`, `STABLE`, `DECLINING`), and risk tiers across urban sectors, alongside `RNN`, `Hybrid`, and `Moving Avg` forecasting modes.
2. **Dual-Head Severity & Text NLP Engine**: Predicts continuous severity ratings (10 to 100) and categorical tiers (`Low`, `Medium`, `High`, `Critical`) using Gradient Boosting, Random Forest ensembles, and TF-IDF + Logistic Regression text classification on news and report summaries.
3. **Autonomous Internet News & Web Scraper**: Multi-mode scraping and NLP extraction engine (`Auto RSS News Scraper`, `Target Site URL Scraper`, `Raw Text / Blotter NLP`, and `OSINT Dossiers`) that fetches public-safety news from the web, classifies crime types and regions, and ingests events onto the live map.
4. **Human-in-the-Loop (HITL) Verification**: Interactive audit console that queues flagged news correlations and high-risk OSINT entity matches for manual operator verification, preserving an immutable audit trail.
5. **3D Spatial Threat Topology & Crime Ontology Agent**: Interactive Three.js 3D threat-terrain and entity-network visualizer paired with a NetworkX multi-hop knowledge graph and local LLM inference endpoints (Gemma, Llama, DeepSeek) for autonomous briefings.
6. **Multi-Mode Regional Map Dashboard**: Interactive dark-matter cartography with switchable map modes (`Live Incidents`, `Current Regional Crime Rates`, `RNN Future Forecast`), live WebSocket updates, and stream connector telemetry.

---

## Project Tree Structure

```text
argus-sentinel/
├── .env.example                                  # Master environment configuration template
├── .gitignore                                    # Git ignore rules
├── docker-compose.yml                            # Multi-container orchestration (All 6 microservices + Redpanda + Redis)
├── LICENSE.md                                    # MIT Open Source License
├── README.md                                     # Comprehensive platform master documentation
├── assets/
│   └── branding/
│       ├── argus_banner.svg                      # Platform banner with tactical vector styling
│       └── argus_icon.svg                        # Sentinel radar application icon
├── data/
│   ├── crime_records/
│   │   └── crime_settlement_data.json            # 320+ municipal incident records with ZERO null values
│   ├── intelligence/
│   │   ├── 3d_topology_profiles.json             # 3D regional risk terrain & entity network topology profiles
│   │   └── persons_of_interest.json              # Verified OSINT dossiers, 128-d embeddings, and social footprints
│   ├── news_cache/
│   │   └── scraped_news_seed.json                # Deterministic offline news cache fallback
│   └── ontology/
│       └── urban_crime_ontology.json             # Knowledge graph classes, relationships, and verified triples
├── docs/
│   ├── api/
│   │   └── openapi_specs.md                      # Consolidated REST and WebSocket API contracts
│   ├── architecture/
│   │   ├── ontology_design.md                    # Knowledge graph schema and relational definitions
│   │   └── system_architecture.md                # System topology, sequence flows, and component specs
│   ├── deployment/
│   │   └── docker_deployment.md                  # Container deployment, resource limits, and network isolation
│   ├── guides/
│   │   ├── developer_guide.md                    # Contributor guide, extension recipes, and coding standards
│   │   └── newbie_guide.md                       # Beginner setup instructions with zero assumed knowledge
│   └── modules/
│       ├── crime_prediction.md                   # ML severity, text NLP, and RNN forecasting microservice guide
│       ├── gateway_api.md                        # Central gateway and WebSocket router guide
│       ├── intelligence_hitl.md                  # OSINT matching, 3D topology, and HITL verification guide
│       ├── ontology_agent.md                     # Knowledge graph and autonomous agent guide
│       ├── stream_ingestion.md                   # Autonomous news scraper and stream ingestion guide
│       └── tactical_dashboard.md                 # Multi-mode regional command dashboard guide
├── scripts/
│   └── generate_seeds.py                         # Deterministic dataset synthesizer ensuring zero null values
├── services/
│   ├── crime-prediction-service/                 # Microservice 1: ML Severity, Text NLP & RNN Forecasting (Port 8001)
│   │   ├── Dockerfile
│   │   ├── pyproject.toml
│   │   ├── README.md
│   │   └── src/
│   │       ├── config.py
│   │       ├── hotspot_forecaster.py
│   │       ├── main.py
│   │       ├── model_trainer.py
│   │       ├── rnn_forecaster.py
│   │       └── text_classifier.py
│   ├── gateway-api/                              # Microservice 2: Central API Gateway & WebSocket Hub (Port 8000)
│   │   ├── Dockerfile
│   │   ├── pyproject.toml
│   │   ├── README.md
│   │   └── src/
│   │       ├── config.py
│   │       ├── main.py
│   │       └── websocket_manager.py
│   ├── intelligence-hitl-service/                # Microservice 3: OSINT Matching, 3D Topology & HITL (Port 8002)
│   │   ├── Dockerfile
│   │   ├── pyproject.toml
│   │   ├── README.md
│   │   └── src/
│   │       ├── config.py
│   │       ├── entity_matcher.py
│   │       ├── hitl_engine.py
│   │       ├── main.py
│   │       └── topology_3d_engine.py
│   ├── ontology-agent-service/                   # Microservice 4: Knowledge Graph & Autonomous AI Agent (Port 8004)
│   │   ├── Dockerfile
│   │   ├── pyproject.toml
│   │   ├── README.md
│   │   └── src/
│   │       ├── agent_reasoner.py
│   │       ├── config.py
│   │       ├── graph_engine.py
│   │       └── main.py
│   ├── stream-ingestion-service/                 # Microservice 5: Autonomous Web/RSS News Scraper & Streams (Port 8003)
│   │   ├── Dockerfile
│   │   ├── pyproject.toml
│   │   ├── README.md
│   │   └── src/
│   │       ├── config.py
│   │       ├── main.py
│   │       └── connectors/
│   │           ├── batch_loader.py
│   │           ├── geojson_stream.py
│   │           ├── kafka_connector.py
│   │           ├── news_scraper.py
│   │           └── redis_connector.py
│   └── tactical-dashboard/                       # Microservice 6: Multi-Mode Regional Command Frontend (Port 3000)
│       ├── Dockerfile
│       ├── pyproject.toml
│       ├── README.md
│       ├── public/
│       │   └── index.html                        # Multi-mode Leaflet map, News Scraper, Three.js 3D & HITL UI
│       └── src/
│           └── main.py
└── tests/
    ├── integration/
    │   └── test_gateway.py                       # End-to-end API gateway, news scrape, and RNN forecast tests
    └── unit/
        ├── test_intelligence.py                  # OSINT vector/text matching, 3D topology, and HITL tests
        ├── test_ontology.py                      # Knowledge graph traversal tests
        ├── test_prediction.py                    # ML severity, text NLP, hotspot, and RNN forecasting tests
        └── test_scraper.py                       # Autonomous RSS/HTML/text news scraping and extraction tests
```

---

## High-Level System Architecture Diagram

```text
+-------------------------------------------------------------------------------------------------+
|                                  TACTICAL COMMAND CENTER UI                                     |
|                                    (Port 3000 / Web Browser)                                    |
|                                                                                                 |
|  [Multi-Mode Map & RNN]  [News & Text Scraper]  [3D Topology]  [HITL Audit]  [AI Investigator]  |
+-------------------------------------------------------------------------------------------------+
                                                |
                                        HTTP REST / WebSockets
                                                 |
                                                 v
+-------------------------------------------------------------------------------------------------+
|                                    CENTRAL GATEWAY API                                          |
|                                        (Port 8000)                                              |
|                                                                                                 |
|         - Reverse Proxy Routing                    - WebSocket Telemetry Broadcasting           |
|         - Regional Crime Rate Aggregation          - Circuit Breaking & Heuristic Fallbacks     |
+-------------------------------------------------------------------------------------------------+
          |                           |                           |                       |
     HTTP Internal               HTTP Internal               HTTP Internal           HTTP Internal
          |                           |                           |                       |
          v                           v                           v                       v
+-------------------+       +-------------------+       +-------------------+   +-----------------+
| CRIME PREDICTION  |       | INTELLIGENCE &    |       | STREAM & NEWS     |   | ONTOLOGY AGENT  |
|  SERVICE (:8001)  |       |  HITL (:8002)     |       | INGESTION (:8003) |   | SERVICE (:8004) |
|                   |       |                   |       |                   |   |                 |
| - Elman RNN Model |       | - OSINT Vector &  |       | - Auto RSS Scraper|   | - NetworkX Multi|
| - GradientBoosting|       |   Text Matcher    |       | - Web URL Scraper |   |   DiGraph Engine|
| - RandomForest Reg|       | - 3D Threat Mesh  |       | - Text NLP Parser |   | - Local LLM     |
| - Text Classifier |       | - HITL Audit Queue|       | - Kafka / Redis   |   |   Investigator  |
+-------------------+       +-------------------+       +-------------------+   +-----------------+
          |                           |                           |                       |
          +---------------------------+---------------------------+-----------------------+
                                                  |
                                                  v
                      +-------------------------------------------------------+
                      |               OPEN SOURCE STORAGE & BROKERS           |
                      |  - Redpanda Message Broker (Port 9092)                |
                      |  - Redis Cache & Streams (Port 6379)                  |
                      |  - Local Deterministic JSON & NumPy Weight Stores     |
                      +-------------------------------------------------------+
```

---

## End-to-End System Workflow Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Operator as Command Operator
    participant UI as Tactical Dashboard (:3000)
    participant GW as Gateway API (:8000)
    participant Ingest as News & Stream Ingestion (:8003)
    participant Pred as Crime Prediction & RNN (:8001)
    participant Intel as Intelligence & HITL (:8002)
    participant Agent as Ontology Agent (:8004)

    Note over Ingest: Step 1: Autonomous News Scraping & Text Extraction
    Operator->>UI: Trigger Auto RSS / Web URL / Text Scraper
    UI->>GW: POST /api/v1/news/scrape
    GW->>Ingest: Scrape & Extract Crime Type, Region & Entities
    Ingest-->>UI: Structured News Intelligence Cards
    Operator->>UI: Click [INGEST TO MAP]
    UI->>GW: POST /api/v1/incidents
    GW->>Pred: Score Severity & Update Regional History
    Pred-->>GW: Severity Score & Tier
    GW->>UI: Broadcast NEW_INCIDENT_ALERT (WebSocket)

    Note over Pred: Step 2: Regional Crime Rates & RNN Future Forecast
    Operator->>UI: Switch Map to [RNN FUTURE FORECAST] Mode
    UI->>GW: GET /api/v1/predictions/regions/forecast
    GW->>Pred: Run Elman RNN Multi-Step Sequence Inference
    Pred-->>UI: Predicted Future Regional Rates & Trend Deltas

    Note over Intel: Step 3: Human-in-the-Loop Audit
    Operator->>UI: Review Flagged Intelligence Record
    UI->>GW: Commit Audit Decision: [APPROVE_MATCH]
    GW->>Intel: Record Decision into Immutable Audit Trail

    Note over Agent: Step 4: Autonomous AI Investigation
    Operator->>UI: Click [EXECUTE AUTONOMOUS INVESTIGATION]
    UI->>GW: Request Target Analysis (POI-8821)
    GW->>Agent: Traverse Knowledge Graph & Query Local LLM
    Agent-->>UI: Return Synthesized Dossier & Tactical Recommendations
```

---

## Quickstart for Beginners

<details open>
<summary><b>Click to Expand / Collapse: 1-Command Automated Docker Setup (Recommended)</b></summary>

### Prerequisites
1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) (ensure it is running).
2. Install [Python 3.10+](https://www.python.org/downloads/) and [uv](https://docs.astral.sh/uv/getting-started/installation/).

### Step 1: Configure Environment
Open your terminal in the project directory:

```bash
# On Windows PowerShell
Copy-Item .env.example .env

# On Linux or macOS
cp .env.example .env
```

### Step 2: Start All Microservices
Run the containerized compose cluster:

```bash
docker-compose up --build
```

### Step 3: Access the Tactical Command Center
Open your browser and navigate to:
- **Tactical Dashboard**: `http://localhost:3000`
- **Central API Gateway Swagger UI**: `http://localhost:8000/docs`
- **Prediction & RNN Microservice**: `http://localhost:8001/docs`
- **Intelligence & HITL Microservice**: `http://localhost:8002/docs`
- **News Scraper & Stream Ingestion Microservice**: `http://localhost:8003/docs`
- **Ontology Agent Microservice**: `http://localhost:8004/docs`

To stop the system, press `CTRL + C` or execute:
```bash
docker-compose down
```
</details>

<details>
<summary><b>Click to Expand / Collapse: Running Microservices Individually with uv (For Developers)</b></summary>

If you want to run microservices locally without Docker, use Astral `uv`:

### Terminal 1: Start Crime Prediction & RNN Service (Port 8001)
```bash
cd services/crime-prediction-service
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --host 0.0.0.0 --port 8001 --reload
```

### Terminal 2: Start Intelligence & HITL Service (Port 8002)
```bash
cd services/intelligence-hitl-service
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --host 0.0.0.0 --port 8002 --reload
```

### Terminal 3: Start News Scraper & Stream Ingestion Service (Port 8003)
```bash
cd services/stream-ingestion-service
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --host 0.0.0.0 --port 8003 --reload
```

### Terminal 4: Start Ontology Agent Service (Port 8004)
```bash
cd services/ontology-agent-service
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --host 0.0.0.0 --port 8004 --reload
```

### Terminal 5: Start Central Gateway API (Port 8000)
```bash
cd services/gateway-api
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

### Terminal 6: Start Tactical Dashboard (Port 3000)
```bash
cd services/tactical-dashboard
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --host 0.0.0.0 --port 3000 --reload
```

Open `http://localhost:3000` in any web browser.
</details>

---

## Tactical Command Center UI Features

<details>
<summary><b>Click to Expand / Collapse: Feature Walkthrough</b></summary>

### 1. Multi-Mode Regional Crime Map
- **Live Incidents Mode**: High-contrast dark cartography plotting reported and scraped incidents sized/colored by severity tier.
- **Current Crime Rates Mode**: Regional circles summarizing incident density, daily rate per 10k, and mean severity per urban sector.
- **RNN Future Forecast Mode**: Displays multi-step future crime rates predicted by the Elman RNN (with selectable `RNN`, `Hybrid`, and `Moving Avg` models and `7/14/30-day` horizons).
- Interactive sidebar filtering, fly-to-region navigation, and a dispatch simulator.

### 2. Autonomous News & Text Intelligence Scraper
- **Auto RSS News Scraper**: Fetches live public-safety and crime news feeds from the internet with custom topic queries.
- **Target Site URL Scraper**: Scrapes arbitrary news articles or police-blotter web pages and extracts crime type, region, severity, and weapon indicators.
- **Raw Text / Blotter NLP Mode**: Parses pasted text reports or dispatch blotter lines in real time.
- **OSINT Threat Actor Dossiers**: Displays enrolled threat actor records, social footprints, and region correlations, with one-click map ingestion.

### 3. 3D Threat Topology Reconstruction View
- WebGL Three.js interactive 3D regional risk terrain and entity network constellation.
- Real-time rotation sliders for pitch, yaw, and roll alongside centrality, risk density, and dispersion metrics.
- `[SAVE 3D TOPOLOGY TO DATABASE]` persists topology profiles to `data/intelligence/3d_topology_profiles.json`.

### 4. Human-In-The-Loop (HITL) Verification Console
- Dedicated queue displaying flagged OSINT matches and critical intelligence detections.
- Accessible native modal audit dialog with `[APPROVE MATCH]`, `[REJECT FALSE POSITIVE]`, and `[ESCALATE ALERT]` actions and immutable audit logging.

### 5. Autonomous AI Agent Investigation Console
- Select any enrolled person of interest and active urban sector.
- Initiates multi-hop knowledge graph traversal and prompts local LLM endpoints (`http://10.210.8.63:8080/v1` or deterministic heuristic fallback).

### 6. Real-Time Data Stream Connectors Monitor
- Live status dashboard monitoring the Autonomous Web & RSS News Scraper, Kafka/Redpanda, Redis Streams, and CAD GeoJSON dispatches.
</details>

---

## Running Automated Tests

```bash
uv run --with pytest --with scikit-learn --with networkx --with fastapi --with httpx --with pydantic --with joblib --with numpy --with python-dotenv pytest tests/
```

Individual test files:
- `tests/unit/test_prediction.py`: Tests ML severity training, text NLP classification, hotspot clustering, and RNN future crime-rate forecasting.
- `tests/unit/test_scraper.py`: Tests RSS XML parsing, web URL HTML extraction, and raw text crime extraction.
- `tests/unit/test_intelligence.py`: Tests OSINT vector/text matching, 3D threat topology profiling, and HITL audit lifecycle.
- `tests/unit/test_ontology.py`: Tests NetworkX multi-hop knowledge graph queries.
- `tests/integration/test_gateway.py`: Tests API gateway endpoints, regional rates, RNN forecast proxy, news scrape fallback, and intelligence endpoints.

---

## Zero Null Values Guarantee

All seed datasets located in `data/` are strictly validated to contain zero null values:
- `data/crime_records/crime_settlement_data.json`: Municipal incident reports across 30 sequential days with verified coordinates, severity scores, source channels, and text summaries.
- `data/intelligence/persons_of_interest.json`: Complete OSINT dossiers including full names, aliases, normalized 128-d embeddings, social links, and criminal histories.
- `data/intelligence/3d_topology_profiles.json`: 3D spatial risk terrain and entity-network topology vertices.
- `data/ontology/urban_crime_ontology.json`: Formal classes, properties, and relational knowledge triples.

To regenerate fresh synthetic seeds at any time:
```bash
python scripts/generate_seeds.py
```

---

## Contributing and Governance

1. Maintain documentation integrity: Never use emojis in documentation or codebase comments.
2. Keep codebases modular: Every microservice must preserve its own `pyproject.toml` and Dockerfile.
3. Preserve the Human-in-the-Loop requirement: High-consequence intelligence actions must retain manual audit gates.

---

## License

This project is licensed under the terms of the [MIT License](LICENSE.md). All underlying components, libraries, and frameworks are 100% free and open source.
