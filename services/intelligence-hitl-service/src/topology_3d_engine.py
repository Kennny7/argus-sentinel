import json
import math
from datetime import datetime
from pathlib import Path
from typing import Dict, Any


class ThreatTopology3DEngine:
    """Builds and persists 3D spatial threat and entity-network topology structures."""

    def __init__(self, storage_path: Path):
        self.storage_path = storage_path
        self.profiles_3d: Dict[str, Any] = {}
        self.load_profiles()

    def load_profiles(self):
        if self.storage_path.exists():
            with open(self.storage_path, "r", encoding="utf-8") as f:
                self.profiles_3d = json.load(f)
        else:
            self.profiles_3d = {}

    def save_profiles(self):
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(self.profiles_3d, f, indent=2)

    def reconstruct_3d_profile(
        self,
        subject_id: str,
        full_name: str,
        pitch: float = 0.0,
        yaw: float = 0.0,
        roll: float = 0.0,
        region_label: str = "SEC-01 (Downtown Central)",
    ) -> Dict[str, Any]:
        nodes = [
            {"node": "primary_entity", "coords": [0.0, 0.25, 0.35]},
            {"node": "syndicate_hub", "coords": [0.42, 0.45, -0.10]},
            {"node": "sector_anchor", "coords": [-0.38, 0.15, 0.22]},
            {"node": "news_cluster_alpha", "coords": [0.18, -0.32, 0.40]},
            {"node": "news_cluster_beta", "coords": [-0.25, -0.44, -0.18]},
            {"node": "dispatch_relay", "coords": [0.55, -0.12, 0.15]},
            {"node": "osint_source_node", "coords": [-0.52, 0.48, -0.25]},
        ]

        vertices = [
            {
                "node": n["node"],
                "x": round(n["coords"][0], 4),
                "y": round(n["coords"][1], 4),
                "z": round(n["coords"][2], 4),
            }
            for n in nodes
        ]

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
                    "z": round(z, 4),
                })

        profile = {
            "subject_id": subject_id,
            "full_name": full_name,
            "region_label": region_label,
            "reconstruction_timestamp": datetime.utcnow().isoformat() + "Z",
            "topology_node_count": len(vertices),
            "orientation_angles": {
                "pitch_deg": round(pitch, 2),
                "yaw_deg": round(yaw, 2),
                "roll_deg": round(roll, 2),
            },
            "network_centrality": 0.884,
            "risk_density_index": 0.918,
            "dispersion_radius_km": 4.6,
            "topology_hash": f"SHA256-{subject_id}-3DTOPO",
            "vertices": vertices,
        }

        self.profiles_3d[subject_id] = profile
        self.save_profiles()
        return profile

    def get_profile(self, subject_id: str) -> Dict[str, Any]:
        self.load_profiles()
        if subject_id in self.profiles_3d:
            return self.profiles_3d[subject_id]
        if self.profiles_3d:
            return list(self.profiles_3d.values())[0]
        return self.reconstruct_3d_profile(subject_id, "Unknown Entity")
