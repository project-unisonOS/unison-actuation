import pytest
from fastapi.testclient import TestClient

from unison_actuation.app import app


def test_actuate_requires_token(monkeypatch):
    monkeypatch.setenv("UNISON_PRINCIPAL_BINDING_TEST_BYPASS", "false")
    client = TestClient(app)
    envelope = {
        "person_id": "p1",
        "target": {"device_id": "d1", "device_class": "light"},
        "intent": {"name": "turn_on", "parameters": {}},
        "risk_level": "low",
    }
    resp = client.post("/actuate", json=envelope)
    assert resp.status_code == 401
    # The removed node-global static token must not authenticate a principal.
    resp2 = client.post("/actuate", json=envelope, headers={"Authorization": "Bearer secret-token"})
    assert resp2.status_code == 403


def test_sensitive_action_fails_closed_without_consent(monkeypatch):
    monkeypatch.setenv("UNISON_PRINCIPAL_BINDING_TEST_BYPASS", "true")
    client = TestClient(app)
    response = client.post(
        "/actuate",
        json={
            "person_id": "p1",
            "target": {"device_id": "d1", "device_class": "door"},
            "intent": {"name": "unlock", "parameters": {}},
            "risk_level": "high",
        },
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Active consent is required for this action"
