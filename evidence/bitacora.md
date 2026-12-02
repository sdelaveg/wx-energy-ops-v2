# Bitácora Técnica y de Decisiones — Fase III (`wx-energy-ops-v2`)

**Autor:** Sergio Eduardo de la Vega Herrera  
**Repositorio:** `sdelaveg/wx-energy-ops-v2`  
**Rama de trabajo:** `feat/fase3-mlops-gitops` (creada desde `v1.0.0`, commit `dbd6232`)

## Registro de Entradas

- **2026-12-01 | Hito 1 — Higiene y Rama de Trabajo:** Se clonó el repositorio base `v1.0.0`, se creó la rama `feat/fase3-mlops-gitops` para operar mediante Pull Requests (GitOps) y se incorporó `.gitignore` removiendo archivos binarios `__pycache__` del control de versiones.
- **2026-12-01 | Hito 2 — Contratos de Datos y Quality Gate:** Se diseñó `app/data_contracts.py` alineado al esquema Pydantic (`InmuebleInput`) y las pruebas bloqueantes en `tests/test_data_contracts.py` para garantizar que datos nulos, fuera de rango físico o modelos con `Recall < 0.80` detengan automáticamente el pipeline CI.

- **2026-12-02 | Hito 3 — Incidente real de versionado (`scikit-learn` 1.9.1 vs. 1.6.1) y remediación:** Al recrear el entorno en Python 3.13 se instaló `scikit-learn==1.9.1`, provocando `AttributeError: 'SimpleImputer' object has no attribute '_fill_dtype'` en 7/17 pruebas porque `champion_rf_v2.joblib` fue entrenado con `scikit-learn==1.6.1`. Diagnóstico: *dependency skew* entre entrenamiento y serving. Solución: fijar `scikit-learn==1.6.1` en `.venv` y `requirements.txt`. Validación: `17 passed` registrados en `evidence/logs/pytest_17_passed.txt`.

- **2026-12-02 | Hito 4 — CI/CD ampliado y GitOps declarativo:** Se agregó `Makefile`, configuración de linting (`ruff.toml`), manifiestos declarativos por ambiente (`deploy/base`, `deploy/overlays/{staging,production}`, `configs/{staging,production}.yaml`), cobertura en `pytest` (94 % total en `app/`), smoke test en verde y workflow `cd_gitops.yml`.

- **2026-12-02 | Hito 5 — Fallo controlado y reversión GitOps (`git revert`):** Se introdujo intencionalmente una degradación en `model/model_metadata.json` (`recall=0.65`), verificando que el *quality gate* bloqueó el pipeline CI en GitHub Actions antes de la construcción de la imagen Docker. Se ejecutó `git revert HEAD`, restaurando `recall=0.871` y devolviendo el CI a estado verde (17/17 pruebas).

- **2026-12-02 | Hito 6 — Documentación de Arquitectura y Preparación de PR:** Se añadieron `docs/adr/ADR-001`, `docs/adr/ADR-002`, `docs/DATA_CARD.md` y la sección de Pipeline Fase III con badge CI en `README.md`, listos para revisión y merge vía Pull Request hacia `main`.
