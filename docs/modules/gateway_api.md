# ARGUS Sentinel - Gateway API Module Documentation

The central ingress and egress point of the ARGUS platform. It manages HTTP REST routing, circuit breaking, and real-time WebSocket distribution.

## Module Tree Structure

```text
services/gateway-api/
├── Dockerfile
├── pyproject.toml
├── README.md
└── src/
    ├── config.py
    ├── main.py
    └── websocket_manager.py
```

## Workflow Diagram

```mermaid
flowchart TD
    Client[Dashboard UI / External API] -->|HTTP / WebSocket| Gateway[Gateway API :8000]

    Gateway --> Router{Route Matcher}
    Router -->|/api/v1/incidents| DataIncidents[(Municipal Incident DB)]
    Router -->|/api/v1/predictions/*| PredService[Prediction & RNN :8001]
    Router -->|/api/v1/intelligence/*| IntelService[Intelligence & HITL :8002]
    Router -->|/api/v1/news/*| IngestService[News Scraper & Streams :8003]
    Router -->|/api/v1/ontology/*| OntoService[Ontology Service :8004]
    Router -->|/ws/telemetry| WSHub[WebSocket Connection Pool]

    WSHub -->|Broadcast New Alert| Client
```

<details>
<summary>Click to Expand Configuration and Parameters</summary>

### Environment Variables
- `GATEWAY_PORT`: Port to listen on (default `8000`).
- `GATEWAY_HOST`: Binding host interface (default `0.0.0.0`).
- `PREDICTION_SERVICE_URL`: Downstream prediction & RNN engine URI.
- `INTELLIGENCE_SERVICE_URL`: Downstream OSINT, 3D topology & HITL service URI.
- `INGESTION_SERVICE_URL`: Downstream news scraper & stream ingestion service URI.
- `ONTOLOGY_SERVICE_URL`: Downstream knowledge graph service URI.
</details>
