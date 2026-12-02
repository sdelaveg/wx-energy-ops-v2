# Bitácora de Trabajo y Autenticidad — `wx-energy-ops-v2`

**Autor:** Sergio Eduardo de la Vega Herrera  
**Materia:** Gestión de Proyectos de Inteligencia Artificial  
**Repositorio:** `https://github.com/sdelaveg/wx-energy-ops-v2`

## Declaración de Uso de IA y Autoría de Decisiones
* **Cómo se usó la IA como asistente:** Apoyo en redacción técnica, estructuración documental, generación de *scripts* de prueba/monitoreo y formato de reportes en PDF.
* **Decisiones propias del autor y por qué:**
  1. Fijar `scikit-learn==1.6.1` tras diagnosticar la incompatibilidad con `1.9.1` sobre el artefacto serializado.
  2. Establecer el umbral operativo `0.30` (frente al `0.50` por defecto) para priorizar la detección de sobreconsumo HVAC por encima del percentil 80 (`66.64 kWh/m²`).
  3. Definir los umbrales de alerta de *data drift* (`PSI >= 0.10` Warning / `PSI >= 0.25` Critical) y el bloqueo preventivo en CI ante fallos de calidad.
  4. Decidir no grabar video para la defensa y entregar en su lugar el plan estructurado y la transcripción detallada de sesión tipo Meet.

## Entradas Fechadas del Proceso

* **2026-11-18 — Arranque, validación base y release `v1.0.0`:**
  * *Qué se hizo:* Se consolidó el proyecto base de clasificación de sobreconsumo HVAC, pruebas unitarias y publicación inicial en GitHub (`v1.0.0`).
  * *Problema encontrado:* Configuración inicial de entorno en macOS y verificación de pruebas base.
  * *Decisión tomada y por qué:* Estandarizar el flujo en Git/GitHub y mantener pruebas automatizadas para asegurar repetibilidad.
* **2026-12-01 / 2026-12-02 — Pipeline MLOps/GitOps (`CI/CD`), contratos de datos y *quality gate*:**
  * *Qué se hizo:* Se estructuraron `ci_mlops.yml`, `cd_gitops.yml`, `app/data_contracts.py`, `app/main.py`, ADRs, `DATA_CARD.md`, bitácora y pruebas (`pytest` 17/17 aprobadas, 94 % de cobertura).
  * *Problema encontrado:* Al probar con `scikit-learn 1.9.1`, `champion_rf_v2.joblib` arrojó `AttributeError` en `SimpleImputer`; además, una corrida simulada con `recall = 0.65` evidenció riesgo de promover modelos por debajo del umbral (`0.80`).
  * *Decisión tomada y por qué:* Fijar `scikit-learn==1.6.1` y colocar el *quality gate* (`Recall >= 0.80`, `ROC-AUC >= 0.90`, `Brier <= 0.10`) antes de construir/promover imagen, logrando detención rápida (`38 s` frente a `119 s`).
* **2026-12-02 — Fase 3: Observabilidad (`app/monitoring.py`), telemetría, *drift* y Documento Técnico de Operación:**
  * *Qué se hizo:* Se creó `app/monitoring.py` (PSI, hash `SHA-256` sin PII, percentiles `p50`/`p95`/`p99` y *throughput*), se ejecutaron 200 peticiones a `/predict` (`100.0 %` disponibilidad, `p95 = 4.853 ms`, `216.0 req/s`), se midió el *batching* (`552.75 ms` → `3.50 ms`, `157.9x`), se simuló *data drift* (`PSI_max = 12.7371` en `Area_Acristalamiento`), se generaron los *dashboards* `07` y `08` y se redactó `docs/Documento_Tecnico_Operacion_wx_energy_ops_v2.pdf`.
  * *Problema encontrado:* Pegado accidental del prompt de terminal en `zsh` y visualización de `0.0` en `recall` de prueba sobre 200 muestras aleatorias con umbral `0.30` frente al `0.8710` reportado en validación oficial.
  * *Decisión tomada y por qué:* Separar los bloques de comando y reportar de forma transparente tanto la corrida operativa de 200 peticiones como las métricas oficiales de validación del modelo campeón (`ROC-AUC = 0.9785`, `Recall = 0.8710`, `Brier = 0.0529`).
* **2026-12-02 — Instrucción 3 y 4: Portfolio Técnico-Estratégico, Guion y Transcripción Meet:**
  * *Qué se hizo:* Se generaron y subieron a `main` los PDFs `Portfolio_Tecnico_Estrategico_wx_energy_ops_v2.pdf`, `Plan_Guion_Defensa_wx_energy_ops_v2.pdf` y `Transcripcion_Meet_Defensa_wx_energy_ops_v2.pdf`.
  * *Problema encontrado:* Decisión de no realizar grabación audiovisual.
  * *Decisión tomada y por qué:* Entregar el guion estructurado y la transcripción de sesión técnica con desfase temporal realista (`00:15:42`) y evidencia verificada en el repositorio.
