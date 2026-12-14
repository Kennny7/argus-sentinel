# ARGUS Sentinel - Threat Intelligence, 3D Topology & HITL Module

Provides OSINT entity matching, 3D spatial threat topology profiling, and Human-in-the-Loop review.

## Module Tree Structure

```text
services/intelligence-hitl-service/
├── Dockerfile
├── pyproject.toml
├── README.md
└── src/
    ├── config.py
    ├── entity_matcher.py
    ├── hitl_engine.py
    ├── main.py
    └── topology_3d_engine.py
```

## Workflow Diagram

```mermaid
flowchart TD
    Intel[Scraped News & Text Entities] --> Matcher[OSINT Vector & Text Matcher]
    Matcher --> POIDatabase[(Verified POI Database\nZero Null Values)]

    Matcher --> MatchEval{Confidence >= 0.92?}
    MatchEval -- No --> HITLQueue[(HITL Review Queue)]
    MatchEval -- Yes --> ConfirmedAlert[Tactical Broadcast]

    Intel --> TopoGen[3D Threat Topology Engine]
    TopoGen --> TopologyDB[(3D Topology DB)]

    HITLQueue --> Operator[Human Analyst Review]
    Operator --> AuditCommit[(Audit Trail Log)]
```

<details>
<summary>Click to Expand Endpoints and Capabilities</summary>

### Endpoints
- `POST /intel/match/vector`: Search vector space with 128-d probe embedding.
- `POST /intel/match/text`: Search enrolled dossiers by text keywords.
- `GET /intel/subjects`: List all OSINT dossiers.
- `GET /intel/subjects/{id}`: Detailed suspect dossier.
- `GET /intel/profiles/3d/{id}`: 3D spatial risk terrain and entity network topology.
- `POST /intel/profiles/3d/reconstruct`: Build and persist 3D topology profile.
- `GET /intel/hitl/queue`: Items awaiting human confirmation.
- `POST /intel/hitl/verify`: Operator verification decision commit.
</details>
