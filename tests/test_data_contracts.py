"""Pruebas automatizadas de contratos de datos y quality gate del modelo."""

import json
from pathlib import Path
import joblib
import pandas as pd
import pytest

from app.data_contracts import (
    REQUIRED_FEATURES,
    DataContractViolation,
    validate_inmuebles_dataframe,
)


def _sample_valid_batch() -> pd.DataFrame:
    return pd.DataFrame([
        {
            "Compacidad_Relativa": 0.98, "Area_Superficie": 514.5, "Area_Pared": 294.0,
            "Area_Techo": 110.25, "Altura_Total": 7.0, "Orientacion": 2,
            "Area_Acristalamiento": 0.40, "Distribucion_Acristalamiento": 1,
        },
        {
            "Compacidad_Relativa": 0.64, "Area_Superficie": 784.0, "Area_Pared": 343.0,
            "Area_Techo": 220.5, "Altura_Total": 3.5, "Orientacion": 4,
            "Area_Acristalamiento": 0.10, "Distribucion_Acristalamiento": 2,
        },
    ])


def test_valid_batch_passes_data_contract():
    df = _sample_valid_batch()
    assert validate_inmuebles_dataframe(df) is True


def test_missing_column_blocks_pipeline():
    df = _sample_valid_batch().drop(columns=["Altura_Total"])
    with pytest.raises(DataContractViolation, match="faltan columnas"):
        validate_inmuebles_dataframe(df)


def test_null_value_blocks_pipeline():
    df = _sample_valid_batch()
    df.loc[0, "Area_Superficie"] = None
    with pytest.raises(DataContractViolation, match="valores nulos"):
        validate_inmuebles_dataframe(df)


def test_out_of_range_physical_value_blocks_pipeline():
    df = _sample_valid_batch()
    df.loc[0, "Altura_Total"] = 99.0  # Imposible para el contrato (2.5 a 15.0 m)
    with pytest.raises(DataContractViolation, match="fuera de rango"):
        validate_inmuebles_dataframe(df)


def test_invalid_orientation_blocks_pipeline():
    df = _sample_valid_batch()
    df.loc[1, "Orientacion"] = 9
    with pytest.raises(DataContractViolation, match="Orientacion"):
        validate_inmuebles_dataframe(df)


def test_duplicate_records_block_pipeline():
    df = pd.concat([_sample_valid_batch(), _sample_valid_batch().iloc[[0]]], ignore_index=True)
    with pytest.raises(DataContractViolation, match="duplicados"):
        validate_inmuebles_dataframe(df)


def test_model_quality_gate_and_artifact_integrity():
    meta_path = Path("model/model_metadata.json")
    model_path = Path("model/champion_rf_v2.joblib")
    assert meta_path.exists() and model_path.exists()

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    metrics = meta["test_metrics_u30"]

    # Quality gates obligatorios para promoción a producción
    assert metrics["recall"] >= 0.80, f"Quality gate falló: Recall={metrics['recall']} < 0.80"
    assert metrics["roc_auc"] >= 0.90, f"Quality gate falló: ROC-AUC={metrics['roc_auc']} < 0.90"
    assert metrics["brier_score"] <= 0.10, f"Quality gate falló: Brier={metrics['brier_score']} > 0.10"
    assert meta["features"] == REQUIRED_FEATURES

    clf = joblib.load(model_path)
    df = _sample_valid_batch()
    probs = clf.predict_proba(df[REQUIRED_FEATURES])[:, 1]
    assert len(probs) == 2
    assert all(0.0 <= float(p) <= 1.0 for p in probs)
