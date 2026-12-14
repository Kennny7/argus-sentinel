"""
NLP Text & Scraped News Crime Classifier.
Extracts crime category, severity score, regional sector, and weapon cues
from unstructured text, police blotters, and scraped news articles.
"""
import json
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

logger = logging.getLogger("argus-text-classifier")

SECTOR_ALIASES = [
    ("SEC-01", "Downtown Central", 34.0522, -118.2437, ["downtown", "central", "sec-01", "city center"]),
    ("SEC-02", "West Harbor District", 33.7432, -118.2673, ["harbor", "west harbor", "port", "wharf", "sec-02"]),
    ("SEC-03", "North Industrial Ring", 34.1808, -118.3090, ["industrial", "north industrial", "warehouse", "sec-03"]),
    ("SEC-04", "University Heights", 34.0689, -118.4452, ["university", "campus", "heights", "sec-04"]),
    ("SEC-05", "East Tech Corridor", 34.1478, -118.1445, ["tech corridor", "east tech", "data center", "sec-05"]),
    ("SEC-06", "South Transit Hub", 33.9416, -118.4085, ["transit", "south transit", "station", "concourse", "sec-06"]),
    ("SEC-07", "Metro Core Square", 34.0488, -118.2518, ["metro core", "square", "sec-07"]),
]

CRIME_KEYWORDS = [
    ("Armed Robbery", 91, "Critical", "Firearm", ["robbery", "armed", "holdup", "gunpoint", "firearm", "shoot"]),
    ("Weapons Trafficking", 95, "Critical", "Automatic Rifle", ["trafficking", "rifle", "munitions", "weapons cache", "smuggl"]),
    ("Aggravated Assault", 82, "High", "Blunt Object", ["assault", "attack", "battery", "stab", "injur", "brawl"]),
    ("Cyber Infrastructure Intrusion", 74, "High", "Hardware Injector", ["cyber", "intrusion", "breach", "ransomware", "data center", "hack"]),
    ("Narcotics Distribution", 68, "Medium", "Concealed Weapon", ["narcotic", "drug", "fentanyl", "contraband", "cartel"]),
    ("Financial Extortion", 62, "Medium", "Digital Exploit", ["extortion", "fraud", "wire fraud", "scam", "blackmail"]),
    ("Commercial Burglary", 58, "Medium", "Pry Tool", ["burglary", "break-in", "forced entry", "loot", "warehouse theft"]),
    ("Vehicle Theft", 45, "Medium", "None", ["vehicle theft", "carjack", "stolen car", "stolen vehicle", "auto theft"]),
    ("Vandalism / Infrastructure Tampering", 35, "Low", "Tool Kit", ["vandal", "tamper", "graffiti", "sabotage", "damage"]),
]


class TextCrimeClassifier:
    """TF-IDF + LogisticRegression classifier combined with domain entity extraction."""

    def __init__(self, data_path: Path):
        self.data_path = data_path
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.clf: Optional[LogisticRegression] = None
        self.crime_severity_map: Dict[str, float] = {c[0]: float(c[1]) for c in CRIME_KEYWORDS}
        self._fit_from_records()

    def _fit_from_records(self) -> None:
        if not self.data_path.exists():
            return
        with open(self.data_path, "r", encoding="utf-8") as f:
            records = json.load(f)
        if not isinstance(records, list) or len(records) < 10:
            return

        texts = []
        labels = []
        severity_sums: Dict[str, List[float]] = {}
        for r in records:
            summary = r.get("report_summary") or f"{r.get('crime_type', '')} at {r.get('premise_type', '')} in {r.get('sector_name', '')}"
            texts.append(summary)
            ctype = str(r.get("crime_type", "Commercial Burglary"))
            labels.append(ctype)
            severity_sums.setdefault(ctype, []).append(float(r.get("severity_score", 55)))

        for ctype, vals in severity_sums.items():
            self.crime_severity_map[ctype] = sum(vals) / len(vals)

        if len(set(labels)) >= 2:
            self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=800)
            X = self.vectorizer.fit_transform(texts)
            self.clf = LogisticRegression(max_iter=300)
            self.clf.fit(X, labels)

    def _detect_sector(self, text_lower: str, default_sector: str = "SEC-01") -> Tuple[str, str, float, float]:
        for code, name, lat, lon, keywords in SECTOR_ALIASES:
            if any(kw in text_lower for kw in keywords):
                return code, name, lat, lon
        for code, name, lat, lon, _ in SECTOR_ALIASES:
            if code == default_sector:
                return code, name, lat, lon
        return "SEC-01", "Downtown Central", 34.0522, -118.2437

    def _keyword_match(self, text_lower: str) -> Optional[Tuple[str, int, str, str, List[str]]]:
        best = None
        best_hits: List[str] = []
        for crime_type, base_sev, tier, weapon, kws in CRIME_KEYWORDS:
            hits = [kw for kw in kws if kw in text_lower]
            if len(hits) > len(best_hits):
                best_hits = hits
                best = (crime_type, base_sev, tier, weapon, hits)
        return best

    def classify_text(self, text: str, sector_hint: Optional[str] = None) -> Dict[str, Any]:
        clean_text = re.sub(r"\s+", " ", text or "").strip()
        text_lower = clean_text.lower()

        sector_code, sector_name, lat, lon = self._detect_sector(
            text_lower, default_sector=sector_hint or "SEC-01"
        )

        kw_hit = self._keyword_match(text_lower)
        ml_crime = None
        ml_conf = 0.0

        if self.vectorizer is not None and self.clf is not None and clean_text:
            vec = self.vectorizer.transform([clean_text])
            probs = self.clf.predict_proba(vec)[0]
            idx = int(probs.argmax())
            ml_crime = str(self.clf.classes_[idx])
            ml_conf = float(probs[idx])

        if kw_hit is not None:
            crime_type, base_sev, tier, weapon, matched_kws = kw_hit
            confidence = round(max(0.76, min(0.97, 0.72 + 0.08 * len(matched_kws))), 4)
        elif ml_crime is not None:
            crime_type = ml_crime
            base_sev = int(round(self.crime_severity_map.get(crime_type, 60.0)))
            tier = "Critical" if base_sev >= 85 else "High" if base_sev >= 70 else "Medium" if base_sev >= 45 else "Low"
            weapon = "None"
            matched_kws = []
            confidence = round(max(0.55, ml_conf), 4)
        else:
            crime_type = "Vandalism / Infrastructure Tampering"
            base_sev = 42
            tier = "Low"
            weapon = "None"
            matched_kws = []
            confidence = 0.55

        if "firearm" in text_lower or "gun" in text_lower or "pistol" in text_lower:
            weapon = "Firearm"
            base_sev = max(base_sev, 86)
            tier = "Critical"
        elif "knife" in text_lower or "blade" in text_lower:
            weapon = "Edged Weapon"
            base_sev = max(base_sev, 76)
            if tier in ("Low", "Medium"):
                tier = "High"

        return {
            "crime_type": crime_type,
            "predicted_severity_score": float(min(100, max(10, base_sev))),
            "severity_tier": tier,
            "confidence": confidence,
            "weapon_type": weapon,
            "sector_code": sector_code,
            "sector_name": sector_name,
            "latitude": lat,
            "longitude": lon,
            "matched_keywords": matched_kws,
            "classifier_engine": "TF-IDF + LogisticRegression + NLP Entity Rules",
        }
