# ADR-001: Contratos de Datos Bloqueantes y Fijación de Dependencias

- **Estado:** Aceptado (2026-12-02)
- **Contexto:** Al recrear el entorno en Python 3.13, `scikit-learn==1.9.1` rompió la carga del artefacto `champion_rf_v2.joblib` entrenado en `1.6.1` (`AttributeError` en `SimpleImputer`). Además, entradas fuera de rango físico o columnas nulas podrían degradar silenciosamente las predicciones OPEX.
- **Decisión:** Fijar `scikit-learn==1.6.1` en `requirements.txt` e implementar `app/data_contracts.py` + `tests/test_data_contracts.py` como compuerta bloqueante en CI (`Recall >= 0.80`, `ROC-AUC >= 0.90`, `Brier <= 0.10`).
- **Consecuencias:** Se elimina el *dependency skew* entre entrenamiento y serving; cualquier dato corrupto o modelo degradado detiene la compilación de Docker antes de llegar a staging.
