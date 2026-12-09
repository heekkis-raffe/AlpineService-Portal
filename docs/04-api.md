# 04 – API-Service

**Verantwortlich:** Okubay Mebrahtom

## 1. Zweck
Der API-Service verbindet das Frontend (Nginx Reverse Proxy) mit der Datenbank. Er nimmt HTTP-Anfragen unter `/api/...` entgegen, prüft Eingaben und Berechtigung, führt die SQL-Abfragen aus und gibt JSON zurück.

Datenfluss:
```
Client ──HTTP :8080──> frontend (Nginx) ──/api/──> api:5000 ──SQL :5432──> db (PostgreSQL)
         (Host-Port)      frontend-net                 backend-net
```

## 2. Service-Steckbrief (gleiche Angaben wie im Netzwerkschema)

| Angabe | Wert |
|---|---|
| Servicename | `api` |
| Technologie | Python 3.12, Flask 3.0, gunicorn 22, psycopg2 2.9 |
| Image | `alpineservice/api:1.0.0` (Basis `python:3.12.8-slim-bookworm`) |
| Port | `5000/tcp`, **nur intern**, nicht am Host veröffentlicht |
| Netze | `frontend-net` (Proxy → API), `backend-net` (API → DB) |
| Volume | keines (zustandslos, Daten liegen in der DB) |
| Variablen | `DB_HOST=db`, `DB_PORT=5432`, `DB_NAME=alpine`, `DB_USER=api_user`, `DB_PASSWORD_FILE=/run/secrets/db_app_password`, `API_KEY_FILE=/run/secrets/api_key`, `LOG_LEVEL` |
| Secrets | `db_app_password` (von Person 5), `api_key` (unter `/run/secrets/`) |
| Healthcheck | `GET /health` (Liveness, ohne DB) alle 15 s, Timeout 3 s, 3 Versuche |
| Readiness | `GET /ready` prüft die DB-Verbindung (200/503) |
| Benutzer im Container | `appuser` (Non-Root) |
| Limits | 0.5 CPU, 256 MB RAM (Begründung siehe `compose-api-snippet.yaml`) |

## 3. Endpunkte

| Methode | Pfad | API-Key nötig | Body (JSON) | Erfolg | Fehler |
|---|---|---|---|---|---|
| GET | `/health` | nein | – | 200 `{"status":"ok","version":"1.0.0"}` | – |
| GET | `/ready` | nein | – | 200 `{"status":"ready","database":"up"}` | 503 |
| GET | `/api/items` | nein | – | 200 Liste | 503 |
| GET | `/api/items/<id>` | nein | – | 200 Item | 404, 503 |
| POST | `/api/items` | **ja** | `{"name":"…","description":"…"}` | 201 neues Item | 400, 401, 413, 503 |
| PUT | `/api/items/<id>` | **ja** | `{"name":"…"}` und/oder `{"description":"…"}` | 200 Item | 400, 401, 404, 503 |
| DELETE | `/api/items/<id>` | **ja** | – | 204 | 401, 404, 503 |

Beispiel:
```bash
curl -X POST http://localhost:8080/api/items \
  -H "X-API-Key: $(cat secrets/api_key.txt)" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Webhosting","description":"Paket S"}'
```
Antwort (201):
```json
{"id": 1, "name": "Webhosting", "description": "Paket S", "created_at": "2026-12-07T08:00:49+00:00"}
```

## 4. Authentifizierung und Berechtigungen

Die API schützt sich auf **zwei Ebenen**:

| Ebene | Wer meldet sich an? | Wie | Wirkung |
|---|---|---|---|
| Client → API | Benutzer/Frontend | Header `X-API-Key`, Schlüssel aus Docker Secret `api_key` | Lesen ist offen, **Schreiben (POST/PUT/DELETE) nur mit gültigem Schlüssel**, sonst 401 |
| API → Datenbank | API-Service | DB-Benutzer `api_user` + Passwort aus Docker Secrets | `api_user` hat nur `SELECT, INSERT, UPDATE, DELETE` auf `items` (Least Privilege, mit Person 5 abgestimmt) |

- Der Schlüssel wird mit `hmac.compare_digest()` verglichen. Das ist ein Vergleich in konstanter Zeit und schützt vor Timing-Angriffen.
- Abgelehnte Zugriffe werden mit Methode, Pfad und IP geloggt.
- Ist kein `API_KEY` gesetzt, schreibt die API beim Start eine Warnung ins Log.

Schlüssel erzeugen (einmalig, nicht ins Git):
```bash
mkdir -p secrets && openssl rand -hex 32 > secrets/api_key.txt
```

## 5. Datenbankverbindung
- Verbindung über den **Servicenamen `db`** (Docker-DNS im `backend-net`), nicht über `localhost` oder eine IP.
- Zugangsdaten werden **nicht im Code** gespeichert. `read_secret()` liest zuerst die Secret-Datei (`DB_PASSWORD_FILE=/run/secrets/db_app_password`), sonst die Umgebungsvariable.
- Die API verbindet sich als **`api_user`**, nie als `postgres`. Die Vorgaben stammen von Person 5 (Tamara): Host `db`, Port `5432`, DB `alpine`, Image `postgres:17.12-alpine`.
- Pro Anfrage wird eine Verbindung geöffnet und **immer** wieder geschlossen (`db_cursor()`): Commit bei Erfolg, Rollback bei Fehler. Ein Timeout von 3 s verhindert hängende Anfragen.

Erwartete Tabelle (Init-Skript von Person 5):
```sql
CREATE TABLE items (
  id          SERIAL PRIMARY KEY,
  name        VARCHAR(100) NOT NULL,
  description TEXT,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
GRANT SELECT, INSERT, UPDATE, DELETE ON items TO api_user;
GRANT USAGE, SELECT ON SEQUENCE items_id_seq TO api_user;
```

## 6. Fehlerbehandlung

| Code | Wann | Umsetzung |
|---|---|---|
| 400 Bad Request | kein JSON, `name` fehlt/leer/über 100 Zeichen, falscher Datentyp, PUT ohne Felder | `validate_item()` |
| 401 Unauthorized | POST/PUT/DELETE ohne oder mit falschem `X-API-Key` | `require_api_key()` |
| 404 Not Found | ID existiert nicht, unbekannter Pfad | `row is None` / `rowcount == 0` |
| 405 Method Not Allowed | falsche Methode auf einem Pfad | Error-Handler |
| 413 Payload Too Large | Body grösser als 16 KB | `MAX_CONTENT_LENGTH` |
| 503 Service Unavailable | Datenbank nicht erreichbar | globaler Handler für `psycopg2.OperationalError` |
| 500 Internal Server Error | unerwarteter Fehler | wird geloggt, **keine** internen Details nach aussen |

Alle Fehler haben dasselbe Format: `{"error": "…", "status": 400}`.

**Warum zwei Checks (`/health` und `/ready`)?**
- `/health` (Liveness) zeigt nur, ob der **API-Prozess** lebt, und fragt die DB bewusst **nicht** ab. Er wird vom Docker-HEALTHCHECK verwendet.
- `/ready` (Readiness) prüft die **Datenbankverbindung** und antwortet mit 200 oder 503.

Wäre die API bei einem DB-Ausfall `unhealthy`, würde Docker sie unnötig neu starten, obwohl der Fehler in der DB liegt. Ausserdem würde ein DB-Check im Healthcheck bei fehlender DB länger dauern als das Timeout (siehe Störung S-API-01).

**Störung S-API-01 (beim eigenen Test gefunden und behoben):**

| Feld | Inhalt |
|---|---|
| Symptom | Container `api-test` nach 1 Minute `(unhealthy)`, obwohl der Prozess lief und `whoami` = `appuser` |
| Ursache | `/health` versuchte bei jedem Check eine DB-Verbindung zu `db`. Ohne DB dauerten Namensauflösung und Verbindungsversuch länger als das Healthcheck-Timeout (2–3 s). |
| Analyse | `docker ps` zeigte unhealthy, `docker inspect --format '{{json .State.Health}}' api-test` zeigte Timeouts |
| Korrektur | `/health` prüft nur noch den Prozess; neuer Endpunkt `/ready` für den DB-Status |
| Retest | Image neu gebaut, `docker ps` zeigt `(healthy)`, `/ready` ohne DB → 503, pytest grün |

## 7. Umgesetzte Sicherheitsmassnahmen

| Nr | Risiko | Massnahme | Prüfung |
|---|---|---|---|
| S1 | Ausbruch/Rechte im Container | Non-Root `appuser` | `docker compose exec api whoami` → `appuser` |
| S2 | Manipuliertes oder wechselndes Image | offizielles Image, fest versioniert `python:3.12.8-slim-bookworm`, Pakete mit fixer Version | Dockerfile, `requirements.txt` |
| S3 | Grosse Angriffsfläche | slim-Image, nur 3 Python-Pakete, `--no-cache-dir`, `.dockerignore` | `docker image ls` (Grösse) |
| S4 | Passwörter im Code/Git | Docker Secrets, `read_secret()`, `secrets/` in `.gitignore` | `git grep -i password` → nichts |
| S5 | Unbefugtes Ändern/Löschen | API-Key für POST/PUT/DELETE | Test A8 → 401 |
| S6 | Direkter Zugriff auf API | kein `ports:`, nur über Proxy | Test A11 |
| S7 | SQL-Injection | nur parametrisierte Abfragen (`%s`) | Code-Review `app.py` |
| S8 | Überlastung durch grosse Anfragen | max. 16 KB Body, CPU/RAM-Limits | Test → 413, `docker stats` |
| S9 | Informationsleck bei Fehlern | einheitliche Fehlermeldungen ohne Stacktrace, `X-Content-Type-Options: nosniff` | Test 500/404 |
| S10 | Änderungen am Dateisystem | `read_only: true`, `cap_drop: ALL`, `no-new-privileges` (compose) | `docker inspect api` |

## 8. Build, Tag und Start
```bash
docker compose build api                       # baut alpineservice/api:1.0.0
docker image ls alpineservice/api              # Tag prüfen
docker compose up -d api                       # starten (db muss healthy sein)
docker compose ps api                          # Status: running (healthy)
```
Neue Version: `APP_VERSION` in compose und den Image-Tag erhöhen (z. B. `1.0.1`), neu bauen und `docker compose up -d api` ausführen. `/health` zeigt danach die neue Version im Feld `version`.

## 9. Logging
gunicorn-Access-Log und App-Log gehen nach stdout:
```bash
docker compose logs -f api
```
Geloggt werden: jede Anfrage (Access-Log), erstellte/geänderte/gelöschte Items, abgelehnte Zugriffe (401) und DB-Verbindungsfehler.

## 10. Tests

**Automatisch (pytest, 17 Tests):**
```bash
pip install pytest flask psycopg2-binary
pytest -v tests/test_api.py | tee evidence/api/pytest.txt
```
Ohne DB werden Validierung, 401, 413, 404, Header und 503 geprüft (15 Tests). Mit `TEST_WITH_DB=1` und den DB-Variablen läuft zusätzlich der komplette CRUD-Ablauf.

**Im laufenden System (über den Proxy):**
```bash
./tests/api-tests.sh http://localhost:8080 | tee evidence/api/api-tests.txt
```

| Nr | Test | Erwartung | Ergebnis | Nachweis |
|---|---|---|---|---|
| A1 | `GET /health` und `GET /ready` | beide 200 | ✅ 200 / 200 | evidence/api/A3-A8-crud-mit-db.png |
| A2 | `GET /api/items` | 200, Liste | ✅ 200 | evidence/api/A3-A8-crud-mit-db.png |
| A3 | `POST` gültiges Item mit Key | 201 + id | ✅ 201, id=1 | evidence/api/A3-A8-crud-mit-db.png |
| A4 | `GET /api/items/1` | 200 | ☐ im Gesamttest | |
| A5 | `PUT` Item mit Key | 200, geändert | ✅ 200, „Paket S“ → „Paket M“ | evidence/api/A3-A8-crud-mit-db.png |
| A6 | `POST` ohne name / kein JSON | 400 | ✅ (pytest) | evidence/api/pytest.txt |
| A7 | unbekannte ID (GET/DELETE) | 404 | ✅ 404 nach dem Löschen | evidence/api/A3-A8-crud-mit-db.png |
| A8 | `DELETE` ohne API-Key | 401 | ✅ 401; mit Key 204 | evidence/api/A3-A8-crud-mit-db.png |
| A9 | DB stoppen, dann `GET /api/items` und `/health`; DB starten, `/ready` | 503 / 200, API bleibt healthy, danach wieder up | ✅ 503, 200, healthy, up | evidence/api/A9-db-ausfall.png |
| A10 | `docker exec api-test whoami` + `docker ps` | `appuser`, healthy | ✅ appuser, (healthy) | evidence/api/A10-healthcheck-healthy.png |
| A11 | `curl http://localhost:5000/health` vom Host (mit compose, ohne `ports:`) | Verbindung abgelehnt | ☐ im Gesamttest | |
| A12 | `pytest -v tests/test_api.py` | alle bestanden | ✅ 15 passed, 2 skipped (ohne DB) | evidence/api/pytest.txt |

**Testumgebung (08.12.2026):** Windows 11, Docker Desktop 29.9.3, Image `alpineservice/api:1.0.0`, eigenes Testnetz `api-testnet` mit Test-Datenbank `postgres:16-alpine` (Tabelle und `api_user` wie in Abschnitt 5). Die Test-DB dient nur dem Einzeltest. Die produktive DB liefert Person 5. A4 und A11 folgen im Gesamttest mit compose und Reverse Proxy.

Diese Zeilen trage ich auch in `docs/testkonzept.md` (Person 6) ein.

## 11. Troubleshooting API (Input für Person 7)

| Symptom | Mögliche Ursache | Prüfen / Lösung |
|---|---|---|
| 503 bei allen `/api`-Anfragen | DB gestoppt, falscher `DB_HOST`, API nicht im `backend-net` | `docker compose ps db`, `docker compose logs api`, `docker network inspect backend-net` |
| 502 Bad Gateway vom Proxy | API-Container läuft nicht oder falscher Upstream in Nginx | `docker compose ps api`, Nginx-Config `proxy_pass http://api:5000` |
| 401 obwohl Key gesendet | falscher Schlüssel, Leerzeichen/Zeilenumbruch in der Datei | `cat -A secrets/api_key.txt`, Header-Name `X-API-Key` |
| 500 bei POST | Tabelle `items` fehlt oder `api_user` hat keine Rechte | `docker compose exec db psql -U … -c '\dp items'` |
| API `unhealthy` | gunicorn startet nicht (Fehler im Code/Paket) oder Healthcheck zu langsam (siehe S-API-01) | `docker compose logs api`, `docker inspect --format '{{json .State.Health}}' <container>` |

## 12. Fragen für das Fachgespräch (selbst üben)
- Warum `db` statt `localhost` als Host? (Jeder Container hat eigenes `localhost`; Docker-DNS löst Servicenamen im gleichen Netz auf.)
- Warum ist die API in zwei Netzen? (Proxy erreicht sie über `frontend-net`, die DB nur über `backend-net`. Der Proxy kann so die DB nicht direkt erreichen.)
- Was ist der Unterschied zwischen 401 und 503?
- Was ist der Unterschied zwischen `/health` und `/ready`? (Liveness vs. Readiness, siehe Abschnitt 6.)
- Warum gunicorn statt `flask run`? (Flask-Dev-Server ist nicht für Produktion gedacht, gunicorn hat mehrere Worker.)
- Was passiert bei `docker compose stop db` genau, und wie erkennt man es im Log?
