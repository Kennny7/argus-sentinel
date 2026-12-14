"""
ARGUS Data Seed Generator
Generates clean, realistic municipal crime records, OSINT threat dossiers,
3D regional threat topology structures, and news cache seeds with ZERO null values.
"""
import json
import math
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

SECTORS = [
    {"name": "Downtown Central", "code": "SEC-01", "lat_center": 34.0522, "lon_center": -118.2437, "base_rate": 1.35},
    {"name": "West Harbor District", "code": "SEC-02", "lat_center": 33.7432, "lon_center": -118.2673, "base_rate": 1.15},
    {"name": "North Industrial Ring", "code": "SEC-03", "lat_center": 34.1808, "lon_center": -118.3090, "base_rate": 1.05},
    {"name": "University Heights", "code": "SEC-04", "lat_center": 34.0689, "lon_center": -118.4452, "base_rate": 0.85},
    {"name": "East Tech Corridor", "code": "SEC-05", "lat_center": 34.1478, "lon_center": -118.1445, "base_rate": 0.95},
    {"name": "South Transit Hub", "code": "SEC-06", "lat_center": 33.9416, "lon_center": -118.4085, "base_rate": 1.25},
    {"name": "Metro Core Square", "code": "SEC-07", "lat_center": 34.0488, "lon_center": -118.2518, "base_rate": 1.20}
]

CRIME_TYPES = [
    {"name": "Vehicle Theft", "base_severity": 45, "tier": "Medium", "weapon": "None"},
    {"name": "Aggravated Assault", "base_severity": 82, "tier": "High", "weapon": "Blunt Object"},
    {"name": "Armed Robbery", "base_severity": 91, "tier": "Critical", "weapon": "Firearm"},
    {"name": "Commercial Burglary", "base_severity": 58, "tier": "Medium", "weapon": "Pry Tool"},
    {"name": "Cyber Infrastructure Intrusion", "base_severity": 74, "tier": "High", "weapon": "Hardware Injector"},
    {"name": "Narcotics Distribution", "base_severity": 68, "tier": "Medium", "weapon": "Concealed Weapon"},
    {"name": "Weapons Trafficking", "base_severity": 95, "tier": "Critical", "weapon": "Automatic Rifle"},
    {"name": "Financial Extortion", "base_severity": 62, "tier": "Medium", "weapon": "Digital Exploit"},
    {"name": "Vandalism / Infrastructure Tampering", "base_severity": 35, "tier": "Low", "weapon": "Tool Kit"}
]

PREMISES = [
    "Public Transit Station",
    "Commercial Plaza",
    "Industrial Warehouse",
    "Banking Complex",
    "Street Intersection",
    "Parking Structure",
    "Data Center Facility"
]
STATUSES = ["Active Alert", "Unit Dispatched", "Under Investigation", "Contained", "Resolved"]
SOURCE_CHANNELS = ["News Scraper", "Public Safety RSS", "CAD Dispatch", "Regional Text Blotter"]
SOURCE_NAMES = [
    "Metro Daily Chronicle",
    "Civic Safety Wire",
    "Regional Crime Gazette",
    "Municipal CAD Dispatch",
    "Urban Open-Source Blotter"
]

# 1. Crime Settlement Data Generator (30 sequential days with regional temporal patterns)
incidents = []
base_time = datetime(2026, 11, 10, 0, 0, 0)
incident_counter = 1

for day_offset in range(30):
    current_day = base_time + timedelta(days=day_offset)
    for sec in SECTORS:
        # Sinusoidal + upward/seasonal regional demand for RNN sequence learning
        wave = 1.0 + 0.35 * math.sin((day_offset + hash(sec["code"]) % 7) * 0.45)
        daily_count = max(1, int(round(sec["base_rate"] * wave + random.choice([0, 0, 1]))))
        for _ in range(daily_count):
            crm = random.choice(CRIME_TYPES)
            premise = random.choice(PREMISES)
            jitter_lat = (random.random() - 0.5) * 0.036
            jitter_lon = (random.random() - 0.5) * 0.036
            lat = round(sec["lat_center"] + jitter_lat, 6)
            lon = round(sec["lon_center"] + jitter_lon, 6)

            incident_time = current_day + timedelta(
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59),
                seconds=random.randint(0, 59)
            )
            sev_score = min(100, max(10, crm["base_severity"] + random.randint(-8, 8)))

            tier = "Low"
            if sev_score >= 85:
                tier = "Critical"
            elif sev_score >= 70:
                tier = "High"
            elif sev_score >= 45:
                tier = "Medium"

            channel = random.choice(SOURCE_CHANNELS)
            source_name = random.choice(SOURCE_NAMES)
            summary = (
                f"{crm['name']} reported near {premise} in {sec['name']} ({sec['code']}). "
                f"Source: {source_name} via {channel}. Weapon indicator: {crm['weapon']}."
            )

            incidents.append({
                "incident_id": f"INC-2026-{incident_counter:04d}",
                "timestamp": incident_time.isoformat() + "Z",
                "sector_code": sec["code"],
                "sector_name": sec["name"],
                "crime_type": crm["name"],
                "severity_score": sev_score,
                "severity_tier": tier,
                "weapon_type": crm["weapon"],
                "premise_type": premise,
                "latitude": lat,
                "longitude": lon,
                "victim_age": random.randint(18, 72),
                "victim_gender": random.choice(["M", "F", "Non-Binary"]),
                "status": random.choice(STATUSES),
                "responding_unit": f"UNIT-{random.randint(101, 149)}",
                "response_eta_minutes": random.randint(2, 14),
                "source_channel": channel,
                "source_name": source_name,
                "report_summary": summary
            })
            incident_counter += 1

incidents.sort(key=lambda x: x["timestamp"], reverse=True)

Path("data/crime_records").mkdir(parents=True, exist_ok=True)
with open("data/crime_records/crime_settlement_data.json", "w", encoding="utf-8") as f:
    json.dump(incidents, f, indent=2)


# 2. Persons of Interest (OSINT & Text Intelligence DB)
def generate_unit_vector(dim=128):
    vec = [round(random.gauss(0, 1), 5) for _ in range(dim)]
    norm = math.sqrt(sum(v * v for v in vec))
    return [round(v / norm, 5) for v in vec]


POI_RECORDS = [
    {
        "subject_id": "POI-8821",
        "full_name": "Marcus Vance",
        "alias": "Cipher",
        "designation": "CYBER INFRASTRUCTURE & EXFILTRATION OPERATOR",
        "risk_level": "High",
        "threat_rating": 84,
        "age": 34,
        "gender": "Male",
        "profile_embedding": generate_unit_vector(128),
        "social_footprint": {
            "github": "https://github.com/vance-cipher-core",
            "linkedin": "https://linkedin.com/in/marcus-vance-telemetry",
            "x": "https://x.com/cipher_vance",
            "telegram": "@cipher_mv"
        },
        "intelligence_profile": {
            "primary_domain": "Network Intrusion & Transit Telemetry Spoofing",
            "threat_vector": "Hardware Injection / Automated Exfiltration",
            "osint_mentions": 19,
            "confidence_tier": "Verified Multi-Source"
        },
        "known_locations": ["Downtown Central", "East Tech Corridor"],
        "criminal_record": ["Unauthorized Municipal Data Access (2024)", "Transit Signal Spoofing (2025)"],
        "verification_status": "FLAGGED_FOR_HUMAN_CONFIRMATION",
        "last_observed_timestamp": "2026-12-08T12:57:01Z",
        "last_observed_region": "SEC-01 (Downtown Central)",
        "last_observed_source": "Metro Daily Chronicle // OSINT Scraper",
        "confidence_score": 0.89
    },
    {
        "subject_id": "POI-9043",
        "full_name": "Elena Rostova",
        "alias": "Valkyrie",
        "designation": "TACTICAL COMMUNICATIONS & LOGISTICS SPECIALIST",
        "risk_level": "Critical",
        "threat_rating": 93,
        "age": 29,
        "gender": "Female",
        "profile_embedding": generate_unit_vector(128),
        "social_footprint": {
            "github": "https://github.com/valkyrie-mesh",
            "linkedin": "https://linkedin.com/in/elena-rostova-rf",
            "x": "https://x.com/valk_signals",
            "telegram": "@valkyrie_mesh"
        },
        "intelligence_profile": {
            "primary_domain": "Encrypted Dispatch Relay & Harbor Logistics",
            "threat_vector": "RF Jamming & Port Contraband Routing",
            "osint_mentions": 27,
            "confidence_tier": "Corroborated Dispatch + Press"
        },
        "known_locations": ["West Harbor District", "Metro Core Square"],
        "criminal_record": ["Signal Jamming Equipment Transport (2025)"],
        "verification_status": "VERIFIED_THREAT",
        "last_observed_timestamp": "2026-12-08T12:45:10Z",
        "last_observed_region": "SEC-02 (West Harbor District)",
        "last_observed_source": "Civic Safety Wire // RSS Feed",
        "confidence_score": 0.94
    },
    {
        "subject_id": "POI-3312",
        "full_name": "Raymond Cruz",
        "alias": "Specter",
        "designation": "CONTRABAND LOGISTICS COORDINATOR",
        "risk_level": "Critical",
        "threat_rating": 96,
        "age": 42,
        "gender": "Male",
        "profile_embedding": generate_unit_vector(128),
        "social_footprint": {
            "github": "https://github.com/cruz-logistics-net",
            "linkedin": "https://linkedin.com/in/raymond-cruz-supply",
            "x": "https://x.com/cruz_specter",
            "telegram": "@specter_cruz"
        },
        "intelligence_profile": {
            "primary_domain": "Illicit Freight & Weapons Distribution",
            "threat_vector": "Industrial Warehouse Staging",
            "osint_mentions": 34,
            "confidence_tier": "High-Priority Warrant"
        },
        "known_locations": ["North Industrial Ring", "South Transit Hub"],
        "criminal_record": ["Armed Port Robbery (2022)", "Weapons Distribution (2024)"],
        "verification_status": "HIGH_PRIORITY_WARRANT",
        "last_observed_timestamp": "2026-12-08T11:30:22Z",
        "last_observed_region": "SEC-03 (North Industrial Ring)",
        "last_observed_source": "Regional Crime Gazette // Text NLP",
        "confidence_score": 0.96
    },
    {
        "subject_id": "POI-5520",
        "full_name": "Sophia Chen",
        "alias": "Apex",
        "designation": "FINANCIAL LEDGER EXPLOITATION SPECIALIST",
        "risk_level": "Medium",
        "threat_rating": 65,
        "age": 27,
        "gender": "Female",
        "profile_embedding": generate_unit_vector(128),
        "social_footprint": {
            "github": "https://github.com/sophia-chen-ledger",
            "linkedin": "https://linkedin.com/in/sophia-chen-quant",
            "x": "https://x.com/chen_apex",
            "telegram": "@apex_sophia"
        },
        "intelligence_profile": {
            "primary_domain": "Automated Wire Fraud & Extortion",
            "threat_vector": "Digital Exploit & Shell Accounts",
            "osint_mentions": 12,
            "confidence_tier": "Pending Review"
        },
        "known_locations": ["East Tech Corridor", "University Heights"],
        "criminal_record": ["Corporate Wire Fraud (2025)"],
        "verification_status": "FLAGGED_FOR_HUMAN_CONFIRMATION",
        "last_observed_timestamp": "2026-12-08T10:15:40Z",
        "last_observed_region": "SEC-05 (East Tech Corridor)",
        "last_observed_source": "Municipal CAD Dispatch",
        "confidence_score": 0.81
    },
    {
        "subject_id": "POI-1104",
        "full_name": "Jordan Blake",
        "alias": "Viper",
        "designation": "INFRASTRUCTURE TAMPERING OPERATOR",
        "risk_level": "High",
        "threat_rating": 79,
        "age": 38,
        "gender": "Male",
        "profile_embedding": generate_unit_vector(128),
        "social_footprint": {
            "github": "https://github.com/blake-viper-exploit",
            "linkedin": "https://linkedin.com/in/jordan-blake-sec",
            "x": "https://x.com/viper_blake",
            "telegram": "@viper_blake"
        },
        "intelligence_profile": {
            "primary_domain": "SCADA / Transit Grid Tampering",
            "threat_vector": "Physical & Control-Plane Sabotage",
            "osint_mentions": 21,
            "confidence_tier": "Confirmed Active"
        },
        "known_locations": ["South Transit Hub", "Downtown Central"],
        "criminal_record": ["Power Substation Tampering (2024)"],
        "verification_status": "CONFIRMED_ACTIVE",
        "last_observed_timestamp": "2026-12-08T09:44:18Z",
        "last_observed_region": "SEC-06 (South Transit Hub)",
        "last_observed_source": "Urban Open-Source Blotter",
        "confidence_score": 0.91
    }
]

Path("data/intelligence").mkdir(parents=True, exist_ok=True)
with open("data/intelligence/persons_of_interest.json", "w", encoding="utf-8") as f:
    json.dump(POI_RECORDS, f, indent=2)


# 3. 3D Threat & Network Topology Generator (Spatial + Graph Coordinates)
def generate_3d_topology_profile(subject_id, full_name, region_label):
    nodes = [
        {"node": "primary_entity", "coords": [0.0, 0.25, 0.35]},
        {"node": "syndicate_hub", "coords": [0.42, 0.45, -0.10]},
        {"node": "sector_anchor", "coords": [-0.38, 0.15, 0.22]},
        {"node": "news_cluster_alpha", "coords": [0.18, -0.32, 0.40]},
        {"node": "news_cluster_beta", "coords": [-0.25, -0.44, -0.18]},
        {"node": "dispatch_relay", "coords": [0.55, -0.12, 0.15]},
        {"node": "osint_source_node", "coords": [-0.52, 0.48, -0.25]}
    ]

    vertices = []
    for n in nodes:
        vertices.append({
            "node": n["node"],
            "x": round(n["coords"][0], 4),
            "y": round(n["coords"][1], 4),
            "z": round(n["coords"][2], 4)
        })

    # Dense 3D risk terrain lattice points for interactive Three.js rendering
    for u in range(-4, 5):
        for v in range(-4, 5):
            x = u * 0.18
            y = v * 0.18
            r2 = x * x + y * y
            z = math.cos(r2 * 2.2) * 0.38 * math.exp(-r2 * 0.45)
            vertices.append({
                "node": f"terrain_grid_{u}_{v}",
                "x": round(x, 4),
                "y": round(y, 4),
                "z": round(z, 4)
            })

    return {
        "subject_id": subject_id,
        "full_name": full_name,
        "region_label": region_label,
        "reconstruction_timestamp": "2026-12-08T12:57:05Z",
        "topology_node_count": len(vertices),
        "orientation_angles": {"pitch_deg": -8.5, "yaw_deg": 14.0, "roll_deg": 0.0},
        "network_centrality": 0.874,
        "risk_density_index": 0.912,
        "dispersion_radius_km": 4.8,
        "topology_hash": f"SHA256-{subject_id}-3DTOPO",
        "vertices": vertices
    }


profiles_3d = {}
for p in POI_RECORDS:
    profiles_3d[p["subject_id"]] = generate_3d_topology_profile(
        p["subject_id"], p["full_name"], p["last_observed_region"]
    )

with open("data/intelligence/3d_topology_profiles.json", "w", encoding="utf-8") as f:
    json.dump(profiles_3d, f, indent=2)


# 4. Urban Crime Ontology Generator (OSINT & Text Sources)
ontology = {
    "ontology_name": "ARGUS Urban Crime & Threat Ontology",
    "version": "3.0.0",
    "classes": [
        "PersonOfInterest",
        "CrimeIncident",
        "IntelligenceSource",
        "WeaponSystem",
        "UrbanSector",
        "SyndicateNetwork",
        "TacticalResponseUnit"
    ],
    "relationships": [
        {"subject": "PersonOfInterest", "predicate": "INVOLVED_IN", "object": "CrimeIncident"},
        {"subject": "CrimeIncident", "predicate": "LOCATED_IN", "object": "UrbanSector"},
        {"subject": "IntelligenceSource", "predicate": "MONITORS_SECTOR", "object": "UrbanSector"},
        {"subject": "IntelligenceSource", "predicate": "EXTRACTED_ENTITY", "object": "PersonOfInterest"},
        {"subject": "PersonOfInterest", "predicate": "AFFILIATED_WITH", "object": "SyndicateNetwork"},
        {"subject": "CrimeIncident", "predicate": "UTILIZED_WEAPON", "object": "WeaponSystem"},
        {"subject": "TacticalResponseUnit", "predicate": "DISPATCHED_TO", "object": "CrimeIncident"}
    ],
    "knowledge_triples": [
        {"subject": "POI-8821", "predicate": "INVOLVED_IN", "object": "INC-2026-0012"},
        {"subject": "POI-8821", "predicate": "AFFILIATED_WITH", "object": "DarkFiber Syndicate"},
        {"subject": "RSS-METRO-CRIME", "predicate": "EXTRACTED_ENTITY", "object": "POI-8821"},
        {"subject": "INC-2026-0012", "predicate": "LOCATED_IN", "object": "SEC-01"},
        {"subject": "POI-9043", "predicate": "INVOLVED_IN", "object": "INC-2026-0045"},
        {"subject": "POI-9043", "predicate": "AFFILIATED_WITH", "object": "BlackWave Logistics"},
        {"subject": "SCRAPER-CIVIC-WIRE", "predicate": "EXTRACTED_ENTITY", "object": "POI-9043"},
        {"subject": "POI-3312", "predicate": "AFFILIATED_WITH", "object": "BlackWave Logistics"},
        {"subject": "POI-5520", "predicate": "AFFILIATED_WITH", "object": "Apex Ledger Syndicate"},
        {"subject": "UNIT-108", "predicate": "DISPATCHED_TO", "object": "INC-2026-0012"}
    ],
    "syndicates": [
        {"name": "DarkFiber Syndicate", "threat_tier": "Critical", "focus": "Cyber Infrastructure & Grid Intrusion"},
        {"name": "BlackWave Logistics", "threat_tier": "Critical", "focus": "Contraband & Illegal Munitions"},
        {"name": "Apex Ledger Syndicate", "threat_tier": "High", "focus": "Automated Financial Wire Fraud"}
    ]
}

Path("data/ontology").mkdir(parents=True, exist_ok=True)
with open("data/ontology/urban_crime_ontology.json", "w", encoding="utf-8") as f:
    json.dump(ontology, f, indent=2)


# 5. News Scraper Fallback Cache (used when offline or in deterministic tests)
news_seeds = [
    {
        "title": "Police Investigate Overnight Armed Robbery Near Downtown Central Commercial Plaza",
        "summary": "Authorities responded to reports of an armed robbery involving a firearm outside a commercial plaza in Downtown Central late Tuesday.",
        "source": "Metro Daily Chronicle",
        "url": "https://example.org/news/downtown-armed-robbery",
        "published_at": "2026-12-09T22:15:00Z"
    },
    {
        "title": "West Harbor District Warehouses Targeted in Coordinated Cargo Burglary",
        "summary": "Port authorities reported forced entry at an industrial warehouse in the West Harbor District with suspects using pry tools.",
        "source": "Civic Safety Wire",
        "url": "https://example.org/news/harbor-warehouse-burglary",
        "published_at": "2026-12-09T18:40:00Z"
    },
    {
        "title": "Data Center Intrusion Attempt Flagged Along East Tech Corridor",
        "summary": "Cyber response units neutralized a hardware injector attempt at a data center facility in East Tech Corridor.",
        "source": "Regional Crime Gazette",
        "url": "https://example.org/news/east-tech-cyber-intrusion",
        "published_at": "2026-12-09T15:10:00Z"
    },
    {
        "title": "Transit Police Report Aggravated Assault at South Transit Hub",
        "summary": "Commuters alerted transit officers after an assault near the South Transit Hub concourse involving a blunt object.",
        "source": "Urban Open-Source Blotter",
        "url": "https://example.org/news/south-transit-assault",
        "published_at": "2026-12-09T11:25:00Z"
    },
    {
        "title": "Vehicle Theft Ring Disrupted Near University Heights Parking Structure",
        "summary": "Local patrol units recovered three stolen vehicles near the University Heights parking complex.",
        "source": "Metro Daily Chronicle",
        "url": "https://example.org/news/university-vehicle-theft",
        "published_at": "2026-12-09T08:05:00Z"
    }
]

Path("data/news_cache").mkdir(parents=True, exist_ok=True)
with open("data/news_cache/scraped_news_seed.json", "w", encoding="utf-8") as f:
    json.dump(news_seeds, f, indent=2)

print(f"Data generation complete: {len(incidents)} incidents, {len(POI_RECORDS)} POIs, {len(profiles_3d)} 3D topologies, {len(news_seeds)} news seeds.")
