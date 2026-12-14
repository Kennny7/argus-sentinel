# ARGUS Sentinel - Tactical Dashboard Module Documentation

Multi-mode regional command center frontend providing interactive Leaflet mapping, autonomous news scraping controls, Three.js 3D threat topology visualization, Human-in-the-Loop (HITL) verification, and autonomous AI agent investigations.

## Module Tree Structure

```text
services/tactical-dashboard/
├── Dockerfile
├── pyproject.toml
├── README.md
├── public/
│   └── index.html
└── src/
    └── main.py
```

## Dashboard Interaction Flow

```mermaid
flowchart TD
    User[Analyst / Operator] --> Browser[Web Browser]
    Browser --> Server[Dashboard Web Server :3000]

    subgraph Views
        Map[Multi-Mode Regional Map & RNN Forecast]
        Scraper[Autonomous News & Text Scraper]
        Mesh[3D Threat Topology Reconstructor]
        HITL[Human-In-The-Loop Audit Station]
        Agent[Autonomous AI Agent Console]
        Streams[Stream Pipeline Monitor]
    end

    Browser --> Views
    Views <-->|WebSocket & REST| Gateway[Gateway API :8000]
```

<details>
<summary>Click to Expand Technical Capabilities</summary>

### Features
1. **Multi-Mode Regional Map**: Switch seamlessly between `Live Incidents`, `Current Crime Rates`, and `RNN Future Forecast` (`Elman RNN`, `Hybrid`, `Moving Avg`).
2. **News & Text Scraper**: Trigger RSS auto-scraping, scrape target URLs, analyze raw text, and ingest results onto the map with one click.
3. **Three.js 3D Threat Topology**: Interactive 3D risk terrain and entity network constellation with pitch, yaw, and roll controls.
4. **Human-In-The-Loop Modal**: Native `<dialog>` verification station for approving, rejecting, or escalating flagged intelligence items.
5. **Autonomous Agent Interface**: Knowledge graph traversal and local LLM briefings.
</details>
