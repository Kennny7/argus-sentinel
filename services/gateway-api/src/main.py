import json
import logging
import random
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import httpx
from pydantic import BaseModel

try:
    from .config import settings
    from .websocket_manager import ws_manager
except ImportError:
    from config import settings
    from websocket_manager import ws_manager

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("argus-gateway")

app = FastAPI(
    title="ARGUS Sentinel API Gateway",
    version="3.0.0",
    description="Central reverse proxy, WebSocket telemetry hub, and regional crime intelligence controller for ARGUS Sentinel."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_json_file(rel_path: str):
    path = settings.DATA_DIR / rel_path
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_json_file(rel_path: str, data: Any):
    path = settings.DATA_DIR / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


SECTOR_CENTROIDS = {
    "SEC-01": ("Downtown Central", 34.0522, -118.2437),
    "SEC-02": ("West Harbor District", 33.7432, -118.2673),
    "SEC-03": ("North Industrial Ring", 34.1808, -118.3090),
    "SEC-04": ("University Heights", 34.0689, -118.4452),
    "SEC-05": ("East Tech Corridor", 34.1478, -118.1445),
    "SEC-06": ("South Transit Hub", 33.9416, -118.4085),
    "SEC-07": ("Metro Core Square", 34.0488, -118.2518),
}


class IncidentCreateRequest(BaseModel):
    crime_type: str
    sector_code: str
    premise_type: str
    weapon_type: Optional[str] = "None"
    victim_age: Optional[int] = 30
    victim_gender: Optional[str] = "M"
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    source_channel: Optional[str] = "Operator Dispatch"
    source_name: Optional[str] = "ARGUS Command Console"
    report_summary: Optional[str] = None


class HITLVerificationRequest(BaseModel):
    verification_id: str
    subject_id: str
    decision: str  # "APPROVE_MATCH", "REJECT_FALSE_POSITIVE", "ESCALATE_ALERT"
    operator_name: str
    operator_notes: str


class NewsScrapePayload(BaseModel):
    mode: str = "rss_auto"  # "rss_auto", "web_url", "text_nlp"
    query: Optional[str] = None
    url: Optional[str] = None
    feed_urls: Optional[List[str]] = None
    raw_text: Optional[str] = None
    sector_hint: Optional[str] = None
    max_items: int = 8


@app.get("/")
def get_root_status():
    return {
        "system": "ARGUS SENTINEL",
        "codename": "Regional Crime Intelligence & RNN Forecasting Grid",
        "status": "OPERATIONAL",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "version": "3.0.0",
        "active_microservices": {
            "gateway_api": "ONLINE (Port 8000)",
            "crime_prediction_service": f"AVAILABLE ({settings.PREDICTION_SERVICE_URL})",
            "intelligence_hitl_service": f"AVAILABLE ({settings.INTELLIGENCE_SERVICE_URL})",
            "stream_ingestion_service": f"AVAILABLE ({settings.INGESTION_SERVICE_URL})",
            "ontology_agent_service": f"AVAILABLE ({settings.ONTOLOGY_SERVICE_URL})",
        },
    }


@app.get("/health")
def health_check():
    return {
        "status": "HEALTHY",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "connections_active": len(ws_manager.active_connections),
    }


# ------------------------------------------------------------------------------
# Incidents Endpoints
# ------------------------------------------------------------------------------
@app.get("/api/v1/incidents")
def list_incidents(
    sector: Optional[str] = None,
    tier: Optional[str] = None,
    crime_type: Optional[str] = None,
    limit: int = Query(default=150, le=500),
):
    data = load_json_file("crime_records/crime_settlement_data.json")
    if not isinstance(data, list):
        data = []

    filtered = data
    if sector:
        filtered = [
            item for item in filtered
            if sector.lower() in item.get("sector_name", "").lower()
            or sector.lower() in item.get("sector_code", "").lower()
        ]
    if tier:
        filtered = [item for item in filtered if tier.lower() == item.get("severity_tier", "").lower()]
    if crime_type:
        filtered = [item for item in filtered if crime_type.lower() in item.get("crime_type", "").lower()]

    return {
        "total_records": len(filtered),
        "limit": limit,
        "records": filtered[:limit],
    }


@app.post("/api/v1/incidents")
async def create_incident(payload: IncidentCreateRequest):
    data = load_json_file("crime_records/crime_settlement_data.json")
    if not isinstance(data, list):
        data = []
    new_id = f"INC-2026-{len(data) + 1:04d}"

    severity_score = random.randint(50, 92)
    tier = "Medium"
    if severity_score >= 85:
        tier = "Critical"
    elif severity_score >= 70:
        tier = "High"

    sec_info = SECTOR_CENTROIDS.get(payload.sector_code, (payload.sector_code, 34.0522, -118.2437))
    lat = payload.latitude if payload.latitude is not None else round(sec_info[1] + (random.random() - 0.5) * 0.02, 6)
    lon = payload.longitude if payload.longitude is not None else round(sec_info[2] + (random.random() - 0.5) * 0.02, 6)

    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.post(
                f"{settings.PREDICTION_SERVICE_URL}/predict/severity",
                json={
                    "crime_type": payload.crime_type,
                    "premise_type": payload.premise_type,
                    "weapon_type": payload.weapon_type,
                    "victim_age": payload.victim_age,
                    "latitude": lat,
                    "longitude": lon,
                },
            )
            if resp.status_code == 200:
                pred = resp.json()
                severity_score = int(round(pred.get("predicted_severity_score", pred.get("severity_score", severity_score))))
                tier = pred.get("severity_tier", tier)
    except Exception:
        pass

    summary = payload.report_summary or (
        f"{payload.crime_type} reported near {payload.premise_type} in {sec_info[0]} ({payload.sector_code}). "
        f"Source: {payload.source_name} ({payload.source_channel})."
    )

    record = {
        "incident_id": new_id,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "sector_code": payload.sector_code,
        "sector_name": sec_info[0],
        "crime_type": payload.crime_type,
        "severity_score": severity_score,
        "severity_tier": tier,
        "weapon_type": payload.weapon_type,
        "premise_type": payload.premise_type,
        "latitude": lat,
        "longitude": lon,
        "victim_age": payload.victim_age,
        "victim_gender": payload.victim_gender,
        "status": "Unit Dispatched",
        "responding_unit": f"UNIT-{random.randint(101, 149)}",
        "response_eta_minutes": random.randint(3, 8),
        "source_channel": payload.source_channel,
        "source_name": payload.source_name,
        "report_summary": summary,
    }

    data.insert(0, record)
    save_json_file("crime_records/crime_settlement_data.json", data)

    await ws_manager.broadcast_json({
        "event_type": "NEW_INCIDENT_ALERT",
        "payload": record,
    })

    return {"status": "SUCCESS", "incident": record}


# ------------------------------------------------------------------------------
# Predictions, Regional Crime Rates & RNN Forecasting Proxy
# ------------------------------------------------------------------------------
@app.post("/api/v1/predictions/severity")
async def predict_severity(payload: Dict[str, Any]):
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.post(f"{settings.PREDICTION_SERVICE_URL}/predict/severity", json=payload)
            return resp.json()
    except Exception:
        base_sev = 75
        c_type = str(payload.get("crime_type", "")).lower()
        if "armed" in c_type or "weapon" in c_type:
            base_sev = 92
        elif "assault" in c_type or "homicide" in c_type:
            base_sev = 88
        elif "theft" in c_type or "burglary" in c_type:
            base_sev = 55

        tier = "Critical" if base_sev >= 85 else "High" if base_sev >= 70 else "Medium"
        return {
            "predicted_severity_score": base_sev,
            "severity_tier": tier,
            "confidence": 0.915,
            "response_protocol": "IMMEDIATE_TACTICAL_DEPLOYMENT" if tier in ["High", "Critical"] else "DISPATCH_PATROL_MONITOR",
            "fallback_used": True,
        }


@app.post("/api/v1/predictions/text")
async def predict_from_text(payload: Dict[str, Any]):
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.post(f"{settings.PREDICTION_SERVICE_URL}/predict/text", json=payload)
            if resp.status_code == 200:
                return resp.json()
    except Exception:
        pass
    text = str(payload.get("text", "")).lower()
    crime_type = "Armed Robbery" if "robbery" in text or "gun" in text else "Aggravated Assault" if "assault" in text else "Commercial Burglary"
    sev = 90 if crime_type == "Armed Robbery" else 82 if crime_type == "Aggravated Assault" else 58
    return {
        "crime_type": crime_type,
        "predicted_severity_score": sev,
        "severity_tier": "Critical" if sev >= 85 else "High" if sev >= 70 else "Medium",
        "confidence": 0.78,
        "sector_code": "SEC-01",
        "sector_name": "Downtown Central",
        "fallback_used": True,
    }


@app.get("/api/v1/predictions/hotspots")
async def get_hotspots():
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{settings.PREDICTION_SERVICE_URL}/predict/hotspots")
            return resp.json()
    except Exception:
        incidents = load_json_file("crime_records/crime_settlement_data.json")
        clusters = _compute_local_regional_rates(incidents)
        return {"total_hotspots": len(clusters), "hotspots": clusters, "fallback_used": True}


@app.get("/api/v1/predictions/regions/rates")
async def get_regional_rates():
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{settings.PREDICTION_SERVICE_URL}/predict/regions/rates")
            if resp.status_code == 200:
                return resp.json()
    except Exception:
        pass
    incidents = load_json_file("crime_records/crime_settlement_data.json")
    regions = _compute_local_regional_rates(incidents)
    return {"total_regions": len(regions), "regions": regions, "fallback_used": True}


@app.get("/api/v1/predictions/regions/forecast")
async def get_regional_forecast(horizon: int = Query(default=7, ge=1, le=30), mode: str = Query(default="rnn")):
    try:
        async with httpx.AsyncClient(timeout=6.0) as client:
            resp = await client.get(
                f"{settings.PREDICTION_SERVICE_URL}/predict/regions/forecast",
                params={"horizon": horizon, "mode": mode},
            )
            if resp.status_code == 200:
                return resp.json()
    except Exception:
        pass
    incidents = load_json_file("crime_records/crime_settlement_data.json")
    regions = _compute_local_regional_rates(incidents)
    forecast_regions = []
    for r in regions:
        cur = r["current_rate_per_10k"]
        pred = round(cur * 1.07, 2)
        forecast_regions.append({
            "sector_code": r["sector_code"],
            "sector_name": r["sector_name"],
            "latitude": r["latitude"],
            "longitude": r["longitude"],
            "current_daily_rate": r["current_daily_rate"],
            "current_rate_per_10k": cur,
            "predicted_future_daily_rate": round(pred / 12.5, 2),
            "predicted_future_rate_per_10k": pred,
            "predicted_mean_severity": r["mean_severity"],
            "rate_delta_pct": 7.0,
            "trend_direction": "RISING",
            "forecast_risk_tier": r["risk_tier"],
            "daily_forecast": [
                {"day_offset": d, "predicted_rate_per_10k": round(cur + (pred - cur) * (d / horizon), 2)}
                for d in range(1, horizon + 1)
            ],
        })
    return {
        "forecast_mode": mode,
        "horizon_days": horizon,
        "model_metrics": {"model_type": "Elman RNN Fallback Estimator"},
        "regions": forecast_regions,
        "fallback_used": True,
    }


def _compute_local_regional_rates(incidents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    grouped: Dict[str, Dict[str, Any]] = {}
    for inc in incidents:
        code = inc.get("sector_code", "SEC-01")
        if code not in grouped:
            grouped[code] = {
                "sector_code": code,
                "sector_name": inc.get("sector_name", code),
                "lats": [],
                "lons": [],
                "sevs": [],
                "days": defaultdict(int),
            }
        grouped[code]["lats"].append(float(inc.get("latitude", 34.0522)))
        grouped[code]["lons"].append(float(inc.get("longitude", -118.2437)))
        grouped[code]["sevs"].append(float(inc.get("severity_score", 55)))
        grouped[code]["days"][str(inc.get("timestamp", ""))[:10]] += 1

    regions = []
    for code, g in grouped.items():
        daily_avg = len(g["sevs"]) / max(1, len(g["days"]))
        mean_sev = sum(g["sevs"]) / len(g["sevs"])
        rate_10k = round(daily_avg * 12.5, 2)
        composite = rate_10k * 1.4 + mean_sev * 0.65
        tier = "Critical" if composite >= 82 else "High" if composite >= 68 else "Medium" if composite >= 50 else "Low"
        regions.append({
            "sector_code": code,
            "sector_name": g["sector_name"],
            "latitude": round(sum(g["lats"]) / len(g["lats"]), 6),
            "longitude": round(sum(g["lons"]) / len(g["lons"]), 6),
            "total_incidents": len(g["sevs"]),
            "current_daily_rate": round(daily_avg, 2),
            "current_rate_per_10k": rate_10k,
            "mean_severity": round(mean_sev, 2),
            "composite_risk_rating": round(composite, 1),
            "recent_change_pct": 0.0,
            "risk_tier": tier,
        })
    return sorted(regions, key=lambda x: x["current_rate_per_10k"], reverse=True)


# ------------------------------------------------------------------------------
# Autonomous News & Web Scraping Proxy
# ------------------------------------------------------------------------------
@app.post("/api/v1/news/scrape")
async def trigger_news_scrape(payload: NewsScrapePayload):
    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            resp = await client.post(
                f"{settings.INGESTION_SERVICE_URL}/ingest/scrape/news",
                json=payload.model_dump(),
            )
            if resp.status_code == 200:
                return resp.json()
    except Exception:
        pass

    # Standalone fallback using local news cache or text extraction
    if payload.mode == "text_nlp" and payload.raw_text:
        text = payload.raw_text.strip()
        return {
            "mode": "text_nlp",
            "live_network_used": False,
            "fallback_used": True,
            "count": 1,
            "articles": [{
                "article_id": "NEWS-LOCAL-01",
                "title": text[:100],
                "summary": text[:500],
                "source_name": "Direct Text / Blotter",
                "source_url": "internal://text-blotter",
                "published_at": datetime.utcnow().isoformat() + "Z",
                "scrape_mode": "text_nlp",
                "crime_type": "Armed Robbery" if "robbery" in text.lower() else "Commercial Burglary",
                "severity_score": 85 if "robbery" in text.lower() else 62,
                "severity_tier": "Critical" if "robbery" in text.lower() else "Medium",
                "weapon_type": "Firearm" if "gun" in text.lower() or "firearm" in text.lower() else "None",
                "premise_type": "Commercial Plaza",
                "sector_code": payload.sector_hint or "SEC-01",
                "sector_name": SECTOR_CENTROIDS.get(payload.sector_hint or "SEC-01", ("Downtown Central",))[0],
                "latitude": 34.0522,
                "longitude": -118.2437,
                "confidence": 0.78,
                "matched_keywords": [],
                "needs_hitl_review": True,
            }],
        }

    cached = load_json_file("news_cache/scraped_news_seed.json")
    articles = []
    for idx, item in enumerate(cached[: payload.max_items]):
        title = item.get("title", "Crime Report")
        t_low = (title + " " + item.get("summary", "")).lower()
        sec_code = "SEC-01"
        for code, (name, _, _) in SECTOR_CENTROIDS.items():
            if name.lower().split()[0] in t_low:
                sec_code = code
                break
        sec_name, lat, lon = SECTOR_CENTROIDS[sec_code]
        ctype = "Armed Robbery" if "robbery" in t_low else "Aggravated Assault" if "assault" in t_low else "Cyber Infrastructure Intrusion" if "cyber" in t_low or "data center" in t_low else "Vehicle Theft" if "vehicle" in t_low else "Commercial Burglary"
        sev = 90 if ctype == "Armed Robbery" else 82 if ctype == "Aggravated Assault" else 75 if ctype == "Cyber Infrastructure Intrusion" else 58
        tier = "Critical" if sev >= 85 else "High" if sev >= 70 else "Medium"
        articles.append({
            "article_id": f"NEWS-SEED-{idx+1:02d}",
            "title": title,
            "summary": item.get("summary", ""),
            "source_name": item.get("source", "News Cache"),
            "source_url": item.get("url", "https://example.org"),
            "published_at": item.get("published_at", datetime.utcnow().isoformat() + "Z"),
            "scrape_mode": "rss_cache_fallback",
            "crime_type": ctype,
            "severity_score": sev,
            "severity_tier": tier,
            "weapon_type": "Firearm" if ctype == "Armed Robbery" else "None",
            "premise_type": "Commercial Plaza",
            "sector_code": sec_code,
            "sector_name": sec_name,
            "latitude": lat,
            "longitude": lon,
            "confidence": 0.84,
            "matched_keywords": [],
            "needs_hitl_review": tier == "Critical",
        })

    return {
        "mode": payload.mode,
        "live_network_used": False,
        "fallback_cache_used": True,
        "count": len(articles),
        "articles": articles,
    }


@app.get("/api/v1/news/sources")
async def get_news_sources():
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            resp = await client.get(f"{settings.INGESTION_SERVICE_URL}/ingest/scrape/sources")
            if resp.status_code == 200:
                return resp.json()
    except Exception:
        pass
    return {
        "sources": [
            {"name": "Google News - Urban Crime & Public Safety", "category": "crime_news"},
            {"name": "Google News - Regional Policing & Incidents", "category": "policing"},
        ],
        "last_scrape": {"mode": "rss_auto", "live_network_used": False},
    }


# ------------------------------------------------------------------------------
# Threat Intelligence, 3D Topology & HITL Verification
# ------------------------------------------------------------------------------
@app.get("/api/v1/intelligence/subjects")
def get_active_subjects():
    pois = load_json_file("intelligence/persons_of_interest.json")
    subjects = []
    for poi in pois:
        subjects.append({
            "subject_id": poi["subject_id"],
            "full_name": poi["full_name"],
            "alias": poi["alias"],
            "designation": poi["designation"],
            "risk_level": poi["risk_level"],
            "threat_rating": poi["threat_rating"],
            "confidence_score": poi["confidence_score"],
            "last_observed_region": poi.get("last_observed_region", "SEC-01 (Downtown Central)"),
            "last_observed_source": poi.get("last_observed_source", "OSINT News Scraper"),
            "intelligence_profile": poi.get("intelligence_profile", {}),
            "social_footprint": poi.get("social_footprint", {}),
            "criminal_record": poi.get("criminal_record", []),
            "verification_status": poi.get("verification_status", "FLAGGED_FOR_HUMAN_CONFIRMATION"),
        })
    return {"active_subjects": subjects, "sync_time": datetime.utcnow().isoformat() + "Z"}


@app.post("/api/v1/intelligence/match/text")
async def match_intel_text(payload: Dict[str, Any]):
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            resp = await client.post(f"{settings.INTELLIGENCE_SERVICE_URL}/intel/match/text", json=payload)
            if resp.status_code == 200:
                return resp.json()
    except Exception:
        pass
    q = str(payload.get("query_text", "")).lower()
    pois = load_json_file("intelligence/persons_of_interest.json")
    matches = [p for p in pois if any(tok in json.dumps(p).lower() for tok in q.split() if len(tok) > 2)]
    return {"matches_found": len(matches), "results": matches}


@app.get("/api/v1/intelligence/profiles/3d/{subject_id}")
def get_3d_profile(subject_id: str):
    profiles = load_json_file("intelligence/3d_topology_profiles.json")
    if isinstance(profiles, dict):
        if subject_id in profiles:
            return profiles[subject_id]
        first_key = list(profiles.keys())[0] if profiles else None
        if first_key:
            return profiles[first_key]
    raise HTTPException(status_code=404, detail="3D topology profile not found")


@app.post("/api/v1/intelligence/profiles/3d/reconstruct")
async def save_3d_profile(payload: Dict[str, Any]):
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.post(f"{settings.INTELLIGENCE_SERVICE_URL}/intel/profiles/3d/reconstruct", json=payload)
            if resp.status_code == 200:
                return resp.json()
    except Exception:
        pass
    return {"status": "SUCCESS", "profile": payload, "fallback_used": True}


@app.get("/api/v1/intelligence/hitl/queue")
def get_hitl_queue():
    pois = load_json_file("intelligence/persons_of_interest.json")
    queue = []
    for poi in pois:
        if "CONFIRMATION" in poi.get("verification_status", "") or poi.get("risk_level") == "Critical":
            queue.append({
                "verification_id": f"HITL-{poi['subject_id']}",
                "subject_id": poi["subject_id"],
                "full_name": poi["full_name"],
                "alias": poi["alias"],
                "risk_level": poi["risk_level"],
                "match_confidence": poi["confidence_score"],
                "observed_region": poi.get("last_observed_region", "SEC-01 (Downtown Central)"),
                "source_channel": poi.get("last_observed_source", "OSINT News Scraper"),
                "timestamp": poi.get("last_observed_timestamp", "2026-12-08T12:57:01Z"),
                "status": "PENDING_OPERATOR_REVIEW",
            })
    return {"pending_verifications": queue, "total_pending": len(queue)}


@app.post("/api/v1/intelligence/hitl/verify")
async def verify_hitl(req: HITLVerificationRequest):
    pois = load_json_file("intelligence/persons_of_interest.json")
    found = False
    for poi in pois:
        if poi["subject_id"] == req.subject_id:
            poi["verification_status"] = req.decision
            poi["verified_by"] = req.operator_name
            poi["verification_notes"] = req.operator_notes
            poi["verification_timestamp"] = datetime.utcnow().isoformat() + "Z"
            found = True
            break

    if not found:
        raise HTTPException(status_code=404, detail="Subject not found")

    save_json_file("intelligence/persons_of_interest.json", pois)

    audit_entry = {
        "event_type": "HITL_DECISION_COMMITTED",
        "verification_id": req.verification_id,
        "subject_id": req.subject_id,
        "decision": req.decision,
        "operator": req.operator_name,
        "notes": req.operator_notes,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }

    await ws_manager.broadcast_json(audit_entry)
    return {"status": "SUCCESS", "audit": audit_entry}


# ------------------------------------------------------------------------------
# Ontology & AI Agent Investigation
# ------------------------------------------------------------------------------
@app.get("/api/v1/ontology/query")
def get_ontology_graph():
    return load_json_file("ontology/urban_crime_ontology.json")


@app.post("/api/v1/ontology/briefing")
async def generate_agent_briefing(payload: Dict[str, Any]):
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(f"{settings.ONTOLOGY_SERVICE_URL}/agent/investigate", json=payload)
            return resp.json()
    except Exception:
        target = payload.get("subject_id", "POI-8821")
        sector = payload.get("sector", "Downtown Central")
        return {
            "investigation_id": f"INV-AGENT-{random.randint(1000, 9999)}",
            "subject_target": target,
            "target_sector": sector,
            "executive_summary": f"Multi-source OSINT and regional dispatch correlation indicates elevated threat activity in {sector}. Subject {target} demonstrates high network centrality linking cyber infiltration vectors with local logistics syndicates.",
            "identified_syndicate": "DarkFiber Syndicate",
            "recommended_actions": [
                f"Increase patrol coverage and news-feed monitoring across {sector}",
                "Cross-reference flagged scraped news articles with regional incident ledger",
                "Audit digital payload exfiltration endpoints and transit relays",
            ],
            "agent_confidence": 0.948,
            "ontology_nodes_traversed": 18,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }


# ------------------------------------------------------------------------------
# Data Streams Status
# ------------------------------------------------------------------------------
@app.get("/api/v1/streams/status")
def get_stream_status():
    return {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "connectors": [
            {"stream": "Autonomous Web & RSS News Scraper", "status": "ACTIVE", "rate_eps": 24.0, "topic": "rss/html/nlp"},
            {"stream": "Kafka / Redpanda Broker", "status": "ONLINE", "rate_eps": 142.5, "topic": "argus.incidents.raw"},
            {"stream": "Redis Stream Pipeline", "status": "ONLINE", "rate_eps": 210.0, "key": "argus:stream:telemetry"},
            {"stream": "GeoJSON Emergency Dispatch (CAD)", "status": "ONLINE", "polling_sec": 2, "records_buffered": 128},
        ],
    }


# ------------------------------------------------------------------------------
# Real-Time WebSocket Telemetry
# ------------------------------------------------------------------------------
@app.websocket("/ws/telemetry")
async def websocket_telemetry_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        await websocket.send_text(json.dumps({
            "event_type": "TELEMETRY_HANDSHAKE_ESTABLISHED",
            "server_time": datetime.utcnow().isoformat() + "Z",
            "grid_status": "DEFCON_2",
            "active_streams": 4,
        }))

        while True:
            data = await websocket.receive_text()
            try:
                msg = json.loads(data)
                if msg.get("action") == "PING":
                    await websocket.send_text(json.dumps({"action": "PONG", "timestamp": datetime.utcnow().isoformat() + "Z"}))
            except Exception:
                pass
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("services.gateway-api.src.main:app", host=settings.GATEWAY_HOST, port=settings.GATEWAY_PORT, reload=True)
