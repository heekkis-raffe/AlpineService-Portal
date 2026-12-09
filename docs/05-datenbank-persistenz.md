# Datenbank & Persistenz (Person 5)

<<<<<<< HEAD
## Überblick
| Angabe | Wert |
|---|---|
| Datenbank | PostgreSQL 17.12 (Image `postgres:17.12-alpine`) |
| Servicename / Port | `db` / 5432 (nur intern, nicht am Host veröffentlicht) |
| Netzwerk | `backend-net` |
| Volume | `db_data` (persistente Datenablage) |
| Datenbankname | `alpine` |
| Benutzer | `postgres` (Admin, nur für Init und Backup), `api_user` (API, minimale Rechte) |

## Tabelle `items`
| Spalte | Typ |
|---|---|
| id | SERIAL, Primärschlüssel |
| name | VARCHAR(100), NOT NULL |
| description | TEXT |
| created_at | TIMESTAMPTZ, Standard `now()` |

## Zugangsdaten (Docker Secrets)
- Passwörter liegen in `secrets/db_password.txt` (postgres) und `secrets/db_app_password.txt` (api_user).
- Der Ordner `secrets/` ist in `.gitignore` und kommt nie ins Repository.
- Im Container sind sie unter `/run/secrets/...` verfügbar. Es stehen keine Passwörter in SQL-Dateien oder Skripten.
- Anlegen: `printf 'MeinPasswort' > secrets/db_password.txt` (analog für `db_app_password.txt`), danach `chmod 644 secrets/*.txt`.

## Initialisierung
Die Dateien in `database/init/` laufen in dieser Reihenfolge, aber nur beim ersten Start mit leerem Volume:
1. `01-user.sh` legt den Benutzer `api_user` mit dem Passwort aus dem Secret an.
2. `02-schema.sql` erstellt die Tabelle, vergibt Rechte und fügt zwei Beispieldatensätze ein.

## Berechtigungen
`api_user` hat nur: `SELECT, INSERT, UPDATE, DELETE` auf `items` und Zugriff auf die ID-Sequenz. Er ist nicht Eigentümer von Tabellen und darf keine anlegen oder löschen.

## Sicherheitsmassnahmen
- Kein `ports:` für die DB, Zugriff nur über `backend-net`.
- Docker Secrets statt Passwörtern in Dateien.
- Datenbankprozess läuft nicht als root (UID 70, `user: postgres`).
- Feste Image-Version, Benutzer mit minimalen Rechten.

## Tests und Ergebnisse (Nachweise in `evidence/datenbank/`)
| Test | Ergebnis | Nachweis |
|---|---|---|
| Healthcheck | Container `healthy`, nur `5432/tcp`, keine Host-Zuordnung | 01 |
| Tabellen und Benutzer | `items`, `api_user`, `postgres` vorhanden | 02 |
| Persistenz nach `restart` | Datensatz `persistenz-test` noch vorhanden | 03 |
| Persistenz nach `down`/`up` (ohne `-v`) | Datensatz noch vorhanden | 04, 05 |
| Backup | Datei in `backups/` erstellt | 06 |
| Restore | gelöschte Daten wiederhergestellt | 07, 08, 09 |
| Port 5432 am Host | nicht offen | 10 |
| Prozesse im Container | UID 70 (postgres), nicht root | 10 |
| `api_user`: SELECT | erlaubt | 10 |
| `api_user`: DROP TABLE | verweigert («must be owner of table items») | 10 |
| `api_user`: CREATE TABLE | verweigert («permission denied for schema public») | 10 |

## Backup und Restore
Beide Skripte im Repo-Hauptordner ausführen:
```bash
./database/backup.sh                          # erstellt backups/alpine_<Datum>.sql
./database/restore.sh backups/<datei>.sql     # stellt die Daten wieder her
```
Das Backup wird mit `pg_dump --clean --if-exists` erstellt, ein Restore auf einer bestehenden Datenbank ist deshalb möglich. Die Backup-Dateien sind in `.gitignore`.
=======

Verwendete Technologie

- PostgreSQL
- Docker
- Docker Volume

Datenbank
Datenbankname: alpine

Servicename:

db
Port: 5432 (nur intern)
Netzwerk: backend-net

Tabelle items
Die API verwendet folgende Tabelle:

- id
- name
- description
- created_at

Benutzer und Berechtigungen
Der Benutzer api_user erhält folgende Rechte:

SELECT
INSERT
UPDATE
DELETE

Nächste Arbeiten

- Volume konfigurieren
- Persistenz testen
- Backup-Skript erstellen
- Restore-Skript erstellen

Absprachen mit Person 2

Image: postgres:17-alpine
Netzwerk: backend-net
Volume: db_data
Keine veröffentlichten Ports
Docker Secrets für Passwörter
api_user mit Minimalrechten
>>>>>>> d854303929171d3f5529b12f917aa573ce2fe150

## Schnittstellen zum Team
- Person 4 (API): Host `db`, Port 5432, DB `alpine`, Benutzer `api_user`, Passwort aus dem Secret `db_app_password`.
- Person 6 (Deployment): Block und Top-Level-Teile in `database/compose-db-snippet.yaml`.
- Person 7 (Monitoring): Healthcheck `pg_isready -U postgres -d alpine`, Backup/Restore wie oben.
