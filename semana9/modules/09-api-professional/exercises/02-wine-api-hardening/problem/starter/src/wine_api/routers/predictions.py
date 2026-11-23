from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Body

from wine_api.dependencies import PredictorDep, RequestIdDep
from wine_api.schemas import (
    VALID_FEATURES_EXAMPLE,
    ErrorResponse,
    Prediction,
    PredictionRequest,
    PredictionResponse,
)

# TODO S9.3a: mueve aquí `prefix="/v1/predictions"` y `tags=["predictions"]`.
# TODO S9.3c: declara a nivel de router `responses=` para 400, 422 y 503 con
# `{"model": ErrorResponse, "description": ...}`. Así el 422 deja de
# documentarse como `HTTPValidationError`, que ya no es lo que devolvemos.
router = APIRouter(
    prefix="/v1/predictions",
    tags=["predictions"],
    responses={
        400: {
            "model": ErrorResponse,
            "description": "JSON mal formado.",
        },
        422: {
            "model": ErrorResponse,
            "description": "Datos fuera del contrato.",
        },
        503: {
            "model": ErrorResponse,
            "description": "Modelo no disponible.",
        },
    },
)


# TODO S9.3e: añade summary, response_description y un docstring útil para
# quien consume la API (campos, rangos, decimales de confidence).
@router.post(
    "",
    summary="Predecir la calidad del vino",
    response_description="Predicción, identificador y fecha de respuesta.",
)
def create_prediction(
    # TODO S9.3f: ofrece en Swagger al menos tres ejemplos de cuerpo (uno válido
    # y dos inválidos). Investiga `Annotated[PredictionRequest, Body(...)]` con
    # `openapi_examples=`; usa VALID_FEATURES_EXAMPLE como base.
    payload: Annotated[
        PredictionRequest,
        Body(
            openapi_examples={
                "valid": {
                    "summary": "Datos válidos",
                    "value": {"features": VALID_FEATURES_EXAMPLE},
                },
                "invalid_range": {
                    "summary": "Alcohol fuera de rango",
                    "value": {
                        "features": {
                            **VALID_FEATURES_EXAMPLE,
                            "alcohol": 30,
                        }
                    },
                },
                "missing_field": {
                    "summary": "Falta la variable pH",
                    "value": {
                        "features": {
                            key: value
                            for key, value in VALID_FEATURES_EXAMPLE.items()
                            if key != "ph"
                        }
                    },
                },
            }
        ),
    ],
    predictor: PredictorDep,
    request_id: RequestIdDep,
) -> PredictionResponse:
    """Predice la banda de calidad a partir de once variables fisicoquímicas.

    Las variables deben respetar los rangos indicados en sus esquemas.
    La confianza se devuelve entre 0 y 1, redondeada a dos decimales.
    """

    output = predictor.predict(payload.features)

    # TODO S9.1e: este dict expone `raw_score` y la confianza sin redondear.
    # Declara `-> PredictionResponse` y construye el modelo; para pasar de la
    # dataclass ModelOutput a Prediction investiga `from_attributes=True`.
    return PredictionResponse(
        prediction=Prediction.model_validate(output, from_attributes=True),
        request_id=request_id,
        served_at=datetime.now(UTC),
    )
