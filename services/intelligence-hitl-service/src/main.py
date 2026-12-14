import logging
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

try:
    from .config import settings
    from .entity_matcher import OSINTEntityMatcher
    from .topology_3d_engine import ThreatTopology3DEngine
    from .hitl_engine import HITLEngine
except ImportError:
    from config import settings
    from entity_matcher import OSINTEntityMatcher
    from topology_3d_engine import ThreatTopology3DEngine
    from hitl_engine import HITLEngine

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("argus-intelligence-service")

app = FastAPI(
    title="ARGUS Threat Intelligence, 3D Topology & HITL Service",
    version="3.0.0",
    description="OSINT entity matching, 3D spatial threat topology profiling, and Human-in-the-Loop verification engine."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

matcher = OSINTEntityMatcher(settings.POI_DB_PATH)
topology_engine = ThreatTopology3DEngine(settings.PROFILES_3D_PATH)
hitl = HITLEngine(settings.POI_DB_PATH)


class VectorMatchRequest(BaseModel):
    probe_vector: List[float]
    threshold: Optional[float] = 0.70


class TextMatchRequest(BaseModel):
    query_text: str


class Reconstruct3DRequest(BaseModel):
    subject_id: str
    full_name: str
    pitch: Optional[float] = 0.0
    yaw: Optional[float] = 0.0
    roll: Optional[float] = 0.0
    region_label: Optional[str] = "SEC-01 (Downtown Central)"


class HITLActionRequest(BaseModel):
    verification_id: str
    subject_id: str
    decision: str  # "APPROVE_MATCH", "REJECT_FALSE_POSITIVE", "ESCALATE_ALERT"
    operator_name: str
    operator_notes: str


@app.get("/health")
def health():
    return {
        "status": "HEALTHY",
        "service": "argus-intelligence-hitl",
        "enrolled_subjects": len(matcher.records),
        "profiles_3d_count": len(topology_engine.profiles_3d),
    }


@app.post("/intel/match/vector")
def match_entity_vector(req: VectorMatchRequest):
    matches = matcher.match_vector(req.probe_vector, min_threshold=req.threshold or 0.70)
    return {"matches_found": len(matches), "results": matches}


@app.post("/intel/match/text")
def match_entity_text(req: TextMatchRequest):
    matches = matcher.match_text(req.query_text)
    return {"matches_found": len(matches), "results": matches}


@app.get("/intel/subjects")
def list_subjects():
    matcher.load_database()
    return {"total_subjects": len(matcher.records), "subjects": matcher.records}


@app.get("/intel/subjects/{subject_id}")
def get_subject_profile(subject_id: str):
    poi = matcher.get_poi(subject_id)
    if not poi:
        raise HTTPException(status_code=404, detail="Subject not found")
    return poi


@app.get("/intel/profiles/3d/{subject_id}")
def get_3d_profile(subject_id: str):
    return topology_engine.get_profile(subject_id)


@app.post("/intel/profiles/3d/reconstruct")
def reconstruct_3d(req: Reconstruct3DRequest):
    profile = topology_engine.reconstruct_3d_profile(
        subject_id=req.subject_id,
        full_name=req.full_name,
        pitch=req.pitch or 0.0,
        yaw=req.yaw or 0.0,
        roll=req.roll or 0.0,
        region_label=req.region_label or "SEC-01 (Downtown Central)",
    )
    return {"status": "SUCCESS", "profile": profile}


@app.get("/intel/hitl/queue")
def list_hitl_queue():
    items = hitl.get_pending_queue()
    return {"pending_count": len(items), "queue": items}


@app.post("/intel/hitl/verify")
def submit_hitl_verification(req: HITLActionRequest):
    audit = hitl.record_decision(
        verification_id=req.verification_id,
        subject_id=req.subject_id,
        decision=req.decision,
        operator_name=req.operator_name,
        operator_notes=req.operator_notes,
    )
    return {"status": "DECISION_COMMITTED", "audit": audit}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("services.intelligence-hitl-service.src.main:app", host=settings.INTELLIGENCE_HOST, port=settings.INTELLIGENCE_PORT, reload=True)
