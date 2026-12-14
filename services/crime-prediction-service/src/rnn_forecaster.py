"""
Temporal Recurrent Neural Network (RNN) for Regional Crime Rate Forecasting.
Trains a NumPy Elman RNN with Backpropagation Through Time (BPTT) on daily
regional crime-rate sequences and forecasts multi-step future crime rates.
"""
import json
import logging
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

logger = logging.getLogger("argus-rnn-forecaster")


class ElmanRNN:
    """Two-feature sequence-to-one Elman RNN trained with BPTT and gradient clipping."""

    def __init__(self, input_dim: int = 2, hidden_dim: int = 12, output_dim: int = 2, seed: int = 42):
        rng = np.random.default_rng(seed)
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.output_dim = output_dim

        scale_xh = np.sqrt(1.0 / input_dim)
        scale_hh = np.sqrt(1.0 / hidden_dim)
        self.W_xh = rng.normal(0.0, scale_xh, (hidden_dim, input_dim))
        self.W_hh = rng.normal(0.0, scale_hh, (hidden_dim, hidden_dim))
        self.b_h = np.zeros((hidden_dim, 1))
        self.W_hy = rng.normal(0.0, scale_hh, (output_dim, hidden_dim))
        self.b_y = np.zeros((output_dim, 1))

    def forward_sequence(self, x_seq: np.ndarray) -> Tuple[np.ndarray, List[np.ndarray]]:
        """Run RNN over sequence shape (T, input_dim). Returns (y_pred, hidden_states)."""
        h = np.zeros((self.hidden_dim, 1))
        states = [h]
        for t in range(x_seq.shape[0]):
            x_t = x_seq[t].reshape(self.input_dim, 1)
            h = np.tanh(self.W_xh @ x_t + self.W_hh @ h + self.b_h)
            states.append(h)
        y_pred = self.W_hy @ h + self.b_y
        return y_pred.ravel(), states

    def fit(self, X: np.ndarray, Y: np.ndarray, epochs: int = 80, lr: float = 0.015) -> float:
        """Train RNN via BPTT over X shape (N, T, input_dim) and Y shape (N, output_dim)."""
        if len(X) == 0:
            return 0.0

        last_rmse = 0.0
        for _ in range(epochs):
            sq_err = 0.0
            for i in range(len(X)):
                x_seq = X[i]
                target = Y[i].reshape(self.output_dim, 1)

                y_pred_flat, states = self.forward_sequence(x_seq)
                y_pred = y_pred_flat.reshape(self.output_dim, 1)
                err = y_pred - target
                sq_err += float(np.mean(err ** 2))

                dW_hy = err @ states[-1].T
                db_y = err
                dh_next = self.W_hy.T @ err

                dW_xh = np.zeros_like(self.W_xh)
                dW_hh = np.zeros_like(self.W_hh)
                db_h = np.zeros_like(self.b_h)

                for t in reversed(range(x_seq.shape[0])):
                    h_t = states[t + 1]
                    h_prev = states[t]
                    dtanh = (1.0 - h_t * h_t) * dh_next
                    x_t = x_seq[t].reshape(self.input_dim, 1)
                    dW_xh += dtanh @ x_t.T
                    dW_hh += dtanh @ h_prev.T
                    db_h += dtanh
                    dh_next = self.W_hh.T @ dtanh

                for grad in (dW_xh, dW_hh, db_h, dW_hy, db_y):
                    np.clip(grad, -1.0, 1.0, out=grad)

                self.W_xh -= lr * dW_xh
                self.W_hh -= lr * dW_hh
                self.b_h -= lr * db_h
                self.W_hy -= lr * dW_hy
                self.b_y -= lr * db_y

            last_rmse = float(np.sqrt(sq_err / len(X)))
        return last_rmse

    def save(self, path: Path) -> None:
        np.savez(
            path,
            W_xh=self.W_xh,
            W_hh=self.W_hh,
            b_h=self.b_h,
            W_hy=self.W_hy,
            b_y=self.b_y,
        )

    def load(self, path: Path) -> bool:
        if not path.exists():
            return False
        data = np.load(path)
        self.W_xh = data["W_xh"]
        self.W_hh = data["W_hh"]
        self.b_h = data["b_h"]
        self.W_hy = data["W_hy"]
        self.b_y = data["b_y"]
        return True


class RegionalCrimeRNNForecaster:
    """Computes current regional crime rates and RNN-predicted future crime rates."""

    SECTOR_POP_SCALE = 12.5  # Multiplier to express daily count as rate per 10k baseline index

    def __init__(self, data_path: Path, artifacts_dir: Path, window_size: int = 7):
        self.data_path = data_path
        self.artifacts_dir = artifacts_dir
        self.artifacts_dir.mkdir(parents=True, exist_ok=True)
        self.window_size = window_size
        self.rnn = ElmanRNN(input_dim=2, hidden_dim=12, output_dim=2)
        self.metrics: Dict[str, Any] = {}
        self._max_count = 5.0

    def _load_incidents(self) -> List[Dict[str, Any]]:
        if not self.data_path.exists():
            return []
        with open(self.data_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []

    def _build_sector_series(self, incidents: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        grouped: Dict[str, Dict[str, Any]] = {}
        all_days = set()

        for inc in incidents:
            code = inc.get("sector_code", "SEC-00")
            name = inc.get("sector_name", code)
            ts_str = str(inc.get("timestamp", ""))[:10]
            try:
                datetime.strptime(ts_str, "%Y-%m-%d")
            except ValueError:
                ts_str = "2026-12-01"
            all_days.add(ts_str)

            if code not in grouped:
                grouped[code] = {
                    "sector_code": code,
                    "sector_name": name,
                    "lats": [],
                    "lons": [],
                    "severities": [],
                    "daily": defaultdict(list),
                }
            grouped[code]["lats"].append(float(inc.get("latitude", 34.0522)))
            grouped[code]["lons"].append(float(inc.get("longitude", -118.2437)))
            grouped[code]["severities"].append(float(inc.get("severity_score", 50.0)))
            grouped[code]["daily"][ts_str].append(float(inc.get("severity_score", 50.0)))

        sorted_days = sorted(all_days)
        for info in grouped.values():
            series = []
            for day in sorted_days:
                sevs = info["daily"].get(day, [])
                cnt = float(len(sevs))
                mean_sev = float(sum(sevs) / len(sevs)) if sevs else (
                    sum(info["severities"]) / max(1, len(info["severities"]))
                )
                series.append([cnt, mean_sev])
            info["series"] = np.array(series, dtype=np.float64)
            info["days"] = sorted_days

        return grouped

    def train(self) -> Dict[str, Any]:
        incidents = self._load_incidents()
        grouped = self._build_sector_series(incidents)

        max_cnt = 1.0
        for info in grouped.values():
            if len(info["series"]) > 0:
                max_cnt = max(max_cnt, float(np.max(info["series"][:, 0])))
        self._max_count = max_cnt

        X_samples, Y_samples = [], []
        for info in grouped.values():
            seq = info["series"]
            if len(seq) <= self.window_size:
                continue
            norm_seq = np.column_stack([seq[:, 0] / self._max_count, seq[:, 1] / 100.0])
            for i in range(len(norm_seq) - self.window_size):
                X_samples.append(norm_seq[i : i + self.window_size])
                Y_samples.append(norm_seq[i + self.window_size])

        X_arr = np.array(X_samples, dtype=np.float64)
        Y_arr = np.array(Y_samples, dtype=np.float64)

        self.rnn = ElmanRNN(input_dim=2, hidden_dim=12, output_dim=2)
        train_rmse = self.rnn.fit(X_arr, Y_arr, epochs=80, lr=0.015)

        self.rnn.save(self.artifacts_dir / "rnn_weights.npz")
        self.metrics = {
            "model_type": "Elman RNN (NumPy BPTT)",
            "sequence_window_days": self.window_size,
            "hidden_units": self.rnn.hidden_dim,
            "training_sequences": int(len(X_arr)),
            "train_rmse": round(train_rmse, 4),
            "max_daily_count_scale": round(self._max_count, 2),
        }
        with open(self.artifacts_dir / "rnn_metrics.json", "w", encoding="utf-8") as f:
            json.dump(self.metrics, f, indent=2)

        logger.info(f"RNN training complete: {self.metrics}")
        return self.metrics

    def load_or_train(self) -> None:
        weights_ok = self.rnn.load(self.artifacts_dir / "rnn_weights.npz")
        metrics_path = self.artifacts_dir / "rnn_metrics.json"
        if weights_ok and metrics_path.exists():
            with open(metrics_path, "r", encoding="utf-8") as f:
                self.metrics = json.load(f)
            self._max_count = float(self.metrics.get("max_daily_count_scale", 5.0))
        else:
            self.train()

    def _risk_tier(self, rate_per_10k: float, mean_sev: float) -> str:
        composite = rate_per_10k * 1.4 + mean_sev * 0.65
        if composite >= 82:
            return "Critical"
        if composite >= 68:
            return "High"
        if composite >= 50:
            return "Medium"
        return "Low"

    def get_regional_rates(self) -> List[Dict[str, Any]]:
        incidents = self._load_incidents()
        grouped = self._build_sector_series(incidents)
        results = []

        for code, info in grouped.items():
            seq = info["series"]
            recent = seq[-self.window_size :] if len(seq) >= self.window_size else seq
            current_daily = float(np.mean(recent[:, 0])) if len(recent) else 0.0
            prior = seq[-2 * self.window_size : -self.window_size] if len(seq) >= 2 * self.window_size else recent
            prior_daily = float(np.mean(prior[:, 0])) if len(prior) else current_daily

            mean_sev = float(np.mean(info["severities"])) if info["severities"] else 50.0
            rate_per_10k = round(current_daily * self.SECTOR_POP_SCALE, 2)
            momentum_pct = round(((current_daily - prior_daily) / max(0.25, prior_daily)) * 100.0, 1)

            results.append({
                "sector_code": code,
                "sector_name": info["sector_name"],
                "latitude": round(sum(info["lats"]) / len(info["lats"]), 6),
                "longitude": round(sum(info["lons"]) / len(info["lons"]), 6),
                "total_incidents": len(info["severities"]),
                "current_daily_rate": round(current_daily, 2),
                "current_rate_per_10k": rate_per_10k,
                "mean_severity": round(mean_sev, 2),
                "recent_change_pct": momentum_pct,
                "risk_tier": self._risk_tier(rate_per_10k, mean_sev),
            })

        return sorted(results, key=lambda r: r["current_rate_per_10k"], reverse=True)

    def forecast_future_rates(self, horizon: int = 7, mode: str = "rnn") -> Dict[str, Any]:
        self.load_or_train()
        incidents = self._load_incidents()
        grouped = self._build_sector_series(incidents)
        horizon = max(1, min(30, horizon))
        mode_norm = mode.lower().strip()

        forecasts = []
        for code, info in grouped.items():
            seq = info["series"]
            if len(seq) == 0:
                continue

            pad_len = max(0, self.window_size - len(seq))
            if pad_len > 0:
                pad_rows = np.tile(seq[0], (pad_len, 1))
                seq_padded = np.vstack([pad_rows, seq])
            else:
                seq_padded = seq

            recent_raw = seq_padded[-self.window_size :]
            current_daily = float(np.mean(recent_raw[:, 0]))
            current_sev = float(np.mean(recent_raw[:, 1]))
            current_rate_10k = round(current_daily * self.SECTOR_POP_SCALE, 2)

            norm_window = np.column_stack([
                recent_raw[:, 0] / max(1.0, self._max_count),
                recent_raw[:, 1] / 100.0,
            ])

            daily_predictions = []
            rolling_win = norm_window.copy()
            ema_count = current_daily

            for step in range(1, horizon + 1):
                rnn_out, _ = self.rnn.forward_sequence(rolling_win)
                rnn_cnt = max(0.1, float(rnn_out[0]) * max(1.0, self._max_count))
                rnn_sev = max(10.0, min(100.0, float(rnn_out[1]) * 100.0))

                ema_count = 0.65 * ema_count + 0.35 * float(recent_raw[-1, 0])
                if mode_norm == "moving_avg":
                    pred_cnt = ema_count
                    pred_sev = current_sev
                elif mode_norm == "hybrid":
                    pred_cnt = 0.7 * rnn_cnt + 0.3 * ema_count
                    pred_sev = 0.7 * rnn_sev + 0.3 * current_sev
                else:
                    pred_cnt = rnn_cnt
                    pred_sev = rnn_sev

                pred_cnt = round(max(0.1, pred_cnt), 2)
                pred_sev = round(max(10.0, min(100.0, pred_sev)), 2)
                pred_rate_10k = round(pred_cnt * self.SECTOR_POP_SCALE, 2)

                daily_predictions.append({
                    "day_offset": step,
                    "predicted_daily_incidents": pred_cnt,
                    "predicted_rate_per_10k": pred_rate_10k,
                    "predicted_mean_severity": pred_sev,
                })

                next_norm = np.array([[pred_cnt / max(1.0, self._max_count), pred_sev / 100.0]])
                rolling_win = np.vstack([rolling_win[1:], next_norm])

            future_avg_cnt = round(
                sum(d["predicted_daily_incidents"] for d in daily_predictions) / len(daily_predictions), 2
            )
            future_rate_10k = round(future_avg_cnt * self.SECTOR_POP_SCALE, 2)
            future_sev = round(
                sum(d["predicted_mean_severity"] for d in daily_predictions) / len(daily_predictions), 2
            )
            delta_pct = round(((future_rate_10k - current_rate_10k) / max(1.0, current_rate_10k)) * 100.0, 1)

            if delta_pct >= 5.0:
                trend = "RISING"
            elif delta_pct <= -5.0:
                trend = "DECLINING"
            else:
                trend = "STABLE"

            forecasts.append({
                "sector_code": code,
                "sector_name": info["sector_name"],
                "latitude": round(sum(info["lats"]) / len(info["lats"]), 6),
                "longitude": round(sum(info["lons"]) / len(info["lons"]), 6),
                "current_daily_rate": round(current_daily, 2),
                "current_rate_per_10k": current_rate_10k,
                "predicted_future_daily_rate": future_avg_cnt,
                "predicted_future_rate_per_10k": future_rate_10k,
                "predicted_mean_severity": future_sev,
                "rate_delta_pct": delta_pct,
                "trend_direction": trend,
                "forecast_risk_tier": self._risk_tier(future_rate_10k, future_sev),
                "daily_forecast": daily_predictions,
            })

        forecasts.sort(key=lambda x: x["predicted_future_rate_per_10k"], reverse=True)
        return {
            "forecast_mode": mode_norm,
            "horizon_days": horizon,
            "model_metrics": self.metrics,
            "regions": forecasts,
        }
