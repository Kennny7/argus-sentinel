import logging
from typing import Dict, Any, List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

try:
    from .config import settings
    from .connectors.kafka_connector import KafkaStreamConnector
    from .connectors.redis_connector import RedisStreamConnector
    from .connectors.geojson_stream import GeoJSONStreamParser
    from .connectors.batch_loader import BatchDatasetLoader
    from .connectors.news_scraper import NewsWebScraper
except ImportError:
    from config import settings
    from connectors.kafka_connector import KafkaStreamConnector
    from connectors.redis_connector import RedisStreamConnector
    from connectors.geojson_stream import GeoJSONStreamParser
    from connectors.batch_loader import BatchDatasetLoader
    from connectors.news_scraper import NewsWebScraper

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("argus-ingestion-service")

app = FastAPI(
    title="ARGUS Multi-Source Text & News Ingestion Service",
    version="3.0.0",
    description="Multi-protocol ingestion gateway supporting autonomous web/RSS news scraping, text NLP extraction, Kafka/Redpanda, Redis Streams, and GeoJSON CAD events."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

kafka = KafkaStreamConnector(settings.KAFKA_BOOTSTRAP_SERVERS, settings.KAFKA_TOPIC_INCIDENTS)
redis_conn = RedisStreamConnector(settings.REDIS_URL)
news_scraper = NewsWebScraper(settings.NEWS_CACHE_PATH)


@app.on_event("startup")
def startup():
    kafka.connect()


@app.get("/health")
def health():
    return {
        "status": "HEALTHY",
        "service": "argus-stream-ingestion",
        "kafka_connected": kafka.is_connected,
        "supported_protocols": ["Autonomous Web/RSS Scraper", "Text NLP", "Kafka", "Redis Streams", "GeoJSON CAD", "CSV Batch"],
    }


class StreamEventPayload(BaseModel):
    source_protocol: str  # "kafka", "redis", "cad_geojson", "news_scraper", "text_nlp"
    payload: Dict[str, Any]


class NewsScrapeRequest(BaseModel):
    mode: str = "rss_auto"  # "rss_auto", "web_url", "text_nlp"
    query: Optional[str] = None
    url: Optional[str] = None
    feed_urls: Optional[List[str]] = None
    raw_text: Optional[str] = None
    sector_hint: Optional[str] = None
    max_items: int = 8


@app.post("/ingest/event")
def ingest_event(event: StreamEventPayload):
    proto = event.source_protocol.lower()
    data = event.payload

    if "geojson" in proto:
        standardized = GeoJSONStreamParser.parse_cad_dispatch(data)
    elif "text" in proto or "news" in proto:
        raw_text = str(data.get("text") or data.get("summary") or data.get("title") or "")
        parsed = news_scraper.process_raw_text(raw_text, source_name=str(data.get("source", "Stream Text")))
        standardized = parsed["articles"][0] if parsed["articles"] else data
    else:
        standardized = data

    kafka.produce_event(standardized)
    redis_conn.publish_telemetry(standardized)

    return {
        "status": "ACCEPTED",
        "protocol": event.source_protocol,
        "standardized_record": standardized,
    }


@app.post("/ingest/scrape/news")
async def scrape_news_intelligence(req: NewsScrapeRequest):
    mode = req.mode.lower().strip()
    if mode == "web_url":
        if not req.url or not req.url.strip():
            raise HTTPException(status_code=400, detail="URL is required for web_url scraping mode")
        result = await news_scraper.scrape_web_url(req.url.strip(), sector_hint=req.sector_hint)
    elif mode == "text_nlp":
        if not req.raw_text or not req.raw_text.strip():
            raise HTTPException(status_code=400, detail="raw_text is required for text_nlp mode")
        result = news_scraper.process_raw_text(req.raw_text, sector_hint=req.sector_hint)
    else:
        result = await news_scraper.scrape_rss_feeds(
            query=req.query,
            feed_urls=req.feed_urls,
            max_items=max(1, min(20, req.max_items)),
        )

    for art in result.get("articles", []):
        kafka.produce_event(art)
        redis_conn.publish_telemetry(art)

    return result


@app.get("/ingest/scrape/sources")
def get_scrape_sources():
    return {
        "sources": news_scraper.get_configured_sources(),
        "last_scrape": news_scraper.last_scrape_stats,
    }


@app.get("/ingest/status")
def ingestion_status():
    return {
        "active_pipelines": [
            {"name": "Autonomous Web & RSS News Scraper", "status": "ACTIVE", "mode": news_scraper.last_scrape_stats.get("mode", "rss_auto")},
            {"name": "Kafka / Redpanda Ingest", "status": "LISTENING", "topic": settings.KAFKA_TOPIC_INCIDENTS},
            {"name": "Redis Fast Ingest", "status": "LISTENING", "stream": "argus:stream:telemetry"},
            {"name": "GeoJSON CAD Poller", "status": "ACTIVE", "frequency": "2s"},
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("services.stream-ingestion-service.src.main:app", host=settings.INGESTION_HOST, port=settings.INGESTION_PORT, reload=True)
