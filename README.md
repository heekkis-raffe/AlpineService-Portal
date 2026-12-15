# AlpineService Portal

## Projektinformationen
- **Modul:** 169
- **Auftrag:** LB3 - Integriertes Container-Projekt
- **Projekt:** AlpineService Portal
- **Teamgrösse:** 7 Personen

## Projektbeschreibung
Ziel dieses Projekts ist die Entwicklung und Bereitstellung eines containerisierten AlpineService Portals mit Docker.

## Teamorganisation
Die Rollen, Verantwortlichkeiten und Projektplanung sind in [docs/teamorganisation.md](docs/teamorganisation.md) dokumentiert.

## Architektur
Wird ergänzt.

## Netzwerk und Sicherheit
Wird ergänzt.

## Frontend und Reverse Proxy
Wird ergänzt.

## API-Service
Verantwortlich: Okubay Mebrahtom · Details: [docs/04-api.md](docs/04-api.md)

| Zweck | Servicename | Port | Netz | Healthcheck |
|---|---|---|---|---|
| REST-API zwischen Proxy und DB | `api` | 5000 (nur intern) | frontend-net, backend-net | `GET /health` (Liveness), `GET /ready` (DB) |

**Endpunkte:** `GET/POST /api/items`, `GET/PUT/DELETE /api/items/<id>`, `GET /health`, `GET /ready`
Schreibende Anfragen brauchen den Header `X-API-Key` (Secret `secrets/api_key.txt`).

**Fehlercodes:** 400 ungültige Eingabe · 401 kein/falscher API-Key · 404 nicht gefunden · 413 zu gross · 503 Datenbank nicht erreichbar

## Datenbank und Persistenz
## Datenbank & Persistenz (Person 5)

| Angabe | Wert |
|---|---|
| Service | `db` (PostgreSQL 17.12, Image `postgres:17.12-alpine`) |
| Port / Netz | 5432 nur intern, Netz `backend-net`, nicht am Host veröffentlicht |
| Volume | `db_data` |
| Datenbank / Benutzer | `alpine` / `postgres` (Admin), `api_user` (nur SELECT, INSERT, UPDATE, DELETE auf `items`) |
| Secrets | `db_password`, `db_app_password` (Dateien in `secrets/`, nicht im Repo) |
| Healthcheck | `pg_isready -U postgres -d alpine` |

### Installation
Secret-Dateien einmalig anlegen (nie committen):
```bash
mkdir -p secrets
printf 'EinPasswort' > secrets/db_password.txt
printf 'EinAnderesPasswort' > secrets/db_app_password.txt
chmod 644 secrets/*.txt
```
Danach startet die Datenbank zusammen mit den anderen Services über die `compose.yaml` (siehe Abschnitt Installation). Beim ersten Start mit leerem Volume laufen die Skripte in `database/init/` (`01-user.sh` legt `api_user` an, `02-schema.sql` erstellt die Tabelle `items` mit Beispieldaten).

### Betrieb
- Status: `docker compose ps` (erwartet: `healthy`)
- Logs: `docker compose logs db`
- Neustart: `docker compose restart db`
- Stoppen ohne Datenverlust: `docker compose down` (**nicht** `-v`, das löscht das Volume)

### Tests
- Persistenz: Datensatz einfügen, `docker compose restart db`, danach `docker compose exec db psql -U postgres -d alpine -c 'SELECT * FROM items;'`. Der Datensatz ist noch da.
- Sicherheit: Port 5432 am Host nicht offen, Prozesse als UID 70, `api_user` darf keine Tabellen löschen oder anlegen.
- Ergebnisse und Screenshots: `evidence/datenbank/`, Details in `docs/05-datenbank-persistenz.md`.

### Backup und Restore
Im Repo-Hauptordner ausführen:
```bash
./database/backup.sh                          # erstellt backups/alpine_<Datum>.sql
./database/restore.sh backups/<datei>.sql     # stellt die Daten wieder her
```

### Troubleshooting
| Problem | Lösung |
|---|---|
| DB startet nicht | `docker compose logs db` ansehen |
| «permission denied» bei Secrets | Dateien prüfen: `chmod 644 secrets/*.txt` |
| Änderungen in `database/init/` wirken nicht | Skripte laufen nur bei leerem Volume: `docker compose down -v` (löscht die Daten) |
| API kann sich nicht verbinden | Benutzer `api_user`, Host `db`, Passwort aus Secret `db_app_password` prüfen |


## Installation und Deployment
Wird ergänzt.

## Monitoring und Fehlerbehebung

Verantwortlich: Person 7 (Esma Altun). Details: [`docs/07-monitoring-betrieb.md`](docs/07-monitoring-betrieb.md), [`docs/troubleshooting.md`](docs/troubleshooting.md), [`docs/stoerungsprotokoll.md`](docs/stoerungsprotokoll.md). Nachweise: [`evidence/monitoring/`](evidence/monitoring/), `evidence/fehlersuche/`.

Alle Befehle im Terminal der Ubuntu-VM, im Projektordner (dort, wo die `compose.yaml` liegt). Stand: Die zentrale `compose.yaml` enthält erst den Service `db`. Die Befehle gelten für das vollständige Gesamtsystem (Stand 15.12.2026: noch nicht vorhanden).

### Betrieb

| Aktion | Befehl |
|---|---|
| Konfiguration prüfen | `docker compose config` |
| Starten | `docker compose up -d` |
| Status | `docker compose ps` (alle `healthy`) |
| Anhalten / wieder starten | `docker compose stop` / `docker compose start` |
| Einen Service neu starten | `docker compose restart <service>` |
| Backup / Restore | `./database/backup.sh` / `./database/restore.sh backups/<datei>.sql` |
| Abbau (Daten bleiben) | `docker compose down` |
| Abbau inkl. Daten (**Datenverlust**) | `docker compose down -v` |

### Monitoring

| Was | Befehl |
|---|---|
| Status und Health | `docker compose ps` |
| Logs | `docker compose logs --tail 50 <service>`, live mit `-f` |
| Ressourcen | `docker stats --no-stream` |
| Health-Details | `docker inspect --format '{{json .State.Health}}' <container>` |

Healthchecks: `db` mit `pg_isready -U postgres -d alpine` (alle 10 s), `api` mit `GET /health` (alle 15 s, Timeout 3 s, 3 Versuche), `frontend` nicht geprüft (Frontend lag nicht vor). Die Datenbankverbindung der API prüft zusätzlich `GET /ready`. Bei einem DB-Ausfall bleibt die API `healthy`, nur `/ready` liefert 503. Deshalb genügt `docker compose ps` allein nicht (Details: `docs/07-monitoring-betrieb.md`, Abschnitt 4).

### Ressourcenlimits

Gemessen in Einzeltests auf der VM (Nachweise in `evidence/monitoring/`):

| Service | Messung | Limit |
|---|---|---|
| `db` | Leerlauf 40.07 MiB, Last 98.74 % CPU / 84.76 MiB | Vorschlag 0.50 CPU / 256M (mit Limit 50.84 % CPU / 52.72 MiB, kein Abbruch) |
| `api` | Leerlauf 54.6 MiB, 0.02 % CPU | 0.50 CPU / 256M (Angabe Person 4), Lastmessung nicht durchgeführt |
| `frontend` | nicht gemessen | – |

Die Messung im Gesamtsystem und die Abstimmung der Limits mit Person 6 stehen noch aus. Begründung und Methode: `docs/07-monitoring-betrieb.md`, Abschnitt 6.

### Troubleshooting

Vorgehen in fünf Schritten (Status, Logs, Health-Details, Netze, Ressourcen) und eine Tabelle mit typischen Fehlern, Ursachen und Lösungen: [`docs/troubleshooting.md`](docs/troubleshooting.md). Das Protokoll einer konkreten Störung (Ablauf, Ursache, Retest): [`docs/stoerungsprotokoll.md`](docs/stoerungsprotokoll.md). Die Störung der Lehrperson ist noch nicht dokumentiert (noch nicht ausgelöst).

## Tests

### Betrieb und Monitoring (Person 7)

Einzeltests auf der Ubuntu-VM am 14. und 15.12.2026 mit `compose.db-test.yaml` (Datenbank) und dem Image aus `api/Dockerfile` (API). Das Gesamtsystem wurde nicht getestet, weil die zentrale `compose.yaml` zu diesem Zeitpunkt nur den Service `db` enthielt und das Frontend nicht vorlag. Jeder Test hat eine Textdatei als Nachweis.

| Test | Ergebnis | Nachweis |
|---|---|---|
| Healthcheck `db` | `healthy`, Konfiguration wie dokumentiert | [`einzeltest-db-01-health.txt`](evidence/monitoring/einzeltest-db-01-health.txt) |
| Ressourcen `db` (Leerlauf, Last, Limit 0.5 CPU / 256M) | 40.07 MiB im Leerlauf, unter Last 98.74 % CPU / 84.76 MiB, mit Limit 50.84 % CPU / 52.72 MiB, kein Abbruch | [`einzeltest-db-02`](evidence/monitoring/einzeltest-db-02-stats-leerlauf.txt), [`03`](evidence/monitoring/einzeltest-db-03-stats-last.txt), [`04`](evidence/monitoring/einzeltest-db-04-limits.txt), [`06`](evidence/monitoring/einzeltest-db-06-stats-last-limit.txt) |
| Backup, Daten löschen, Restore | Daten wieder vorhanden | [`einzeltest-db-05-backup-restore.txt`](evidence/monitoring/einzeltest-db-05-backup-restore.txt) |
| Backup und Restore bei Fehlern | Skripte brechen ab, bei `backup.sh` bleibt eine leere Datei zurück | [`einzeltest-db-07-backup-fehlerfaelle.txt`](evidence/monitoring/einzeltest-db-07-backup-fehlerfaelle.txt) |
| API ohne Datenbank | `/health` 200, `/ready` 503, Container `healthy`, Benutzer `appuser` | [`einzeltest-api-01-health-limits.txt`](evidence/monitoring/einzeltest-api-01-health-limits.txt) |
| API mit zu kleinem Limit (20 MB) | `OOMKilled=true`, Exit-Code 137 | [`einzeltest-api-02-limit-zu-klein.txt`](evidence/monitoring/einzeltest-api-02-limit-zu-klein.txt) |
| DB-Ports | kein Port am Host, Verbindung auf 5432 abgelehnt | [`einzeltest-db-08-ports.txt`](evidence/monitoring/einzeltest-db-08-ports.txt) |
| Übung: falsches DB-Passwort | Anmeldung abgelehnt, DB bleibt `healthy`, Ursache im DB-Log | [`uebung-01-falsches-passwort.txt`](evidence/fehlersuche/uebung-01-falsches-passwort.txt) |
| Übung: Neustartverhalten | Nach `docker kill` kein Neustart, nach Absturz im Container Neustart durch Docker | [`uebung-02-neustartverhalten.txt`](evidence/fehlersuche/uebung-02-neustartverhalten.txt) |

Auswertung und Einschränkungen: [`docs/07-monitoring-betrieb.md`](docs/07-monitoring-betrieb.md).

## Backup und Wiederherstellung
Wird ergänzt.

## Teammitglieder
Wird ergänzt.

## Projektdokumentation
- Teamorganisation: [docs/teamorganisation.md](docs/teamorganisation.md)
- Teamjournal: [docs/teamjournal.md](docs/teamjournal.md)
- Individuelle Journale: `1-7` [docs/journal/](docs/journal/)
- Nachweise: [evidence/](evidence/)
