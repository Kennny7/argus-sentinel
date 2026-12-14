import logging
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

try:
    from .config import settings
    from .model_trainer import CrimeSeverityModelEngine
    from .hotspot_forecaster import SpatialHotspotForecaster
    from .rnn_forecaster import RegionalCrimeRNNForecaster
    from .text_classifier import TextCrimeClassifier
except ImportError:
    from config import settings
    from model_trainer import CrimeSeverityModelEngine
    from hotspot_forecaster import SpatialHotspotForecaster
    from rnn_forecaster import RegionalCrimeRNNForecaster
    from text_classifier import TextCrimeClassifier

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("argus-prediction-service")

app = FastAPI(
    title="ARGUS Crime Prediction & RNN Forecasting Service",
    version="3.0.0",
    description="Microservice providing ML severity scoring, spatial hotspot clustering, NLP text classification, and RNN regional crime-rate forecasting."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = CrimeSeverityModelEngine(settings.DATA_PATH, settings.MODEL_DIR)
hotspot_engine = SpatialHotspotForecaster(settings.DATA_PATH)
rnn_forecaster = RegionalCrimeRNNForecaster(settings.DATA_PATH, settings.MODEL_DIR)
text_classifier = TextCrimeClassifier(settings.DATA_PATH)


@app.on_event("startup")
def startup_event():
    logger.info("Initializing ML & RNN forecasting models...")
    if not engine.load():
        logger.info("Training initial severity model from local municipal dataset...")
        engine.train()
    rnn_forecaster.load_or_train()


class PredictionRequest(BaseModel):
    crime_type: str
    premise_type: str
    weapon_type: Optional[str] = "None"
    victim_age: Optional[int] = 30
    latitude: Optional[float] = 34.0522
    longitude: Optional[float] = -118.2437


class TextPredictionRequest(BaseModel):
    text: str
    sector_hint: Optional[str] = None


@app.get("/health")
def health():
    return {
        "status": "HEALTHY",
        "service": "argus-crime-prediction",
        "model_loaded": engine.clf is not None,
        "rnn_loaded": bool(rnn_forecaster.metrics),
        "metrics": engine.metrics,
        "rnn_metrics": rnn_forecaster.metrics,
    }


@app.post("/predict/severity")
def predict_incident_severity(req: PredictionRequest):
    try:
        result = engine.predict(
            crime_type=req.crime_type,
            premise_type=req.premise_type,
            weapon_type=req.weapon_type or "None",
            victim_age=req.victim_age or 30,
            lat=req.latitude or 34.0522,
            lon=req.longitude or -118.2437,
        )
        return result
    except Exception as exc:
        logger.error(f"Prediction failed: {exc}")
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/predict/batch")
def predict_batch(records: List[PredictionRequest]):
    results = []
    for r in records:
        pred = engine.predict(
            crime_type=r.crime_type,
            premise_type=r.premise_type,
            weapon_type=r.weapon_type or "None",
            victim_age=r.victim_age or 30,
            lat=r.latitude or 34.0522,
            lon=r.longitude or -118.2437,
        )
        results.append(pred)
    return {"batch_count": len(results), "predictions": results}


@app.post("/predict/text")
def predict_from_text(req: TextPredictionRequest):
    if not req.text or not req.text.strip():
        raise HTTPException(status_code=400, detail="Text payload cannot be empty")
    nlp_res = text_classifier.classify_text(req.text, sector_hint=req.sector_hint)
    # Cross-calibrate severity with tabular ensemble when available
    try:
        tab_pred = engine.predict(
            crime_type=nlp_res["crime_type"],
            premise_type="Commercial Plaza",
            weapon_type=nlp_res["weapon_type"],
            victim_age=32,
            lat=nlp_res["latitude"],
            lon=nlp_res["longitude"],
        )
        blended_score = round(0.5 * nlp_res["predicted_severity_score"] + 0.5 * tab_pred["predicted_severity_score"], 2)
        nlp_res["predicted_severity_score"] = blended_score
        nlp_res["response_protocol"] = tab_pred["response_protocol"]
    except Exception:
        nlp_res["response_protocol"] = (
            "IMMEDIATE_TACTICAL_DEPLOYMENT"
            if nlp_res["severity_tier"] in ["High", "Critical"]
            else "DISPATCH_PATROL_MONITOR"
        )
    return nlp_res


@app.get("/predict/hotspots")
def get_spatial_hotspots():
    hotspots = hotspot_engine.compute_hotspots()
    return {"total_hotspots": len(hotspots), "hotspots": hotspots}


@app.get("/predict/regions/rates")
def get_regional_crime_rates():
    rates = rnn_forecaster.get_regional_rates()
    return {"total_regions": len(rates), "regions": rates}


@app.get("/predict/regions/forecast")
def forecast_regional_crime_rates(
    horizon: int = Query(default=7, ge=1, le=30),
    mode: str = Query(default="rnn"),
):
    return rnn_forecaster.forecast_future_rates(horizon=horizon, mode=mode)


@app.post("/train")
def trigger_retraining():
    logger.info("Retraining severity ensemble and RNN forecaster...")
    engine.train()
    rnn_metrics = rnn_forecaster.train()
    return {"status": "SUCCESS", "metrics": engine.metrics, "rnn_metrics": rnn_metrics}


@app.get("/metrics")
def get_model_metrics():
    return {
        "severity_ensemble": engine.metrics,
        "rnn_forecaster": rnn_forecaster.metrics,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("services.crime-prediction-service.src.main:app", host=settings.PREDICTION_HOST, port=settings.PREDICTION_PORT, reload=True)
