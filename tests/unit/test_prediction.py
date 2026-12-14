import sys
from pathlib import Path
import pytest

root_dir = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root_dir / "services" / "crime-prediction-service" / "src"))

from model_trainer import CrimeSeverityModelEngine
from hotspot_forecaster import SpatialHotspotForecaster
from rnn_forecaster import RegionalCrimeRNNForecaster
from text_classifier import TextCrimeClassifier


def test_model_training_and_prediction(tmp_path):
    data_path = root_dir / "data" / "crime_records" / "crime_settlement_data.json"
    engine = CrimeSeverityModelEngine(data_path, tmp_path)
    engine.train()

    assert engine.clf is not None
    assert engine.reg is not None
    assert "classification_accuracy" in engine.metrics

    pred = engine.predict("Armed Robbery", "Commercial Plaza", "Firearm", 35)
    assert 10 <= pred["predicted_severity_score"] <= 100
    assert pred["severity_tier"] in ["Low", "Medium", "High", "Critical"]
    assert 0.0 <= pred["confidence"] <= 1.0


def test_hotspot_computation():
    data_path = root_dir / "data" / "crime_records" / "crime_settlement_data.json"
    forecaster = SpatialHotspotForecaster(data_path)
    hotspots = forecaster.compute_hotspots()

    assert len(hotspots) > 0
    first = hotspots[0]
    assert "sector_name" in first
    assert "composite_risk_rating" in first
    assert first["composite_risk_rating"] >= 0


def test_rnn_regional_forecast(tmp_path):
    data_path = root_dir / "data" / "crime_records" / "crime_settlement_data.json"
    rnn = RegionalCrimeRNNForecaster(data_path, tmp_path, window_size=7)
    metrics = rnn.train()

    assert metrics["training_sequences"] > 0
    assert metrics["train_rmse"] >= 0.0

    rates = rnn.get_regional_rates()
    assert len(rates) == 7
    assert all(r["current_rate_per_10k"] > 0 for r in rates)

    for mode in ("rnn", "hybrid", "moving_avg"):
        forecast = rnn.forecast_future_rates(horizon=7, mode=mode)
        assert forecast["forecast_mode"] == mode
        assert forecast["horizon_days"] == 7
        assert len(forecast["regions"]) == 7
        sample = forecast["regions"][0]
        assert len(sample["daily_forecast"]) == 7
        assert sample["trend_direction"] in ("RISING", "STABLE", "DECLINING")


def test_text_crime_classification():
    data_path = root_dir / "data" / "crime_records" / "crime_settlement_data.json"
    clf = TextCrimeClassifier(data_path)
    res = clf.classify_text("Armed robbery reported with a firearm near Downtown Central plaza.")
    assert res["crime_type"] == "Armed Robbery"
    assert res["sector_code"] == "SEC-01"
    assert res["severity_tier"] == "Critical"
    assert res["predicted_severity_score"] >= 80
