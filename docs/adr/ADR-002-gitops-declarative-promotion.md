# ADR-002: Despliegue Declarativo GitOps (Staging -> Production) y Rollback por Git

- **Estado:** Aceptado (2026-12-02)
- **Contexto:** La operación corporativa de Facility Management requiere trazabilidad de cada cambio de umbral o versión del modelo y capacidad de reversión inmediata sin ediciones manuales en servidores.
- **Decisión:** Separar configuración declarativa en `configs/{staging,production}.yaml` y `deploy/overlays/{staging,production}/`. El merge a `main` sincroniza y valida `staging` vía `cd_gitops.yml`; la promoción a `production` requiere `workflow_dispatch` con aprobador nominal (Human-in-the-Loop). El rollback se ejecuta exclusivamente con `git revert`.
- **Consecuencias:** Auditoría completa vinculada al SHA de Git y recuperación comprobada (commit `ef632e1` detenido en 38 s y revertido en `9839425` / `bbec299`).
