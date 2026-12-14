import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

root_dir = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root_dir / "services" / "gateway-api" / "src"))

from main import app

client = TestClient(app)


def test_gateway_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["system"] == "ARGUS SENTINEL"
    assert data["status"] == "OPERATIONAL"


def test_gateway_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "HEALTHY"


def test_list_incidents():
    response = client.get("/api/v1/incidents?limit=10")
    assert response.status_code == 200
    data = response.json()
    assert "records" in data
    assert len(data["records"]) <= 10


def test_regional_crime_rates_and_rnn_forecast():
    rates_resp = client.get("/api/v1/predictions/regions/rates")
    assert rates_resp.status_code == 200
    rates_data = rates_resp.json()
    assert rates_data["total_regions"] >= 7

    forecast_resp = client.get("/api/v1/predictions/regions/forecast?horizon=7&mode=rnn")
    assert forecast_resp.status_code == 200
    forecast_data = forecast_resp.json()
    assert forecast_data["horizon_days"] == 7
    assert len(forecast_data["regions"]) >= 7


def test_news_scrape_text_mode():
    resp = client.post(
        "/api/v1/news/scrape",
        json={"mode": "text_nlp", "raw_text": "Armed robbery reported at Downtown Central plaza."},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["count"] >= 1
    assert data["articles"][0]["crime_type"] == "Armed Robbery"


def test_intelligence_subjects_and_hitl():
    response = client.get("/api/v1/intelligence/subjects")
    assert response.status_code == 200
    data = response.json()
    assert "active_subjects" in data
    assert len(data["active_subjects"]) > 0

    hitl_resp = client.get("/api/v1/intelligence/hitl/queue")
    assert hitl_resp.status_code == 200
    assert "pending_verifications" in hitl_resp.json()


def test_streams_status_no_video():
    response = client.get("/api/v1/streams/status")
    assert response.status_code == 200
    data = response.json()
    assert "connectors" in data
    names = " ".join(c["stream"] for c in data["connectors"])
    assert "RTSP" not in names
    assert "News Scraper" in names
