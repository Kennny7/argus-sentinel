# ARGUS Sentinel - System Architecture Specification

## 1. Executive Architecture Summary

ARGUS Sentinel is an event-driven, microservices-based regional crime intelligence, autonomous web scraping, and predictive forecasting platform. It is built entirely as a self-hostable, containerized stack composed of free and open-source technologies.

## 2. Global Component Topology

```text
+-----------------------------------------------------------------------------------------+
|                                    OPERATOR / BROWSER                                   |
|                          Tactical Dashboard Web UI (:3000)                              |
+-----------------------------------------------------------------------------------------+
                                          |
                                    HTTP / WebSocket
                                          |
                                          v
+-----------------------------------------------------------------------------------------+
|                                   GATEWAY API (:8000)                                   |
|                       Reverse Proxy, Routing & WebSocket Manager                        |
+-----------------------------------------------------------------------------------------+
          |                         |                        |                     |
     Internal HTTP             Internal HTTP            Internal HTTP         Internal HTTP
          |                         |                        |                     |
          v                         v                        v                     v
+--------------------+    +--------------------+   +-------------------+  +---------------+
|  CRIME PREDICTION  |    | INTELLIGENCE &     |   | STREAM & NEWS     |  | ONTOLOGY AGENT|
|   SERVICE (:8001)  |    |  HITL (:8002)      |   | INGESTION (:8003) |  | SERVICE(:8004)|
|                    |    |                    |   |                   |  |               |
| - Elman RNN Model  |    | - OSINT Vector &   |   | - Auto RSS Scraper|  | - NetworkX    |
| - GradientBoosting |    |   Text Matcher     |   | - Web URL Scraper |  |   MultiDiGraph|
| - RandomForest Reg |    | - 3D Topology Mesh |   | - Text NLP Parser |  | - Local LLM   |
| - Text Classifier  |    | - HITL Verification|   | - Kafka / Redis   |  |   Investigator|
+--------------------+    +--------------------+   +-------------------+  +---------------+
          |                         |                        |                     |
          +-------------------------+------------------------+---------------------+
                                          |
                                          v
                     +-------------------------------------------+
                     |         PERSISTENCE & EVENT FABRIC        |
                     |  - Redpanda Broker (:9092)                |
                     |  - Redis Cache & Streams (:6379)          |
                     |  - Local JSON & NumPy Weight Stores       |
                     +-------------------------------------------+
```

## 3. Detailed Data Flow Model

```mermaid
sequenceDiagram
    autonumber
    actor Officer as Intelligence Analyst
    participant Dash as Tactical Dashboard (:3000)
    participant Gate as Gateway API (:8000)
    participant Ingest as News & Stream Ingestion (:8003)
    participant Pred as Crime Prediction & RNN (:8001)
    participant Intel as Intelligence & HITL (:8002)
    participant Agent as Ontology Agent (:8004)
    participant Store as Data Store

    Note over Ingest: Autonomous News Scraping & Text Extraction
    Officer->>Dash: Trigger RSS / Web URL / Text Scrape
    Dash->>Gate: POST /api/v1/news/scrape
    Gate->>Ingest: Scrape Web & Extract Crime Entities
    Ingest-->>Dash: Structured Crime Intelligence Cards
    Officer->>Dash: Commit Incident to Regional Map
    Dash->>Gate: POST /api/v1/incidents
    Gate->>Pred: Request Severity Score & Risk Tier
    Pred-->>Gate: Severity Score | Risk Tier | Protocol
    Gate->>Dash: Broadcast NEW_INCIDENT_ALERT (WebSocket)

    Note over Pred: Regional Crime Rate & RNN Forecasting
    Officer->>Dash: Switch to RNN Future Forecast Mode
    Dash->>Gate: GET /api/v1/predictions/regions/forecast
    Gate->>Pred: Execute Elman RNN Multi-Step Forecast
    Pred-->>Dash: Regional Predicted Rates & Trend Deltas

    Note over Officer: Human-in-the-Loop Verification
    Officer->>Dash: Review Flagged OSINT / News Match
    Dash->>Gate: Commit Decision: APPROVE_MATCH
    Gate->>Intel: Update Verification Status & Audit Log

    Note over Agent: Automated Investigation
    Officer->>Dash: Launch Autonomous Target Investigation
    Dash->>Gate: Request Investigation (POI-8821, Sector-01)
    Gate->>Agent: Traverse Knowledge Graph & Prompt Local LLM
    Agent-->>Dash: Executive Summary & Patrol Recommendations
```

<details>
<summary>Click to Expand Fault Tolerance and Scalability Features</summary>

### 1. High-Availability Messaging
The architecture employs Redpanda, a native C++ drop-in replacement for Apache Kafka. It provides low-latency event streaming without JVM overhead.

### 2. Zero-Loss Circuit Breaking
If any downstream microservice is temporarily unavailable:
- The Gateway API computes deterministic local fallback estimates for regional crime rates, RNN forecasts, and cached news feeds so dashboards remain operational.
- The Stream Ingestion engine buffers events in Redis Streams until downstream services reconnect.

### 3. Lightweight Neural & Text Inference
The Elman RNN temporal forecaster runs purely on NumPy with Backpropagation Through Time (BPTT), and the text classifier uses TF-IDF + Logistic Regression, maintaining sub-100ms training and inference on standard CPUs.
</details>
