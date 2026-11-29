"""API de segmentación Green Data (pasos 11.2 y 17.1).

Ejecutar desde la raíz del repo:
    uvicorn api.main:app --port 8000
Documentación interactiva: http://localhost:8000/docs
Métricas para Prometheus:  http://localhost:8000/metrics
"""

import csv
import logging
from datetime import datetime, timezone
from typing import Literal

from fastapi import FastAPI, HTTPException, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest
from pydantic import BaseModel, Field, model_validator

from src import config

logger = logging.getLogger(__name__)

# predict_segment() es del MLE (paso 14). La API no repite lógica de modelo:
# solo la llama. Si todavía no existe o falla al importar, /predict responde 503.
# Los tests la reemplazan con monkeypatch.setattr(api.main, "predict_segment", ...).
try:
    from src.predict import predict_segment
except Exception as exc:  # noqa: BLE001 - la API debe arrancar igual
    logger.warning("No se pudo importar src.predict.predict_segment: %s", exc)
    predict_segment = None

app = FastAPI(
    title="Green Data Segmentation API",
    description="Predice el segmento de un país a partir de su consumo de energía, "
    "su energía renovable y su nivel de ingreso. Datos de laboratorio, no oficiales.",
    version="0.2.0",
)

# --- Métricas de Prometheus (decisión D4) ------------------------------------
# prometheus_client agrega el sufijo _total a los contadores.
PREDICTION_COUNT = Counter(
    "green_data_prediction_count",
    "Número de predicciones válidas atendidas por /predict.",
)
SEGMENT_PREDICTIONS = Counter(
    "green_data_segment_predictions",
    "Número de predicciones por segmento.",
    ["segment"],
)

LOG_COLUMNS = [
    "timestamp",
    "energy_consumption",
    "renewable_energy",
    "income_level",
    "segment_id",
    "segment_name",
]

# Los niveles válidos salen de config.INCOME_LEVELS (una sola fuente de verdad).
IncomeLevel = Literal[tuple(config.INCOME_LEVELS)]


class PredictionInput(BaseModel):
    """Entrada de /predict (contrato D2)."""

    energy_consumption: float = Field(..., gt=0, description="Consumo de energía (> 0).")
    renewable_energy: float = Field(
        ..., ge=0, description="Energía renovable (≥ 0 y ≤ energy_consumption)."
    )
    income_level: IncomeLevel = Field(..., description="Nivel de ingreso del World Bank.")

    @model_validator(mode="after")
    def renewable_not_above_consumption(self):
        if self.renewable_energy > self.energy_consumption:
            raise ValueError("renewable_energy no puede ser mayor que energy_consumption.")
        return self

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "energy_consumption": 500,
                    "renewable_energy": 120,
                    "income_level": "Upper middle income",
                }
            ]
        }
    }


class PredictionOutput(BaseModel):
    """Salida de /predict (contrato D2)."""

    segment_id: int
    segment_name: str


def log_prediction(data: PredictionInput, result: PredictionOutput) -> None:
    """Agrega una fila al log de predicciones; crea el archivo con encabezado si no existe."""
    path = config.PREDICTIONS_LOG_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(LOG_COLUMNS)
        writer.writerow(
            [
                datetime.now(timezone.utc).isoformat(timespec="seconds"),
                data.energy_consumption,
                data.renewable_energy,
                data.income_level,
                result.segment_id,
                result.segment_name,
            ]
        )


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/predict", response_model=PredictionOutput)
def predict(data: PredictionInput) -> PredictionOutput:
    # Las entradas inválidas nunca llegan aquí: FastAPI responde 422 antes,
    # así que no cuentan en las métricas ni se registran en el log.
    if predict_segment is None:
        raise HTTPException(
            status_code=503,
            detail="El modelo no está disponible: falta src/predict.py (paso 14 del MLE).",
        )
    try:
        raw = predict_segment(
            data.energy_consumption, data.renewable_energy, data.income_level
        )
    except Exception as exc:  # noqa: BLE001 - p. ej. MLflow caído
        logger.exception("Fallo al predecir")
        raise HTTPException(
            status_code=503,
            detail=f"El modelo no está disponible ({type(exc).__name__}). "
            f"Revisa que MLflow corra en {config.MLFLOW_TRACKING_URI} "
            f"y que exista {config.MODEL_URI}.",
        ) from exc

    result = PredictionOutput(
        segment_id=int(raw["segment_id"]), segment_name=str(raw["segment_name"])
    )

    PREDICTION_COUNT.inc()
    SEGMENT_PREDICTIONS.labels(segment=result.segment_name).inc()
    log_prediction(data, result)
    return result


@app.get("/metrics")
def metrics() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
