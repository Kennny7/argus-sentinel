# ARGUS Sentinel - News Scraper & Stream Ingestion Module

Ingestion engine supporting autonomous RSS/web news scraping, raw text NLP parsing, Apache Kafka / Redpanda, Redis Streams, and GeoJSON CAD dispatches.

## Module Tree Structure

```text
services/stream-ingestion-service/
├── Dockerfile
├── pyproject.toml
├── README.md
└── src/
    ├── config.py
    ├── main.py
    └── connectors/
        ├── batch_loader.py
        ├── geojson_stream.py
        ├── kafka_connector.py
        ├── news_scraper.py
        └── redis_connector.py
```

## Workflow Diagram

```mermaid
flowchart LR
    RSSFeeds[Internet RSS & News Sites] --> Scraper[Autonomous News Scraper]
    RawText[Unstructured Text / Blotters] --> Scraper
    KafkaBroker[Kafka / Redpanda Topics] --> Ingest[Stream Ingestion Gateway :8003]
    RedisPubSub[Redis Streams] --> Ingest
    GISFeed[CAD GeoJSON API] --> Ingest
    Scraper --> Ingest

    Ingest --> Normalizer[Crime Entity & Sector Normalizer]
    Normalizer --> Dispatcher[Internal Broadcast Broker]
    Dispatcher --> Downstream[Gateway & Prediction Services]
```

<details>
<summary>Click to Expand Connector Specifications</summary>

### Scraping & Stream Modes
- `rss_auto`: Fetches public-safety and crime news RSS/Atom feeds with optional search queries.
- `web_url`: Scrapes target web pages via HTTP + HTML parser and extracts structured crime events.
- `text_nlp`: Parses raw text lines or news paragraphs into regional crime records.
- `KafkaStreamConnector`: Publishes to topic `argus.incidents.raw`.
- `RedisStreamConnector`: Appends normalized payloads to key `argus:stream:telemetry`.
- `GeoJSONStreamParser`: Maps GIS properties to standardized coordinates.
</details>
