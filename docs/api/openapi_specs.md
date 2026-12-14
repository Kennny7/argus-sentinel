# ARGUS Sentinel - OpenAPI Specifications & REST Contract

Comprehensive reference of all RESTful and WebSocket API endpoints across the ARGUS Sentinel microservices ecosystem.

## 1. Gateway API Endpoints (Port 8000)

| Method | Endpoint | Description | Request Body | Response Payload |
|---|---|---|---|---|
| `GET` | `/` | Root system status | None | Operational status and active service URLs |
| `GET` | `/health` | Health & WebSocket count | None | Status, timestamp, active sessions |
| `GET` | `/api/v1/incidents` | List municipal incidents | Query params: `sector`, `tier`, `limit` | Incident records array |
| `POST` | `/api/v1/incidents` | Ingest new incident | Incident metadata JSON | Created incident record |
| `POST` | `/api/v1/predictions/severity` | Predict incident severity | Feature dictionary | Severity score & classification tier |
| `POST` | `/api/v1/predictions/text` | Classify raw text / news | `{text, sector_hint}` | Crime type, severity score & sector |
| `GET` | `/api/v1/predictions/hotspots` | Spatial risk hotspots | None | Geographic clusters and risk ratings |
| `GET` | `/api/v1/predictions/regions/rates` | Current regional crime rates | None | Current crime rate per 10k & severity |
| `GET` | `/api/v1/predictions/regions/forecast` | RNN future crime rate forecast | Query params: `horizon`, `mode` | Multi-step predicted rates & trends |
| `POST` | `/api/v1/news/scrape` | Autonomous news/web scraper | `{mode, query, url, raw_text, max_items}` | Extracted news crime intelligence |
| `GET` | `/api/v1/news/sources` | Configured scraper feeds | None | News feed list & last scrape stats |
| `GET` | `/api/v1/intelligence/subjects` | Enrolled OSINT dossiers | None | Threat actor profiles & ratings |
| `POST` | `/api/v1/intelligence/match/text` | Text query matching on POIs | `{query_text}` | Matched threat dossiers |
| `GET` | `/api/v1/intelligence/profiles/3d/{id}` | 3D threat topology profile | None | Topology nodes, centrality, dispersion |
| `POST` | `/api/v1/intelligence/profiles/3d/reconstruct` | Save 3D topology profile | `{subject_id, full_name, pitch, yaw, roll}` | Persisted 3D topology JSON |
| `GET` | `/api/v1/intelligence/hitl/queue` | Pending human review queue | None | Items requiring operator review |
| `POST` | `/api/v1/intelligence/hitl/verify` | Submit operator verification | Verification decision JSON | Audit trail confirmation |
| `GET` | `/api/v1/ontology/query` | Full ontology graph | None | Entities and knowledge triples |
| `POST` | `/api/v1/ontology/briefing` | Agent investigation report | Subject ID & Sector JSON | Synthesized intelligence dossier |
| `GET` | `/api/v1/streams/status` | Streaming pipelines status | None | Active connectors & throughput |
| `WS` | `/ws/telemetry` | Live incident & audit stream | Bi-directional WebSocket | Real-time broadcast alerts |

---

## 2. Crime Prediction & RNN Endpoints (Port 8001)

| Method | Endpoint | Description | Request Body |
|---|---|---|---|
| `GET` | `/health` | Service health & loaded models | None |
| `POST` | `/predict/severity` | Predict severity score & tier | `{crime_type, premise_type, weapon_type, victim_age, latitude, longitude}` |
| `POST` | `/predict/batch` | High-throughput batch scoring | Array of incident feature objects |
| `POST` | `/predict/text` | Classify text / news report | `{text, sector_hint}` |
| `GET` | `/predict/hotspots` | Sector-level risk clustering | None |
| `GET` | `/predict/regions/rates` | Current regional crime rates | None |
| `GET` | `/predict/regions/forecast` | RNN multi-step rate forecast | Query: `horizon` (1-30), `mode` (`rnn`, `hybrid`, `moving_avg`) |
| `POST` | `/train` | Retrain ensemble & RNN models | None |
| `GET` | `/metrics` | Ensemble & RNN model metrics | None |

---

## 3. Intelligence & HITL Endpoints (Port 8002)

| Method | Endpoint | Description | Request Body |
|---|---|---|---|
| `GET` | `/health` | Service health & enrolled count | None |
| `POST` | `/intel/match/vector` | Cosine similarity search | `{probe_vector: float[128], threshold: float}` |
| `POST` | `/intel/match/text` | Text query entity search | `{query_text: str}` |
| `GET` | `/intel/subjects` | List all OSINT dossiers | None |
| `GET` | `/intel/subjects/{id}` | Subject intelligence dossier | None |
| `GET` | `/intel/profiles/3d/{id}` | 3D threat topology mesh | None |
| `POST` | `/intel/profiles/3d/reconstruct` | Build & save 3D topology | `{subject_id, full_name, pitch, yaw, roll, region_label}` |
| `GET` | `/intel/hitl/queue` | Human review queue items | None |
| `POST` | `/intel/hitl/verify` | Operator audit decision | `{verification_id, subject_id, decision, operator_name, operator_notes}` |

---

## 4. News Scraper & Stream Ingestion Endpoints (Port 8003)

| Method | Endpoint | Description | Request Body |
|---|---|---|---|
| `GET` | `/health` | Service health & supported formats | None |
| `POST` | `/ingest/scrape/news` | Multi-mode news & text scraper | `{mode, query, url, feed_urls, raw_text, sector_hint, max_items}` |
| `GET` | `/ingest/scrape/sources` | Configured RSS/web sources | None |
| `POST` | `/ingest/event` | Ingest stream record | `{source_protocol: str, payload: dict}` |
| `GET` | `/ingest/status` | Pipeline metrics & status | None |

---

## 5. Ontology & Agent Endpoints (Port 8004)

| Method | Endpoint | Description | Request Body |
|---|---|---|---|
| `GET` | `/health` | Service health & graph node count | None |
| `GET` | `/graph/schema` | Full knowledge ontology | None |
| `GET` | `/graph/entity/{id}` | Neighbor connections for entity | None |
| `POST` | `/agent/investigate` | Autonomous LLM investigation | `{subject_id: str, sector: str}` |
