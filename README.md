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
Wird ergänzt.

## Tests
Wird ergänzt.

## Backup und Wiederherstellung
Wird ergänzt.

## Teammitglieder
Wird ergänzt.

## Projektdokumentation
- Teamorganisation: [docs/teamorganisation.md](docs/teamorganisation.md)
- Teamjournal: [docs/teamjournal.md](docs/teamjournal.md)
- Individuelle Journale: `1-7` [docs/journal/](docs/journal/)
- Nachweise: [evidence/](evidence/)
