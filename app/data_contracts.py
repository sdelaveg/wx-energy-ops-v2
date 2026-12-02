"""Contratos de datos bloqueantes para el pipeline MLOps de wx-energy-ops-v2."""

from typing import Dict, Tuple
import pandas as pd

REQUIRED_FEATURES = [
    "Compacidad_Relativa",
    "Area_Superficie",
    "Area_Pared",
    "Area_Techo",
    "Altura_Total",
    "Orientacion",
    "Area_Acristalamiento",
    "Distribucion_Acristalamiento",
]

# Rangos físicos y categóricos alineados a app/schemas.py (InmuebleInput)
NUMERIC_RANGES: Dict[str, Tuple[float, float]] = {
    "Compacidad_Relativa": (0.50, 1.00),
    "Area_Superficie": (300.01, 1200.00),
    "Area_Pared": (150.01, 600.00),
    "Area_Techo": (80.01, 400.00),
    "Altura_Total": (2.51, 15.00),
    "Area_Acristalamiento": (0.00, 1.00),
}

VALID_ORIENTACIONES = {2, 3, 4, 5}
VALID_DISTRIBUCIONES = {0, 1, 2, 3, 4, 5}


class DataContractViolation(ValueError):
    """Excepción disparada cuando un lote de entrada viola el contrato de datos."""


def validate_inmuebles_dataframe(
    df: pd.DataFrame,
    allow_duplicates: bool = False,
) -> bool:
    """Valida esquema, tipos, nulos, duplicados, rangos físicos y distribución básica."""
    if df is None or df.empty:
        raise DataContractViolation("Contrato violado: el DataFrame está vacío.")

    missing = [col for col in REQUIRED_FEATURES if col not in df.columns]
    if missing:
        raise DataContractViolation(f"Contrato violado: faltan columnas obligatorias {missing}.")

    subset = df[REQUIRED_FEATURES]

    if subset.isnull().any().any():
        null_cols = subset.columns[subset.isnull().any()].tolist()
        raise DataContractViolation(f"Contrato violado: valores nulos en {null_cols}.")

    if not allow_duplicates and subset.duplicated().any():
        dup_count = int(subset.duplicated().sum())
        raise DataContractViolation(f"Contrato violado: se detectaron {dup_count} registros duplicados.")

    for col in REQUIRED_FEATURES:
        if not pd.api.types.is_numeric_dtype(subset[col]):
            raise DataContractViolation(f"Contrato violado: la columna '{col}' no es numérica.")

    for col, (low, high) in NUMERIC_RANGES.items():
        out_of_range = ~subset[col].between(low, high)
        if out_of_range.any():
            bad_val = subset.loc[out_of_range, col].iloc[0]
            raise DataContractViolation(
                f"Contrato violado: '{col}' contiene valor fuera de rango físico [{low}, {high}]: {bad_val}"
            )

    if not set(subset["Orientacion"].astype(int).unique()).issubset(VALID_ORIENTACIONES):
        raise DataContractViolation("Contrato violado: 'Orientacion' fuera del dominio {2, 3, 4, 5}.")

    if not set(subset["Distribucion_Acristalamiento"].astype(int).unique()).issubset(VALID_DISTRIBUCIONES):
        raise DataContractViolation(
            "Contrato violado: 'Distribucion_Acristalamiento' fuera del dominio {0..5}."
        )

    # Chequeo de distribución básica en lotes >= 10 filas (evita datos constantes por sensor congelado)
    if len(subset) >= 10 and subset["Area_Superficie"].nunique() < 2:
        raise DataContractViolation(
            "Contrato violado: distribución degenerada (Area_Superficie constante en lote >= 10 filas)."
        )

    return True
