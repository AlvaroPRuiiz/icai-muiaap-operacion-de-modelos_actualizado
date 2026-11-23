"""S9.4 — Tests que escribe el alumnado.

Cada test empieza en rojo con `pytest.fail`. Sustituye esa línea por el test
real; la entrega se considera completa cuando toda la suite está en verde.
"""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from wine_api.dependencies import get_predictor
from wine_api.export_openapi import render_openapi
from wine_api.predictor import UnavailablePredictor


def test_prediction_returns_503_when_model_is_unavailable(
    client: TestClient, valid_payload: dict
) -> None:
    # TODO S9.4a: sin tocar el código de la API, haz que `get_predictor`
    # devuelva un UnavailablePredictor con `app.dependency_overrides` (llega
    # desde `client.app`). Comprueba status 503 y `error.code`. Limpia el
    # override al terminar para no contaminar otros tests.
    client.app.dependency_overrides[get_predictor] = lambda: UnavailablePredictor()

    try:
        response = client.post("/v1/predictions", json=valid_payload)

        assert response.status_code == 503
        assert response.json()["error"]["code"] == "model_unavailable"
    finally:
        client.app.dependency_overrides.pop(get_predictor, None)


@pytest.mark.parametrize(
    "field,value",
    [
        ("alcohol", 4.99),
        ("alcohol", 20.01),
        ("density", 0.979),
        ("density", 1.011),
        ("volatile_acidity", -0.01),
        ("sulphates", 3.01),
        ("alcohol", None),
        ("alcohol", "mucho"),
        ("alcohol", True),
    ],
)
def test_out_of_contract_values_are_rejected(
    client: TestClient, valid_payload: dict, field: str, value: object
) -> None:
    # TODO S9.4b: convierte este test en `@pytest.mark.parametrize` con al
    # menos cinco casos (justo por debajo y por encima de un rango, None, un
    # texto...). Para cada uno comprueba 422 y que `fields` señala exactamente
    # `features.<campo>`.
    valid_payload["features"][field] = value

    response = client.post("/v1/predictions", json=valid_payload)

    assert response.status_code == 422
    fields = response.json()["error"]["fields"]
    assert [error["field"] for error in fields] == [f"features.{field}"]


def test_range_limits_are_inclusive(client: TestClient, valid_payload: dict) -> None:
    # TODO S9.4c: los límites del contrato son inclusivos. Demuéstralo con los
    # dos extremos de `alcohol` (5 y 20): ambos deben devolver 200.
    for alcohol in (5, 20):
        valid_payload["features"]["alcohol"] = alcohol

        response = client.post("/v1/predictions", json=valid_payload)

        assert response.status_code == 200


def test_openapi_matches_versioned_contract() -> None:
    # TODO S9.4d: genera `contracts/openapi.json` con
    # `uv run python -m wine_api.export_openapi` y versiónalo en Git. Después
    # compara el JSON de `render_openapi()` con el archivo: si alguien cambia el
    # contrato sin querer, este test lo detecta en la revisión.
    contract_path = Path(__file__).resolve().parents[1] / "contracts/openapi.json"

    assert contract_path.read_text(encoding="utf-8") == render_openapi()
