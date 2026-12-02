# Data Card — `wx-energy-ops-v2` (HVAC OPEX Classifier)

- **Dominio:** Geometría arquitectónica y eficiencia energética de inmuebles corporativos (BBVA Facility Management).
- **Objetivo binario:** Clasificar inmuebles con sobreconsumo crítico HVAC por encima del percentil 80 físico (`66.64 kWh/m2`).
- **Esquema contractual (`app/data_contracts.py` y `app/schemas.py`):**
  - `Compacidad_Relativa`: float `[0.50, 1.00]`
  - `Area_Superficie`: float `(300.0, 1200.0]` m2
  - `Area_Pared`: float `(150.0, 600.0]` m2
  - `Area_Techo`: float `(80.0, 400.0]` m2
  - `Altura_Total`: float `(2.5, 15.0]` m
  - `Orientacion`: int `{2: Norte, 3: Este, 4: Sur, 5: Oeste}`
  - `Area_Acristalamiento`: float `[0.0, 1.0]`
  - `Distribucion_Acristalamiento`: int `{0..5}`
- **Privacidad y anonimización:** Sin PII ni identificadores nominales de sucursales o clientes; únicamente parámetros físicos del inmueble.
- **Reglas de calidad bloqueantes en CI:** Cero nulos, cero duplicados, validación de tipos numéricos, rangos físicos y detección de lotes constantes (`len >= 10`).
