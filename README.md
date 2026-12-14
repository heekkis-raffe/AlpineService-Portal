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
Wird ergänzt.

## Datenbank und Persistenz
Wird ergänzt.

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
