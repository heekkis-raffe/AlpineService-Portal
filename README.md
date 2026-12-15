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

Das AlpineService Portal ist als integriertes Container-Projekt geplant.

Die vorgesehene Architektur besteht aus drei Hauptkomponenten:

- **Frontend:** Benutzeroberfläche und Reverse Proxy.
- **API:** Verarbeitung der Anfragen und Kommunikation mit der Datenbank.
- **Datenbank:** PostgreSQL zur dauerhaften Speicherung der Daten.

Der vorgesehene Datenfluss lautet:

`Client --> Frontend/Reverse Proxy --> API --> PostgreSQL-Datenbank`

**Aktueller Stand:** Die Datenbank und die API sind als einzelne Komponenten vorhanden. Die vollständige Integration des Frontends und der API in die zentrale Docker-Compose-Umgebung ist noch offen.

## Netzwerk und Sicherheit

Das geplante Netzwerk besteht aus zwei getrennten Docker-Netzwerken:

- `frontend-net`: Kommunikation zwischen Frontend und API.
- `backend-net`: Kommunikation zwischen API und Datenbank.

Die Datenbank soll nicht direkt über einen Host-Port erreichbar sein. Die API verwendet einen eingeschränkten Datenbankbenutzer (`api_user`).

Passwörter und API-Schlüssel werden über lokale Secret-Dateien bereitgestellt. Diese Dateien dürfen nicht ins GitHub-Repository hochgeladen werden.

**Aktueller Stand:** Die Netzwerktopologie und Sicherheitsmassnahmen sind dokumentiert. Die vollständige Umsetzung und Überprüfung in der zentralen Compose-Datei stehen noch aus.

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

Alle Befehle im Terminal der Ubuntu-VM, im Projektordner (dort, wo die `compose.yaml` liegt). Stand: Die zentrale `compose.yaml` enthält erst den Service `db`. Die Befehle gelten für das vollständige Gesamtsystem (`TODO` Person 6 und Person 3).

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

Healthchecks: `db` mit `pg_isready -U postgres -d alpine` (alle 10 s), `api` mit `GET /health` (alle 15 s, Timeout 3 s, 3 Versuche), `frontend` `TODO` (Person 3). Die Datenbankverbindung der API prüft zusätzlich `GET /ready`. Bei einem DB-Ausfall bleibt die API `healthy`, nur `/ready` liefert 503. Deshalb genügt `docker compose ps` allein nicht (Details: `docs/07-monitoring-betrieb.md`, Abschnitt 4).

### Ressourcenlimits

Gemessen in Einzeltests auf der VM (Nachweise in `evidence/monitoring/`):

| Service | Messung | Limit |
|---|---|---|
| `db` | Leerlauf 40.07 MiB, Last 98.74 % CPU / 84.76 MiB | Vorschlag 0.50 CPU / 256M (mit Limit 50.84 % CPU / 52.72 MiB, kein Abbruch) |
| `api` | Leerlauf 54.6 MiB, 0.02 % CPU | 0.50 CPU / 256M (Angabe Person 4), Lastmessung `TODO` |
| `frontend` | `TODO` (Person 3) | `TODO` |

Die Messung im Gesamtsystem und die Abstimmung der Limits mit Person 6 stehen noch aus (`TODO`). Begründung und Methode: `docs/07-monitoring-betrieb.md`, Abschnitt 6.

### Troubleshooting

Vorgehen in fünf Schritten (Status, Logs, Health-Details, Netze, Ressourcen) und eine Tabelle mit typischen Fehlern, Ursachen und Lösungen: [`docs/troubleshooting.md`](docs/troubleshooting.md). Das Protokoll einer konkreten Störung (Ablauf, Ursache, Retest): [`docs/stoerungsprotokoll.md`](docs/stoerungsprotokoll.md). Die Störung der Lehrperson ist noch nicht dokumentiert (`TODO`).

## Tests

Für das AlpineService Portal wurde ein Testkonzept erstellt.

Die bisherigen Einzeltests umfassen:

- Datenbankstart und Healthcheck.
- Datenbankbenutzer und Berechtigungen.
- Datenbankpersistenz nach Neustart.
- Backup und Wiederherstellung.
- API-Endpunkte und CRUD-Funktionen.
- API-Healthcheck und Verhalten bei Datenbankausfall.

Die Nachweise befinden sich in den Ordnern:

- `evidence/api/`
- `evidence/datenbank/`
- `evidence/monitoring/`

**Aktueller Stand:** Einzeltests für API und Datenbank sind dokumentiert. Die vollständigen Integrationstests mit Frontend, API und Datenbank in einer gemeinsamen Docker-Compose-Umgebung sind noch offen.

Die Testergebnisse dürfen erst nach erfolgreicher Durchführung als bestanden markiert werden.

## Backup und Wiederherstellung
Wird ergänzt.

## Teammitglieder
Wird ergänzt.

## Projektdokumentation
- Teamorganisation: [docs/teamorganisation.md](docs/teamorganisation.md)
- Teamjournal: [docs/teamjournal.md](docs/teamjournal.md)
- Individuelle Journale: `1-7` [docs/journal/](docs/journal/)
- Nachweise: [evidence/](evidence/)
