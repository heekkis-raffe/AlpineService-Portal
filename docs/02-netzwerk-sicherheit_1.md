# 02 – Netzwerk & Sicherheit

**Projekt:** AlpineService Portal (LB3 Modul 169)
**Rolle:** Person 2 – Netzwerk & Sicherheit
**Verantwortlich:** Martin Ujj
**Branch:** `feature/person-2-network-security`
**Bewertungskriterien:** 1 – Architektur und Netzwerkschema (12 P), 3 – Sicherheitskonzept und Umsetzung (15 P)

---

## 1. Zweck dieses Dokuments

Dieses Dokument beschreibt die Netzwerkarchitektur und das Sicherheitskonzept des AlpineService Portals.
Es definiert Servicenamen, Ports, Netze und Sicherheitsmassnahmen, die für alle Services gelten, und
dokumentiert die Sicherheitstests. Die Angaben sind mit Netzwerkschema, README und `compose.yaml` abgestimmt.

---

## 2. Netzwerkarchitektur

### 2.1 Services, Ports und Netze

| Service | Servicename (DNS) | Netz(e) | Port im Container | Am Host veröffentlicht | Basis-Image |
|---|---|---|---|---|---|
| Frontend / Reverse Proxy | `frontend` | `frontend-net` | 8080 | **Ja:** `80 → 8080` | `nginxinc/nginx-unprivileged:1.27-alpine` |
| API-Service (Python/Flask) | `api` | `frontend-net`, `backend-net` | 5000 | Nein | `python:3.12.8-slim-bookworm` |
| Datenbank | `db` | `backend-net` | 5432 | Nein | `postgres:17.12-alpine` |
| Monitoring (optional) | `monitoring` | intern | – | Nein (höchstens an `127.0.0.1` gebunden) | offizielles Image, fixer Tag |

Der einzige am Host veröffentlichte Port ist der Einstiegspunkt des Reverse Proxy (Port 80).
API und Datenbank haben keine `ports:`-Angabe in der `compose.yaml` und sind nur intern erreichbar.

### 2.2 Netze

| Netz | Typ | Zweck | Mitglieder |
|---|---|---|---|
| `frontend-net` | bridge | Verbindung Proxy ↔ API | `frontend`, `api` |
| `backend-net` | bridge, `internal: true` | Verbindung API ↔ Datenbank, kein Zugang nach aussen | `api`, `db` |

Der Proxy kann die Datenbank **nicht** erreichen, weil er nicht im `backend-net` ist.
Die Datenbank hat **keinen** Internetzugang, weil `backend-net` intern ist.

### 2.3 Datenfluss und Schnittstellen

```
Client (Browser)
   │  HTTP :80  (Host-IP)
   ▼
frontend  (Nginx, Container-Port 8080)      ── frontend-net
   │  /api/*  →  http://api:5000/
   ▼
api       (API-Service, Port 5000)          ── frontend-net + backend-net
   │  postgresql://db:5432/alpine
   ▼
db        (PostgreSQL, Port 5432)           ── backend-net (internal)
   │
   ▼
Volume db_data  →  /var/lib/postgresql/data
```

| Von | Nach | Protokoll / Port | Adresse (Servicename) |
|---|---|---|---|
| Client | frontend | HTTP / 80 (Host) | `http://192.168.217.100/` |
| frontend | api | HTTP / 5000 | `http://api:5000` |
| api | db | PostgreSQL / 5432 | `db:5432` |

### 2.4 Volumes und Abhängigkeiten

| Volume | Service | Pfad im Container | Zweck |
|---|---|---|---|
| `db_data` | `db` | `/var/lib/postgresql/data` | persistente Anwendungsdaten |
| `./database/init` (Bind-Mount, read-only) | `db` | `/docker-entrypoint-initdb.d` | Initialisierungsskripte (Benutzer, Tabelle, Rechte) |

Startreihenfolge über `depends_on` mit `condition: service_healthy`:
`db` → `api` → `frontend`

### 2.5 Netzwerk- und Sicherheitsteil der `compose.yaml`

Netzwerk- und Sicherheitseinstellungen aller Services in der `compose.yaml`:

```yaml
services:
  frontend:
    build: ./frontend
    image: alpineservice-frontend:1.0.0
    restart: unless-stopped
    ports:
      - "80:8080"            # einziger am Host veröffentlichter Port
    networks:
      - frontend-net
    depends_on:
      api:
        condition: service_healthy
    read_only: true
    tmpfs:
      - /tmp
      - /var/cache/nginx
    cap_drop: [ALL]
    security_opt:
      - no-new-privileges:true

  api:
    build: ./api
    image: alpineservice-api:1.0.0
    restart: unless-stopped
    # keine ports: API nur intern über frontend-net erreichbar
    environment:
      DB_HOST: db
      DB_PORT: "5432"
      DB_NAME: alpine
      DB_USER: api_user
      DB_PASSWORD_FILE: /run/secrets/db_app_password
      API_KEY_FILE: /run/secrets/api_key
    secrets:
      - db_app_password
      - api_key
    networks:
      - frontend-net
      - backend-net
    depends_on:
      db:
        condition: service_healthy
    read_only: true
    tmpfs:
      - /tmp
    cap_drop: [ALL]
    security_opt:
      - no-new-privileges:true

  db:
    image: postgres:17.12-alpine
    user: postgres
    restart: unless-stopped
    # keine ports: Datenbank nur intern über backend-net erreichbar
    environment:
      POSTGRES_DB: alpine
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets:
      - db_password
      - db_app_password
    volumes:
      - db_data:/var/lib/postgresql/data
      - ./database/init:/docker-entrypoint-initdb.d:ro
    networks:
      - backend-net
    tmpfs:
      - /var/run/postgresql
    cap_drop: [ALL]
    security_opt:
      - no-new-privileges:true
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d alpine"]
      interval: 10s
      timeout: 5s
      retries: 5

networks:
  frontend-net:
    driver: bridge
  backend-net:
    driver: bridge
    internal: true           # kein Zugang nach aussen

volumes:
  db_data:

secrets:
  db_password:
    file: ./secrets/db_password.txt
  db_app_password:
    file: ./secrets/db_app_password.txt
  api_key:
    file: ./secrets/api_key.txt
```

Ressourcenlimits und weitere Healthchecks sind in der Dokumentation zu Monitoring (07) beschrieben, Build und Images in der Dokumentation zu Deployment (06).

---

## 3. Netzwerkschema

Die Schemas liegen als `docs/netzwerk-schema.png` und `docs/netzwerk-schema.pdf` im Repository.

### 3.1 Logische Sicht

Die logische Sicht zeigt Services, Netze (`frontend-net`, `backend-net`), Datenflüsse, Ports (intern/extern),
Servicenamen (`frontend`, `api`, `db`), Volume `db_data` und Abhängigkeiten (siehe Kapitel 2).

### 3.2 Physische Sicht

| Element | Beschreibung |
|---|---|
| Client | Physischer PC/Laptop mit Browser, auf dem VMware läuft |
| Host | VMware-VM `tamara-trajkova-VMware-Virtual-Platform` – Ubuntu 26.04.1 LTS (Kernel 7.0.0-48-generic, x86_64) |
| Container-Laufzeit | Docker Engine 29.1.3, Docker Compose 2.40.3 |
| Netzwerkanschluss | Adapter `ens33` (VMware-Netzwerk), IP `192.168.217.100/24` (statisch), Gateway und DNS `192.168.217.2` (VMware-NAT) |
| Docker-Bridge | `docker0` mit `172.17.0.1/16`; die Compose-Netze `frontend-net` und `backend-net` erhalten eigene interne Subnetze |
| Realer Zugriffspunkt | `http://192.168.217.100:80/` (bzw. `http://localhost/` direkt am Host) |
| Nicht erreichbar von aussen | API (5000), Datenbank (5432) |

---

## 4. Sicherheitskonzept

### 4.1 Risikoanalyse und Massnahmen

| Nr. | Risiko | Auswirkung | Massnahme | Prüfbar durch |
|---|---|---|---|---|
| R1 | Datenbank oder API direkt aus dem Netz erreichbar | Datendiebstahl, Umgehung der API | Nur Port 80 veröffentlicht; API und DB ohne `ports:` | Test T1, T2 |
| R2 | Kompromittierter Proxy greift direkt auf die DB zu | Datenzugriff ohne Authentifizierung | Netztrennung: DB nur im `backend-net`, Proxy nur im `frontend-net` | Test T3 |
| R3 | Datenbank baut Verbindungen ins Internet auf | Datenabfluss | `backend-net` mit `internal: true` | Test T4 |
| R4 | Passwörter im Git-Repository | Zugangsdaten öffentlich | Passwörter und API-Key als Docker Secrets aus `secrets/` (in `.gitignore`); `.env` enthält nur nicht-geheime Werte | Test T5 |
| R5 | Container läuft als root | Bei Ausbruch volle Rechte | Non-Root-Betrieb in allen Services | Test T6 |
| R6 | Manipulierte oder veraltete Images | Schadcode, bekannte Lücken | Nur offizielle Images, fixe Versions-Tags (kein `latest`), Image-Scan | Test T7 |
| R7 | Rechteausweitung im Container | Angreifer erhält mehr Rechte | `cap_drop: [ALL]`, `no-new-privileges:true` | Test T8 |
| R8 | Manipulation von Dateien im Container | Persistente Hintertür | `read_only: true` mit `tmpfs` nur für nötige Pfade | Test T9 |
| R9 | Informationspreisgabe durch den Webserver | Angreifer kennt Versionen | `server_tokens off;` und Security-Header in Nginx | Test T10 |
| R10 | Zu weitreichende DB-Rechte der API | Löschen/Ändern aller Daten | Eigener DB-Benutzer für die API mit minimalen Rechten | Test T11 |

### 4.2 Grundlegende Massnahmen

1. **Sichere Secrets:** Passwörter und API-Key als Docker Secrets unter `/run/secrets/`, nicht als Umgebungsvariablen und nicht im Repository.
2. **Minimale Ports:** Nur `80` am Host veröffentlicht.
3. **Netztrennung:** `frontend-net` und `backend-net` (internal).
4. **Non-Root-Betrieb:** Kein Service läuft als root.
5. **Vertrauenswürdige Images:** Offizielle Images mit fixem Tag, Scan auf Schwachstellen.

### 4.3 Zusätzliche Massnahmen

6. **Capabilities entfernt:** `cap_drop: [ALL]`
7. **Keine Rechteausweitung:** `security_opt: no-new-privileges:true`
8. **Schreibgeschütztes Dateisystem:** `read_only: true` (Proxy, API)
9. **Webserver-Härtung:** `server_tokens off;`, Header `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`
10. **Least Privilege in der Datenbank:** API verbindet sich mit eigenem Benutzer, nicht mit dem Admin-Benutzer
11. **Produktionsserver statt Entwicklungsserver:** Die API läuft mit Gunicorn statt mit dem Flask-Entwicklungsserver, der Debug-Modus ist deaktiviert
12. **Schutz der API:** Schreibende Anfragen (POST, PUT, DELETE) erfordern den Header `X-API-Key` (Vergleich in konstanter Zeit), Eingaben werden validiert, Anfragen sind auf 16 KB begrenzt, SQL-Abfragen sind parametrisiert (Schutz vor SQL-Injection)

### 4.4 Umsetzung pro Service

| Service | Sicherheitsmassnahmen |
|---|---|
| Frontend / Reverse Proxy | Image `nginx-unprivileged` (Non-Root), lauscht auf 8080, `server_tokens off;`, Security-Header, Weiterleitung `/api/` → `http://api:5000/` |
| API | Flask mit Gunicorn, Image `python:3.12.8-slim-bookworm`, lauscht auf `0.0.0.0:5000`, Non-Root-User `appuser` (siehe 4.6), Passwort und API-Key aus Docker Secrets, API-Key für schreibende Anfragen, Eingabevalidierung, keine Passwörter im Code |
| Datenbank | Keine Portfreigabe, Passwörter aus Docker Secrets, eigener API-Benutzer `api_user` mit minimalen Rechten (siehe 4.7) |
| Deployment | Fixe Image-Tags, `.env` und `secrets/` nicht im Repository |
| Monitoring | Oberfläche nicht öffentlich veröffentlicht (höchstens `127.0.0.1`) |

### 4.5 Umgang mit Secrets

Passwörter und der API-Key werden als **Docker Secrets** übergeben. Docker stellt sie im Container als Datei unter
`/run/secrets/<name>` bereit. Dadurch erscheinen sie nicht in den Umgebungsvariablen und nicht in `docker inspect`.

| Secret | Datei auf dem Host | Verwendet von |
|---|---|---|
| `db_password` | `secrets/db_password.txt` | `db` (Admin-Benutzer `postgres`, `POSTGRES_PASSWORD_FILE`) |
| `db_app_password` | `secrets/db_app_password.txt` | `db` (Init-Skript `01-user.sh` für `api_user`), `api` (`DB_PASSWORD_FILE`) |
| `api_key` | `secrets/api_key.txt` | `api` (`API_KEY_FILE`) |

Der Ordner `secrets/` ist in der `.gitignore` eingetragen. Die Secret-Dateien werden auf dem Host einmalig erzeugt:

```bash
mkdir -p secrets
openssl rand -base64 24 > secrets/db_password.txt
openssl rand -base64 24 > secrets/db_app_password.txt
openssl rand -hex 32    > secrets/api_key.txt
chmod 644 secrets/*.txt   # lesbar für die Non-Root-Benutzer in den Containern
```

Nicht-geheime Werte (Datenbankname, Benutzernamen) stehen direkt in der `compose.yaml`. Die Vorlage `.env.example` dokumentiert diese Werte:

```env
POSTGRES_DB=alpine
POSTGRES_USER=postgres
DB_USER=api_user
```

Die `.gitignore` enthält:

```
.env
secrets/
backups/
```

### 4.6 Sicherheitsrelevante Teile des API-Dockerfiles

Auszug aus `api/Dockerfile`:

```dockerfile
FROM python:3.12.8-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Abhängigkeiten installieren, bevor auf den Non-Root-User gewechselt wird
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# Non-Root-Betrieb: Systembenutzer ohne Login-Shell und ohne Home
RUN useradd --system --no-create-home --shell /usr/sbin/nologin appuser
USER appuser

EXPOSE 5000
# Gunicorn statt Flask-Entwicklungsserver; Heartbeat-Dateien in /dev/shm (read_only-tauglich)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--worker-tmp-dir", "/dev/shm", "app:app"]
```

Die API liest Zugangsdaten zuerst aus der Secret-Datei (`<NAME>_FILE`) und nur ersatzweise aus einer Umgebungsvariable. Auszug aus `api/app.py`:

```python
def read_secret(name):
    """Liest zuerst <NAME>_FILE (Docker Secret), sonst die Umgebungsvariable <NAME>."""
    file_path = os.environ.get(f"{name}_FILE")
    if file_path and os.path.exists(file_path):
        with open(file_path, encoding="utf-8") as f:
            return f.read().strip()
    return os.environ.get(name)

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "db"),
    "port": int(os.environ.get("DB_PORT", "5432")),
    "dbname": os.environ.get("DB_NAME", "alpine"),
    "user": read_secret("DB_USER"),
    "password": read_secret("DB_PASSWORD"),
    "connect_timeout": 3,
}
```

`PYTHONDONTWRITEBYTECODE=1` und `--worker-tmp-dir /dev/shm` sorgen dafür, dass die API mit `read_only: true` betrieben werden kann.

### 4.7 Sicherheitsmassnahmen der Datenbank

| Bereich | Umsetzung |
|---|---|
| Image | Offizielles Image `postgres:17.12-alpine` mit fixem Tag |
| Erreichbarkeit | Servicename `db`, nur im `backend-net` (internal), keine `ports:`-Freigabe |
| Benutzer | Admin-Benutzer `postgres` nur für Initialisierung, Backup und Restore; die API verwendet den eigenen Benutzer `api_user` |
| Rechte `api_user` | `CONNECT` auf die Datenbank `alpine`, `USAGE` auf das Schema `public`, `SELECT`, `INSERT`, `UPDATE`, `DELETE` auf die Tabelle `items`, `USAGE`/`SELECT` auf die Sequenz `items_id_seq`; kein Superuser, kein `CREATEDB`, kein `CREATEROLE`, nicht Besitzer der Datenbank |
| Passwörter | Docker Secrets: Admin über `POSTGRES_PASSWORD_FILE`; das Init-Skript `01-user.sh` liest das Passwort von `api_user` aus `/run/secrets/db_app_password`, es steht nicht im Skript |
| Authentifizierung | `scram-sha-256` (Standard ab PostgreSQL 14) |
| Container | `user: postgres` (Non-Root, UID 70), `cap_drop: [ALL]`, `no-new-privileges:true` |
| Persistenz | Named Volume `db_data` |
| Backups | Backup-Dateien werden nicht ins Repository übernommen (`backups/` in `.gitignore`) |

---

## 5. Sicherheitstestprotokoll

Die Screenshots liegen in `evidence/sicherheit/`, benannt nach der Test-ID (z. B. `T1_ports.png`).

| ID | Massnahme | Testbefehl | Erwartetes Ergebnis | Tatsächliches Ergebnis | Status | Evidence |
|---|---|---|---|---|---|---|
| T1 | Minimale Ports | `docker compose ps` | Nur `frontend` zeigt `0.0.0.0:80->8080/tcp` | | ☐ | `T1_ports.png` |
| T2 | DB/API von aussen nicht erreichbar | `Test-NetConnection 192.168.217.100 -Port 5432` und `-Port 5000` (bzw. `nc -zv 192.168.217.100 5432`) | Verbindung schlägt fehl | | ☐ | `T2_extern.png` |
| T3 | Netztrennung Proxy ↛ DB | `docker compose exec frontend nc -zv db 5432` | Name nicht auflösbar / Verbindung fehlgeschlagen | | ☐ | `T3_netztrennung.png` |
| T4 | Backend ohne Internet | `docker compose exec db ping -c 2 8.8.8.8` | Netzwerk nicht erreichbar | | ☐ | `T4_internal.png` |
| T5 | Keine Secrets im Git | `git ls-files \| grep -E "^(\.env\|secrets/)"` | Keine Ausgabe: weder `.env` noch `secrets/` im Repo | | ☐ | `T5_secrets.png` |
| T5b | Secrets nicht in Umgebungsvariablen | `docker inspect $(docker compose ps -q api) --format "{{.Config.Env}}"` | Nur `..._FILE`-Pfade, kein Passwort im Klartext | | ☐ | `T5b_inspect.png` |
| T5c | API-Key wirksam | `curl -i -X POST http://192.168.217.100/api/items -H "Content-Type: application/json" -d "{\"name\":\"test\"}"` | `401 Unauthorized` ohne Header `X-API-Key` | | ☐ | `T5c_apikey.png` |
| T6 | Non-Root-Betrieb | `docker compose exec frontend id`, `docker compose exec api id`, `docker compose exec db id` | `uid` ≠ 0 | | ☐ | `T6_nonroot.png` |
| T7 | Vertrauenswürdige Images | `docker compose config --images` und `docker scout quickview python:3.12.8-slim-bookworm` (analog für die anderen Images) | Nur offizielle Images mit Tag, keine kritischen Lücken bzw. dokumentiert | | ☐ | `T7_images.png` |
| T8 | Capabilities / no-new-privileges | `docker compose ps -q \| xargs docker inspect --format "{{.HostConfig.CapDrop}} {{.HostConfig.SecurityOpt}}"` | `[ALL] [no-new-privileges:true]` | | ☐ | `T8_caps.png` |
| T9 | Read-only Dateisystem | `docker compose exec api touch /test` | `Read-only file system` | | ☐ | `T9_readonly.png` |
| T10 | Webserver-Härtung | `curl -I http://192.168.217.100/` | Keine Nginx-Version, Security-Header vorhanden | | ☐ | `T10_header.png` |
| T11 | Least Privilege DB | Als `api_user`: `DROP TABLE items;` und `CREATE TABLE x(id int);` | `must be owner of table items` bzw. `permission denied for schema public` | | ☐ | `T11_dbrechte.png` |

Fehlt `nc` oder `ping` in einem Image, wird der Test aus einem temporären Container im selben Netz durchgeführt, zum Beispiel:
`docker run --rm --network alpineservice-portal_frontend-net busybox nc -zv db 5432`

### 5.1 Fazit der Tests

Durchführung am ___.12.2026. Ergebnis: ___ von 13 Tests bestanden. Abweichungen und Korrekturen mit Retest: ___

---

## 6. Konsistenz mit README

Die Angaben aus Kapitel 2 (Servicenamen, Ports, Netze, Volumes) stimmen mit dem Netzwerkschema und dem
Netzwerk-Abschnitt des README überein.
