"""Módulo de observabilidad, monitoreo de drift, auditoría y evaluación de SLOs."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

AUDIT_LOG_PATH = Path("evidence/logs/predictions_audit.jsonl")


def compute_psi(expected: np.ndarray, actual: np.ndarray, bins: int = 10) -> float:
    """Calcula Population Stability Index (PSI) entre distribución base y ventana actual."""
    eps = 1e-6
    quantiles = np.linspace(0, 100, bins + 1)
    breaks = np.unique(np.percentile(expected, quantiles))
    if len(breaks) < 3:
        return 0.0
    exp_counts, _ = np.histogram(expected, bins=breaks)
    act_counts, _ = np.histogram(actual, bins=breaks)
    exp_pct = np.clip(exp_counts / max(len(expected), 1), eps, 1.0)
    act_pct = np.clip(act_counts / max(len(actual), 1), eps, 1.0)
    return float(np.sum((act_pct - exp_pct) * np.log(act_pct / exp_pct)))


def evaluate_drift(baseline_df: pd.DataFrame, current_df: pd.DataFrame) -> dict[str, Any]:
    """Evalúa data drift por feature (PSI) y prediction drift."""
    feature_psi: dict[str, float] = {}
    for col in baseline_df.columns:
        if pd.api.types.is_numeric_dtype(baseline_df[col]):
            feature_psi[col] = round(
                compute_psi(baseline_df[col].to_numpy(), current_df[col].to_numpy()), 4
            )
    max_psi = max(feature_psi.values()) if feature_psi else 0.0
    status = "CRITICAL" if max_psi >= 0.25 else ("WARNING" if max_psi >= 0.10 else "OK")
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": status,
        "max_psi": max_psi,
        "thresholds": {"warning": 0.10, "critical": 0.25},
        "feature_psi": feature_psi,
    }


def log_prediction_audit(
    payload: dict[str, Any],
    probability: float,
    prediction: int,
    latency_ms: float,
    model_version: str = "v2.0-champion-rf",
) -> dict[str, Any]:
    """Registra predicción anonimizada (SHA-256 del payload, sin PII) para linaje y auditoría."""
    AUDIT_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    canonical = json.dumps(payload, sort_keys=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "request_hash": hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16],
        "model_version": model_version,
        "probability": round(float(probability), 6),
        "prediction": int(prediction),
        "latency_ms": round(float(latency_ms), 3),
    }
    with AUDIT_LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")
    return record


def summarize_latency(latencies_ms: list[float]) -> dict[str, float]:
    """Calcula percentiles p50, p95, p99 y throughput."""
    arr = np.array(latencies_ms, dtype=float)
    total_s = max(float(np.sum(arr)) / 1000.0, 1e-6)
    return {
        "count": len(latencies_ms),
        "p50_ms": round(float(np.percentile(arr, 50)), 3),
        "p95_ms": round(float(np.percentile(arr, 95)), 3),
        "p99_ms": round(float(np.percentile(arr, 99)), 3),
        "throughput_rps": round(len(latencies_ms) / total_s, 1),
    }
