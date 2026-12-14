"""Automatische API-Tests (Okubay Mebrahtom) mit pytest.

Ohne Datenbank laufen die Tests für Validierung, Authentifizierung und DB-Ausfall (503).
Mit Datenbank (DB_HOST usw. gesetzt und TEST_WITH_DB=1) laufen zusätzlich die CRUD-Tests.

  pip install pytest flask psycopg2-binary
  API_KEY=test pytest -v tests/test_api.py | tee evidence/api/pytest.txt
"""
import os
import sys

import pytest

os.environ.setdefault("API_KEY", "test")
os.environ.setdefault("DB_HOST", "nicht-vorhanden.invalid")  # erzwingt DB-Ausfall ohne echte DB
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "api"))
import app as api  # noqa: E402

KEY = {"X-API-Key": os.environ["API_KEY"]}
WITH_DB = os.environ.get("TEST_WITH_DB") == "1"


@pytest.fixture
def client():
    return api.app.test_client()


# ---------- ohne Datenbank ----------
def test_health_immer_200(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json["status"] == "ok"


def test_post_ohne_key_401(client):
    assert client.post("/api/items", json={"name": "x"}).status_code == 401


def test_post_falscher_key_401(client):
    assert client.post("/api/items", json={"name": "x"},
                       headers={"X-API-Key": "falsch"}).status_code == 401


def test_delete_ohne_key_401(client):
    assert client.delete("/api/items/1").status_code == 401


@pytest.mark.parametrize("body", [{}, {"name": ""}, {"name": "   "}, {"name": 123}, {"name": "a" * 101}])
def test_post_ungueltig_400(client, body):
    assert client.post("/api/items", json=body, headers=KEY).status_code == 400


def test_post_kein_json_400(client):
    assert client.post("/api/items", data="kaputt", headers=KEY).status_code == 400


def test_put_leer_400(client):
    assert client.put("/api/items/1", json={}, headers=KEY).status_code == 400


def test_zu_gross_413(client):
    big = {"name": "x", "description": "a" * 20000}
    assert client.post("/api/items", json=big, headers=KEY).status_code == 413


def test_unbekannter_pfad_404(client):
    assert client.get("/gibt-es-nicht").status_code == 404


def test_sicherheitsheader(client):
    assert client.get("/health").headers["X-Content-Type-Options"] == "nosniff"


@pytest.mark.skipif(WITH_DB, reason="nur ohne Datenbank")
def test_db_ausfall_503(client):
    assert client.get("/api/items").status_code == 503
    assert client.get("/ready").status_code == 503
    assert client.get("/health").status_code == 200  # API lebt trotzdem


# ---------- mit Datenbank ----------
@pytest.mark.skipif(not WITH_DB, reason="TEST_WITH_DB=1 nicht gesetzt")
def test_ready_mit_db_200(client):
    assert client.get("/ready").status_code == 200


@pytest.mark.skipif(not WITH_DB, reason="TEST_WITH_DB=1 nicht gesetzt")
def test_crud_ablauf(client):
    r = client.post("/api/items", json={"name": "pytest", "description": "a"}, headers=KEY)
    assert r.status_code == 201
    item_id = r.json["id"]

    assert client.get(f"/api/items/{item_id}").json["name"] == "pytest"
    assert client.put(f"/api/items/{item_id}", json={"description": "b"},
                      headers=KEY).json["description"] == "b"
    assert any(i["id"] == item_id for i in client.get("/api/items").json)
    assert client.delete(f"/api/items/{item_id}", headers=KEY).status_code == 204
    assert client.get(f"/api/items/{item_id}").status_code == 404
    assert client.delete(f"/api/items/{item_id}", headers=KEY).status_code == 404
