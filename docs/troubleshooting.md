# Troubleshooting-Anleitung

**Projekt:** AlpineService Portal (LB3 Modul 169)
**Rolle:** Person 7 – Monitoring, Betrieb & Fehlersuche
**Zweck:** Wiederverwendbare Anleitung für typische Fehler (Kriterium 7). Die Methode zur Analyse einer konkreten Störung steht in `docs/stoerungsprotokoll.md`.

> Spalte **Quelle**: «Person 4/5/2» = aus deren Dokumentation übernommen. «abgeleitet» = aus der Konfiguration abgeleitet, noch nicht im Gesamtsystem geprüft. Spalte **Getestet**: erst ankreuzen, wenn der Fall im laufenden System nachgestellt wurde.

---

## 1. Vorgehen in fünf Schritten

Alle Befehle im Terminal der Ubuntu-VM, im Projektordner.

1. **Status:** `docker compose ps` – welcher Service ist nicht `running` oder nicht `healthy`?
2. **Logs:** `docker compose logs --tail 50 <service>` – was steht kurz vor dem Fehler?
3. **Health-Details:** `docker inspect --format '{{json .State.Health}}' <container>` – warum schlägt der Healthcheck fehl?
4. **Verbindungen:** `docker network ls`, `docker network inspect <netz>` – ist der Service im richtigen Netz?
5. **Ressourcen:** `docker stats --no-stream`, `docker inspect --format '{{.State.OOMKilled}}' <container>` – zu wenig RAM?

Hinweis: Container heissen `<Projektname>-<Service>-<Nr>` (z. B. `alpineservice-portal-db-1`), Netze `<Projektname>_<Netz>` (z. B. `alpineservice-portal_backend-net`). Der Projektname ist standardmässig der Ordnername, deshalb die Namen immer mit `docker compose ps` und `docker network ls` nachsehen.

## 2. Start und Konfiguration

| Symptom | Mögliche Ursache | Prüfen | Lösung | Quelle | Getestet |
|---|---|---|---|---|---|
| `docker compose` meldet «no configuration file provided» | falscher Ordner oder `compose.yaml` fehlt | `pwd`, `ls compose.yaml` | in den Projektordner wechseln | abgeleitet | ☐ |
| `permission denied` beim Zugriff auf den Docker-Socket | Benutzer nicht in Gruppe `docker` | `groups` | `sudo usermod -aG docker $USER`, abmelden und neu anmelden | abgeleitet | ☐ |
| `docker compose up` bricht mit Meldung zu einer fehlenden Secret-Datei ab | Datei in `secrets/` fehlt oder heisst anders als in `compose.yaml` | `ls -l secrets/`, Namen unter `secrets:` in `compose.yaml` vergleichen | Dateien anlegen, Namen angleichen. Hinweis: In den Teamdokumenten stehen unterschiedliche Namen (`db_password` / `db_admin_password`). | abgeleitet, Person 2 und 5 | ☐ |
| Warnung «variable is not set», leere Werte | `.env` fehlt | `ls -a`, `docker compose config` | `cp .env.example .env` und Werte ergänzen | abgeleitet | ☐ |
| Fehler «port is already allocated» oder «address already in use» | Host-Port ist belegt | `ss -tulpn` (Port suchen) | belegenden Prozess beenden oder Port in `compose.yaml` ändern (mit Person 6) | abgeleitet | ☐ |
| Projekt läuft nicht, obwohl der Code stimmt | Code der Services liegt nicht im ausgecheckten Branch | `git branch`, `ls api frontend database` | richtigen Branch (Integrations-Branch) auschecken und `git pull` | abgeleitet | ☐ |

## 3. Container-Zustand

| Symptom | Mögliche Ursache | Prüfen | Lösung | Quelle | Getestet |
|---|---|---|---|---|---|
| Service `unhealthy`, Prozess läuft | Healthcheck zu langsam oder prüft zu viel | `docker inspect --format '{{json .State.Health}}' <container>`, `docker compose logs <service>` | Ursache laut Log beheben. Bei der API: `/health` prüft die DB nicht. | Person 4 (S-API-01) | ☐ |
| API `unhealthy`, gunicorn startet nicht | Fehler im Code oder in einem Paket | `docker compose logs api` | Fehler beheben, Image neu bauen (`docker compose build api`) | Person 4 | ☐ |
| `db` startet beim ersten Mal nicht oder startet immer wieder neu | Ein Init-Skript in `database/init/` bricht ab, zum Beispiel weil die Secret-Datei fehlt oder nicht lesbar ist, oder wegen eines SQL-Fehlers | `docker compose logs db` (Meldungen von `01-user.sh` und `02-schema.sql`), `ls -l secrets/` | Secret-Datei anlegen oder Rechte setzen (`chmod 644`). Die Init-Skripte laufen nur bei leerem Volume. Nur in der Testumgebung: `docker compose down -v` und neu starten. | abgeleitet, Person 5 | ☐ |
| Service startet immer wieder neu (`Restarting`) | Start- oder Konfigurationsfehler | `docker compose logs --tail 50 <service>` | Ursache im Log, danach `docker compose up -d <service>` | abgeleitet | ☐ |
| Container beendet mit Exit-Code 137 | RAM-Limit zu klein (OOM) | `docker inspect --format '{{.State.OOMKilled}} {{.State.ExitCode}}' <container>` | Limit nach Messung erhöhen (mit Person 6) | abgeleitet | ☐ |
| Log meldet «Read-only file system» | Service schreibt in einen Pfad, der nicht als `tmpfs` freigegeben ist (`read_only: true`) | `docker compose logs <service>`, `tmpfs:` in `compose.yaml` | Pfad als `tmpfs` ergänzen (mit Person 2 und 6) | abgeleitet, Person 2 | ☐ |

## 4. Verbindungen und Fehlercodes

| Symptom | Mögliche Ursache | Prüfen | Lösung | Quelle | Getestet |
|---|---|---|---|---|---|
| 503 bei allen `/api`-Anfragen | DB gestoppt, falscher `DB_HOST`, API nicht im `backend-net` | `docker compose ps db`, `docker compose logs api`, `docker network inspect <projekt>_backend-net` | DB starten (`docker compose start db`), Netzzuordnung prüfen. Die API erholt sich danach von selbst, ein Neustart der API ist nicht nötig. | Person 4, Beleg `evidence/api/A9-db-ausfall.png` | ☐ |
| `/ready` liefert 503, `/health` liefert 200 | DB nicht erreichbar, API lebt | `curl -i .../ready`, `docker compose ps db` | siehe Zeile oben. Das ist das gewollte Verhalten bei DB-Ausfall. `docker compose ps` zeigt die API dabei weiter `healthy`. | Person 4, Belege `evidence/api/A10-healthcheck-healthy.png`, `A9-db-ausfall.png` | ☐ |
| 502 Bad Gateway vom Proxy | API-Container läuft nicht oder falscher Upstream in Nginx | `docker compose ps api`, `proxy_pass http://api:5000` in der Nginx-Konfiguration | API starten oder Upstream korrigieren | Person 4 | ☐ |
| 404 bei `/api/items` über den Proxy, obwohl die API läuft | Nginx schneidet das Präfix `/api` ab (`proxy_pass http://api:5000/;` mit Schrägstrich am Ende). Die API-Routen beginnen aber selbst mit `/api/`. | Nginx-Konfiguration (`proxy_pass`), `docker compose logs api` (kommt die Anfrage mit welchem Pfad an?) | `proxy_pass http://api:5000;` ohne Schrägstrich am Ende, so bleibt der Pfad erhalten (mit Person 3 abstimmen). In `02-netzwerk-sicherheit.md` steht `/api/*  →  http://api:5000/`, in `04-api.md` `proxy_pass http://api:5000`. | abgeleitet, Person 2 und 4 | ☐ |
| 401 trotz gesendetem Key | falscher Key, Leerzeichen oder Zeilenumbruch in der Datei, Header-Name falsch | `cat -A secrets/api_key.txt`, Header `X-API-Key` | Datei neu schreiben, Header korrigieren | Person 4 | ☐ |
| 500 bei POST | Tabelle `items` fehlt oder `api_user` hat keine Rechte | `docker compose exec db psql -U <admin> -d alpine -c '\dp items'` | Init-Skript prüfen, Rechte setzen | Person 4 | ☐ |
| API meldet «password authentication failed for user» (obwohl `db` `healthy` ist: der Healthcheck `pg_isready` prüft keine Anmeldung) | Passwort in der Secret-Datei passt nicht zum Passwort in der Datenbank. Die Init-Skripte laufen nur beim ersten Start mit leerem Volume. | `docker compose logs api db`, Inhalt der Secret-Datei mit dem DB-Passwort vergleichen | Passwort angleichen. In der Testumgebung Volume löschen und neu initialisieren (Backup vorher). | abgeleitet, Person 5 | ☐ |
| `api_user` oder Tabelle `items` fehlt, obwohl Init-Skripte existieren | Init-Skripte laufen nur bei leerem Volume | `docker compose exec db psql -U <admin> -d alpine -c '\du'` | Nur in der Testumgebung: `docker compose down -v` und neu starten. Sonst die SQL-Befehle manuell ausführen. | Person 5 | ☐ |
| Service kann `db` nicht auflösen (Meldung zu Namensauflösung) | Service ist nicht im gleichen Netz wie `db` | `docker network inspect <projekt>_backend-net` | Netzzuordnung in `compose.yaml` korrigieren | abgeleitet | ☐ |
| `db` hat keinen Internetzugang (`ping` schlägt fehl) | kein Fehler: `backend-net` ist `internal: true` | – | nichts tun, das ist gewollt | Person 2 | ☐ |

## 5. Daten und Backup

| Symptom | Mögliche Ursache | Prüfen | Lösung | Quelle | Getestet |
|---|---|---|---|---|---|
| Daten nach Neustart weg | Volume gelöscht (`down -v`) oder anderes Volume | `docker volume ls`, Befehlsverlauf (`history`) | aus Backup wiederherstellen: `./database/restore.sh backups/<datei>.sql` | Person 5 | ☐ |
| Backup oder Restore bricht ab | Die Skripte nutzen `docker compose exec`. Ursachen: DB-Container läuft nicht, Skript nicht im Repo-Hauptordner gestartet oder keine `compose.yaml` dort (Meldung «no configuration file provided»), Skript nicht ausführbar, bei Restore Dateipfad falsch oder fehlt | `docker compose ps db`, `pwd`, `ls compose.yaml`, `ls -l backups/`, `ls -l database/*.sh` | DB starten, in den Repo-Hauptordner wechseln, ggf. `chmod +x database/*.sh`, Pfad zur `.sql`-Datei prüfen | Person 5 (Skripte gelesen, nicht ausgeführt) | ☐ |
| Nach dem Restore fehlen neuere Daten | Der Restore ersetzt die Tabellen durch den Stand der Sicherung (`--clean --if-exists`, Ausgabe zeigt `DROP TABLE`, `CREATE TABLE`). Das ist kein Fehler. | Datum und Uhrzeit im Dateinamen unter `backups/` (`ls -l backups/`) | vor einem Restore ein aktuelles Backup erstellen und die passende Sicherung wählen | Person 5, Beleg `evidence/datenbank/08-restore.txt` | ☐ |
| Platte voll, Docker meldet Speicherfehler | Logs, Images oder Volumes belegen den Speicher | `df -h`, `docker system df` | nicht benötigte Images und Container entfernen (`docker system prune`, vorsichtig, Volumes bleiben ohne `--volumes`) | abgeleitet | ☐ |

**Hinweis zu `/ready`:** Ohne erreichbare Datenbank kann die Antwort 503 mehrere Sekunden dauern (im Einzeltest etwa 15 s, Log: `could not translate host name "db"`). Bei `curl` deshalb `--max-time 5` verwenden und nicht von einem Hänger auf einen Fehler der API schliessen. Beleg: `evidence/monitoring/einzeltest-api-01-health-limits.txt`.

**Bereits nachgestellt (Einzeltest 14.12.2026):** API ohne Datenbank (`/health` 200, `/ready` 503, Status `healthy`) und DB-Datenverlust mit Restore (`evidence/monitoring/einzeltest-db-05-backup-restore.txt`). Die übrigen Fälle sind noch nicht nachgestellt.

## 6. Nachweis

Wenn ein Fall im System nachgestellt wird, Befehl und Ausgabe als Screenshot in `evidence/fehlersuche/` ablegen und in der Spalte **Getestet** ankreuzen.
