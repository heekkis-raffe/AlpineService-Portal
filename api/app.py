"""AlpineService Portal - API-Service (Okubay Mebrahtom)

Endpunkte:
  GET    /api/items          alle Einträge abrufen
  GET    /api/items/<id>     einen Eintrag abrufen
  POST   /api/items          neuen Eintrag speichern
  PUT    /api/items/<id>     Eintrag aktualisieren
  DELETE /api/items/<id>     Eintrag löschen
  GET    /health             Liveness: API-Prozess lebt (ohne DB, für Docker-Healthcheck)
  GET    /ready              Readiness: Datenbank erreichbar? (200 oder 503)

Fehlercodes: 400 Bad Request, 401 Unauthorized, 404 Not Found, 413 Payload Too Large,
             503 Service Unavailable (DB-Problem)
Authentifizierung: schreibende Anfragen (POST/PUT/DELETE) brauchen den Header X-API-Key.
Zugangsdaten kommen nur aus Umgebungsvariablen oder Docker Secrets - nie hartcodiert.
"""
import hmac
import logging
import os
from contextlib import contextmanager

import psycopg2
import psycopg2.extras
from flask import Flask, jsonify, request

# ---------- Logging (geht nach stdout -> sichtbar mit "docker logs api") ----------
logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("api")

APP_VERSION = os.environ.get("APP_VERSION", "1.0.0")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  # max. 16 KB pro Anfrage (Schutz vor grossen Bodies)
app.json.sort_keys = False


# ---------- Konfiguration ----------
def read_secret(name):
    """Liest zuerst <NAME>_FILE (Docker Secret), sonst die Umgebungsvariable <NAME>."""
    file_path = os.environ.get(f"{name}_FILE")
    if file_path and os.path.exists(file_path):
        with open(file_path, encoding="utf-8") as f:
            return f.read().strip()
    return os.environ.get(name)


DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "db"),          # Servicename aus compose.yaml
    "port": int(os.environ.get("DB_PORT", "5432")),
    "dbname": os.environ.get("DB_NAME", "alpine"),
    "user": read_secret("DB_USER"),
    "password": read_secret("DB_PASSWORD"),
    "connect_timeout": 3,
}

# API-Schlüssel für schreibende Zugriffe (Docker Secret api_key)
API_KEY = read_secret("API_KEY")
if not API_KEY:
    log.warning("Kein API_KEY gesetzt: schreibende Endpunkte sind NICHT geschützt")


@contextmanager
def db_cursor(dict_rows=False):
    """Öffnet Verbindung + Cursor, committet bei Erfolg und schliesst die Verbindung immer."""
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        factory = psycopg2.extras.RealDictCursor if dict_rows else None
        with conn:  # commit bei Erfolg, rollback bei Fehler
            with conn.cursor(cursor_factory=factory) as cur:
                yield cur
    finally:
        conn.close()


# ---------- Hilfsfunktionen ----------
def error(status, message):
    return jsonify({"error": message, "status": status}), status


def validate_item(data, partial=False):
    """Gibt eine Fehlermeldung zurück oder None, wenn die Eingabe gültig ist."""
    if not isinstance(data, dict):
        return "Body muss JSON sein"
    if not partial and not data.get("name"):
        return "Feld 'name' fehlt"
    if "name" in data and (not isinstance(data["name"], str) or not data["name"].strip()):
        return "Feld 'name' muss ein nicht-leerer Text sein"
    if "name" in data and len(data["name"]) > 100:
        return "Feld 'name' darf max. 100 Zeichen haben"
    if "description" in data and data["description"] is not None and not isinstance(data["description"], str):
        return "Feld 'description' muss Text sein"
    if partial and not ({"name", "description"} & data.keys()):
        return "Mindestens 'name' oder 'description' angeben"
    return None


def serialize(row):
    """Datum als ISO-8601 ausgeben (z. B. 2026-12-07T08:00:00+00:00)."""
    if row and row.get("created_at") is not None:
        row = dict(row)
        row["created_at"] = row["created_at"].isoformat()
    return row


# ---------- Authentifizierung + Sicherheits-Header ----------
@app.before_request
def require_api_key():
    if request.method in ("POST", "PUT", "DELETE") and API_KEY:
        given = request.headers.get("X-API-Key", "")
        # compare_digest: Vergleich in konstanter Zeit (Schutz vor Timing-Angriffen)
        if not hmac.compare_digest(given.encode(), API_KEY.encode()):
            log.warning("Abgelehnt (401): %s %s von %s", request.method, request.path,
                        request.headers.get("X-Real-IP", request.remote_addr))
            return error(401, "Ungültiger oder fehlender API-Schlüssel")
    return None


@app.after_request
def security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Cache-Control"] = "no-store"
    return resp


# ---------- Globale Fehlerbehandlung ----------
@app.errorhandler(psycopg2.OperationalError)
def db_unavailable(e):
    log.error("Datenbank nicht erreichbar: %s", str(e).strip())
    return error(503, "Datenbank nicht erreichbar")


@app.errorhandler(404)
def not_found(e):
    return error(404, "Ressource nicht gefunden")


@app.errorhandler(405)
def method_not_allowed(e):
    return error(405, "Methode nicht erlaubt")


@app.errorhandler(413)
def too_large(e):
    return error(413, "Anfrage zu gross (max. 16 KB)")


@app.errorhandler(500)
def internal(e):
    log.exception("Interner Fehler")
    return error(500, "Interner Serverfehler")


# ---------- Healthcheck ----------
@app.get("/health")
def health():
    """Liveness-Check für den Docker-HEALTHCHECK.
    Prüft bewusst NICHT die Datenbank: Ist die DB weg, soll Docker die API
    nicht als "unhealthy" markieren oder neu starten - der Fehler liegt dann in der DB.
    Antwortet dadurch immer sofort (kein Warten auf DNS/DB-Timeout)."""
    return jsonify({"status": "ok", "version": APP_VERSION}), 200


@app.get("/ready")
def ready():
    """Readiness-Check: Ist die Datenbank erreichbar? 200 = ja, 503 = nein."""
    with db_cursor() as cur:  # OperationalError -> globaler Handler -> 503
        cur.execute("SELECT 1")
    return jsonify({"status": "ready", "database": "up"}), 200


# ---------- CRUD-Endpunkte ----------
@app.get("/api/items")
def list_items():
    with db_cursor(dict_rows=True) as cur:
        cur.execute("SELECT id, name, description, created_at FROM items ORDER BY id")
        return jsonify([serialize(r) for r in cur.fetchall()]), 200


@app.get("/api/items/<int:item_id>")
def get_item(item_id):
    with db_cursor(dict_rows=True) as cur:
        cur.execute("SELECT id, name, description, created_at FROM items WHERE id = %s", (item_id,))
        row = cur.fetchone()
    if row is None:
        return error(404, f"Item {item_id} nicht gefunden")
    return jsonify(serialize(row)), 200


@app.post("/api/items")
def create_item():
    data = request.get_json(silent=True)
    msg = validate_item(data)
    if msg:
        return error(400, msg)
    with db_cursor(dict_rows=True) as cur:
        cur.execute(
            "INSERT INTO items (name, description) VALUES (%s, %s) "
            "RETURNING id, name, description, created_at",
            (data["name"].strip(), data.get("description")),
        )
        row = cur.fetchone()
    log.info("Item erstellt: id=%s", row["id"])
    return jsonify(serialize(row)), 201


@app.put("/api/items/<int:item_id>")
def update_item(item_id):
    data = request.get_json(silent=True)
    msg = validate_item(data, partial=True)
    if msg:
        return error(400, msg)
    with db_cursor(dict_rows=True) as cur:
        cur.execute(
            "UPDATE items SET name = COALESCE(%s, name), description = COALESCE(%s, description) "
            "WHERE id = %s RETURNING id, name, description, created_at",
            (data.get("name", "").strip() or None, data.get("description"), item_id),
        )
        row = cur.fetchone()
    if row is None:
        return error(404, f"Item {item_id} nicht gefunden")
    log.info("Item aktualisiert: id=%s", item_id)
    return jsonify(serialize(row)), 200


@app.delete("/api/items/<int:item_id>")
def delete_item(item_id):
    with db_cursor() as cur:
        cur.execute("DELETE FROM items WHERE id = %s", (item_id,))
        deleted = cur.rowcount
    if deleted == 0:
        return error(404, f"Item {item_id} nicht gefunden")
    log.info("Item gelöscht: id=%s", item_id)
    return "", 204


if __name__ == "__main__":
    # Nur für lokale Tests. Im Container läuft gunicorn (siehe Dockerfile).
    app.run(host="0.0.0.0", port=5000)
