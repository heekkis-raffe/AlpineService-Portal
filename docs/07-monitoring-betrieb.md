# 07 – Monitoring, Betrieb und Fehlersuche

**Projekt:** AlpineService Portal (LB3 Modul 169)
**Rolle:** Person 7 – Monitoring, Betrieb & Fehlersuche
**Verantwortlich:** Esma Altun
**Kriterien:** 6 – Administration, Monitoring und Ressourcen (15 P), 7 – Fehlersuche und Wiederherstellung (10 P)
**Stand:** 15.12.2026. Geprüft sind die Einzeltests von `db` und `api`. Nicht geprüft ist das Gesamtsystem, weil die vollständige `compose.yaml` und das Frontend nicht vorlagen (siehe Abschnitt 10).

---

## 1. Zweck

Dieses Dokument beschreibt, wie das AlpineService Portal überwacht und betrieben wird: Healthchecks, Logs, Ressourcenverbrauch und Limits sowie alle Betriebsabläufe (Start, Stop, Neustart, Update, Backup/Restore, Abbau). Die Störungsanalyse steht in `docs/stoerungsprotokoll.md`, typische Fehler in `docs/troubleshooting.md`.

## 2. Überblick über die Services

| Service | Zweck | Port im Container | Netz | Quelle |
|---|---|---|---|---|
| `frontend` | Nginx Reverse Proxy, Einstiegspunkt | 8080 | frontend-net | `02-netzwerk-sicherheit.md` |
| `api` | Python/Flask-API (gunicorn) | 5000 (nur intern) | frontend-net, backend-net | `04-api.md` |
| `db` | PostgreSQL | 5432 (nur intern) | backend-net | `05-datenbank-persistenz.md` |

- Datenfluss: `Client → frontend → /api/ → api:5000 → db:5432`
- Startreihenfolge (geplant): `db` → `api` → `frontend` über `depends_on` mit `condition: service_healthy` (laut Konzept, nicht geprüft: die zentrale `compose.yaml` enthielt am 15.12.2026 nur `db`).
- Host-Port: nicht festgelegt (Stand 15.12.2026). In `02-netzwerk-sicherheit.md` steht `80 → 8080`, in `04-api.md` werden Beispiele auf `localhost:8080` ausgeführt. Der endgültige Wert steht in der fertigen `compose.yaml` (offener Punkt 1).
- Container- und Netznamen: Docker Compose benennt Container nach dem Muster `<Projektname>-<Service>-<Nr>` (beobachtet: `alpineservice-portal-db-1`) und Netze nach `<Projektname>_<Netzname>` (z. B. `alpineservice-portal_backend-net`). Der Projektname ist standardmässig der Ordnername. Bei einem anderen Ordnernamen ändern sich die Namen. Immer mit `docker compose ps` und `docker network ls` prüfen.

## 3. Monitoring-Konzept

Überwacht werden drei Dinge. Als Werkzeuge dienen die Docker-Bordmittel, es gibt keinen zusätzlichen Monitoring-Service.

| Ebene | Frage | Werkzeug | Wann |
|---|---|---|---|
| Status | Läuft jeder Service und ist er `healthy`? | `docker compose ps`, `docker inspect` | nach jedem Start, vor jeder Änderung, bei Störung |
| Logs | Gibt es Fehler oder abgelehnte Zugriffe? | `docker compose logs` | nach Start, bei Störung, nach Tests |
| Ressourcen | Wie viel CPU/RAM/IO verbraucht jeder Service? | `docker stats` | im Leerlauf, unter Last, nach Limit-Änderung |

**Entscheidung Monitoring-Service:** Die Aufgabe nennt einen separaten Monitoring-Service als optional. Entscheidung: kein zusätzlicher Service (Vorschlag von Person 7, mit dem Team nicht abgestimmt). Das logische Schema von Person 2 (`docs/netzwerk-schema.png`) zeigt nur `frontend`, `api` und `db`, in der Servicetabelle von `02-netzwerk-sicherheit.md` steht der Monitoring-Service als «optional». Gründe: weniger Angriffsfläche und weniger Ressourcen, die Docker-Bordmittel decken Status, Logs und Ressourcen ab, und der Aufwand für Sicherheitsvorgaben (Non-Root, read_only, fixer Tag) entfällt.

**Monitoring-Routine** (Checkliste, jeweils mit Zeitpunkt im Journal oder als Screenshot festhalten):

1. `docker compose ps` – alle Services `running`, alle `healthy`.
2. `/health` und `/ready` der API prüfen. Die API-Port 5000 ist nicht am Host veröffentlicht. Die Prüfung läuft deshalb im API-Container (siehe Abschnitt 4), oder über den Proxy, falls Nginx diese Pfade weiterleitet (Frontend-Konfiguration von Person 3 lag nicht vor).
3. `docker compose logs --tail 50` – keine unerwarteten Fehler.
4. `docker stats --no-stream` – Werte plausibel, unter dem Limit.
5. `docker volume ls` – Volume `db_data` vorhanden.

## 4. Healthchecks

Ein Healthcheck ist ein Befehl, den Docker regelmässig im Container ausführt. Exit-Code 0 bedeutet `healthy`, sonst zählt ein Fehlversuch. Nach der eingestellten Anzahl Fehlversuche wird der Container `unhealthy`. Jeder Service konfiguriert seinen Healthcheck selbst, Person 7 prüft und dokumentiert ihn.

| Service | Prüfung | Intervall | Timeout | Versuche | Quelle |
|---|---|---|---|---|---|
| `db` | `pg_isready -U postgres -d alpine` | 10 s | 5 s | 5 | `compose-db-snippet.yaml`, `05-datenbank-persistenz.md` |
| `api` | `python -c "…urlopen('http://127.0.0.1:5000/health', timeout=2)…"` (Exit 0 bei Status 200, sonst 1), also `GET /health` (Liveness, ohne DB) | 15 s | 3 s | 3 (Startphase 10 s) | `api/Dockerfile`, `04-api.md` |
| `frontend` | nicht geprüft (Frontend von Person 3 lag nicht vor) | – | – | – | offen |

**Zur Datenbank:** `pg_isready` prüft nur, ob PostgreSQL Verbindungen annimmt. Anmeldung, Benutzer und Tabellen prüft der Befehl nicht. `healthy` bei `db` heisst deshalb nicht, dass `api_user` und die Tabelle `items` stimmen. Das zeigt erst `/ready` der API oder eine Abfrage in der DB. Beleg (Person 5): `evidence/datenbank/01-compose-ps.txt` zeigt `alpineservice-portal-db-1`, Image `postgres:17-alpine`, `Up 3 minutes (healthy)` und `5432/tcp` ohne Host-Zuordnung.

**Zur API:** Der Healthcheck läuft im Container mit Python, weil `curl` im `slim`-Image fehlt. In der Startphase (`--start-period=10s`) zählen Fehlversuche noch nicht. Danach wird der Container nach 3 Fehlversuchen im Abstand von 15 s (also nach etwa 45 s) `unhealthy`. Der Check ist im `api/Dockerfile` definiert, nicht in der `compose.yaml`.

**Zusätzliche Betriebsprüfung (kein Docker-Healthcheck):** `GET /ready` der API prüft die Datenbankverbindung. Antwort 200 `{"status":"ready","database":"up"}` oder 503.

**Warum zwei Prüfungen bei der API?** `/health` (Liveness) zeigt nur, dass der API-Prozess lebt. Er fragt die DB bewusst nicht ab. Wäre die API bei einem DB-Ausfall `unhealthy`, würde der Status einen Fehler der API melden, obwohl der Fehler in der DB liegt, und Services mit `depends_on: service_healthy` auf die API könnten blockiert werden. (Hinweis: In `04-api.md` steht, Docker würde die API «neu starten». Docker Compose startet `unhealthy` Container aber nicht von selbst neu (allgemeine Eigenschaft, nicht selbst getestet). Die Restart-Policy greift nur, wenn der Prozess im Container selbst endet, siehe Neustartverhalten unten. Im Fachgespräch so formulieren.) `/ready` (Readiness) zeigt, ob die API ihre Aufgabe erfüllen kann. Quelle: `04-api.md`, Störung S-API-01.

**Belege aus dem Einzeltest von Person 4 (08.12.2026, API mit `docker run`, nicht im Gesamtsystem):**

- `evidence/api/A10-healthcheck-healthy.png`: API ohne Datenbank gestartet. `/ready` liefert 503 `Datenbank nicht erreichbar`, `docker ps` zeigt die API trotzdem `(healthy)`.
- `evidence/api/A9-db-ausfall.png`: Nach `docker stop test-db` liefert `/api/items` 503, `/health` liefert `{"status":"ok","version":"1.0.0"}` und `docker ps` zeigt `(healthy)`. Nach `docker start test-db` liefert `/ready` wieder `{"status":"ready","database":"up"}`. Die API musste dafür nicht neu gestartet werden.

**Folgerung für das Monitoring:** Bei einem DB-Ausfall bleibt die API `healthy`. `docker compose ps` bei der API genügt deshalb nicht, um einen DB-Ausfall zu erkennen. Man prüft zusätzlich `docker compose ps db`, `/ready` (503) und `docker compose logs api`. Einschränkung: Person 4 hat mit `postgres:16-alpine` und ohne Hardening-Optionen (`--read-only`, `--cap-drop`) getestet. Ein Test im Gesamtsystem wurde nicht durchgeführt, weil die zentrale `compose.yaml` am 15.12.2026 nur `db` enthielt.

**`/health` und `/ready` von der VM aus abfragen:** Die API hat keinen Host-Port, und `/health` liegt nicht unter `/api/`. Ob der Proxy diese Pfade weiterleitet, ist offen (Frontend-Konfiguration von Person 3 lag nicht vor). Sicher funktioniert die Abfrage im API-Container, weil das Image Python enthält:

```bash
docker compose exec api python -c "import urllib.request as u; print(u.urlopen('http://localhost:5000/health').read())"
docker compose exec api python -c "import urllib.request as u; print(u.urlopen('http://localhost:5000/ready').read())"
```

Der Befehl führt die Abfrage im Container aus und kehrt danach zur VM zurück (kein `exit` nötig). Erwartung: `{"status":"ok","version":"1.0.0"}` bzw. `{"status":"ready","database":"up"}`. Bei einem DB-Ausfall wirft `/ready` einen HTTP-Fehler 503. Dieser Befehl wurde nicht ausgeführt, weil das Gesamtsystem nicht vorlag. Im Einzeltest der API wurde `curl` auf den veröffentlichten Port 5000 verwendet.

**Healthchecks prüfen (Befehle):**

```bash
docker compose ps                                                    # Spalte STATUS: (healthy)
docker inspect --format '{{.State.Health.Status}}' <container>       # healthy | unhealthy | starting
docker inspect --format '{{json .State.Health}}' <container>         # Verlauf der letzten Prüfungen mit Ausgabe
docker inspect --format '{{json .Config.Healthcheck}}' <container>   # der tatsächlich konfigurierte Befehl
```

**Eigene Einzeltests (14.12.2026, Person 7, `docker compose` bzw. `docker run`, nicht im Gesamtsystem):**

- `db` (`compose.db-test.yaml` von Person 5): `evidence/monitoring/einzeltest-db-01-health.txt` zeigt `Up 3 minutes (healthy)`, den Status `healthy` und den konfigurierten Check (`pg_isready -U postgres -d alpine`, Intervall 10 s, Timeout 5 s, 5 Versuche). Die Konfiguration entspricht der Tabelle oben.
- `api` (Image `alpineservice/api:1.0.0`, gebaut aus dem `api/Dockerfile` von Person 4, gestartet mit `--read-only`, `--cap-drop ALL`, `no-new-privileges`): `evidence/monitoring/einzeltest-api-01-health-limits.txt` zeigt `(healthy)` und `Health=healthy`. `GET /health` liefert 200 `{"status":"ok","version":"1.0.0"}`. Ohne Datenbank liefert `GET /ready` 503 `{"error":"Datenbank nicht erreichbar","status":503}`, die API bleibt trotzdem `healthy`. Das bestätigt die Belege von Person 4 mit eigener Messung. Der Container läuft als `appuser`.
- Im Log (`docker logs`) sieht man den Healthcheck als `GET /health` von `127.0.0.1` mit dem User-Agent `Python-urllib/3.12` im Abstand von etwa 17 s (Intervall 15 s plus Laufzeit).
- Der `/ready`-Aufruf ohne erreichbare Datenbank dauerte etwa 15 s (Zeitstempel im Log: `/health` um 10:50:19, Fehler um 10:50:34), weil der Name `db` nicht aufgelöst werden konnte. Für Skripte und Tests deshalb `curl --max-time 5` verwenden. Im Gesamtsystem kann die Dauer anders sein (nicht gemessen).

Gesamtsystem: nicht geprüft, weil die vollständige `compose.yaml` (Person 6) und das Frontend (Person 3) zum Stand 15.12.2026 nicht vorlagen. Geplant ist `docker compose ps` mit allen Services (Nachweis `evidence/monitoring/01-healthchecks.txt`).

**Neustartverhalten (Restart-Policy `unless-stopped`, Einzeltest `db` vom 15.12.2026, `evidence/fehlersuche/uebung-02-neustartverhalten.txt`):**

- Container von aussen mit `docker kill` beendet: Er blieb `exited (137)`, `RestartCount=0`. Docker startete ihn **nicht** neu. Er muss von Hand gestartet werden (`docker compose up -d --wait`).
- PostgreSQL im Container selbst hart abgebrochen (`docker exec … pg_ctl stop -m immediate`): Docker startete den Container **automatisch neu** (`RestartCount=1`). Nach etwa 11 s war die DB wieder `healthy`. Das Log zeigt `database system was not properly shut down; automatic recovery in progress` und danach `database system is ready to accept connections`.
- Folgerung: Die Restart-Policy greift, wenn der Prozess im Container selbst endet, nicht wenn man den Container von aussen beendet. Nicht getestet ist das Verhalten bei `unhealthy` (allgemeine Eigenschaft von Docker Compose, siehe oben). Einschränkung: Einzeltest mit `compose.db-test.yaml`, nicht im Gesamtsystem.

## 5. Log-Quellen

| Quelle | Inhalt | Wo | Befehl |
|---|---|---|---|
| `api` | gunicorn-Access-Log (`--access-logfile -`, jede Anfrage), erstellte/geänderte/gelöschte Items, abgelehnte Zugriffe (401) mit Methode, Pfad und IP, DB-Verbindungsfehler, Warnung beim Start ohne API-Key | stdout des Containers | `docker compose logs -f api` |
| `db` | PostgreSQL-Serverlog, Init-Skripte beim ersten Start | stdout des Containers | `docker compose logs db` |
| `frontend` | Nginx Access- und Error-Log | nicht geprüft (stdout erwartet, Frontend lag nicht vor) | `docker compose logs frontend` |
| Docker-Dienst | Probleme von Docker selbst | systemd-Journal der VM | `sudo journalctl -u docker --since "10 min ago"` |
| Backup/Restore | Ausgabe der Skripte | Terminal | `./database/backup.sh`, `./database/restore.sh` |

Hilfreiche Optionen: `--tail 50` (letzte 50 Zeilen), `-f` (live mitlesen, Ctrl+C beendet), `--since 10m` (letzte 10 Minuten), `-t` (Zeitstempel).

Vorschlag an Person 6 (nicht umgesetzt): Logrotation in der `compose.yaml` setzen, damit Logs die Platte nicht füllen. Beispiel: `logging: driver: json-file, options: max-size: "10m", max-file: "3"`.

## 6. Ressourcen und Limits

### 6.1 Methode

1. Im Leerlauf messen: `docker stats --no-stream`.
2. Unter Last messen: `curl`-Schleife gegen `/api/items`, ein Backup während der Messung.
3. Limit = Messwert unter Last plus Reserve (Faustregel: etwa das Zwei- bis Dreifache), begründet pro Service.
4. Prüfen, dass der Service mit Limit weiter funktioniert und nicht abgeschossen wird: `docker inspect --format '{{.State.OOMKilled}} {{.State.ExitCode}}' <container>`. `true` und Exit-Code 137 bedeuten, dass das Limit zu klein war.
5. Limits mit Person 6 abstimmen. Person 6 trägt sie in die `compose.yaml` ein.

Hinweis zur Anzeige: Bei `docker stats` bedeutet 100 % CPU einen ganzen Kern. Ohne Limit zeigt `MEM USAGE / LIMIT` den gesamten RAM der VM an, nicht ein Container-Limit.

### 6.2 Messwerte und Limits

| Service | Leerlauf (CPU / RAM) | unter Last (CPU / RAM) | Limit CPU | Limit RAM | Begründung | Status |
|---|---|---|---|---|---|---|
| `db` | 0.00 % / 40.07 MiB (eigene Messung, ohne Limit; Fremdmessung Person 5: 2.86 % / 80.83 MiB) | 98.74 % / 84.76 MiB (ohne Limit), 50.84 % / 52.72 MiB (mit Limit) | 0.50 (Vorschlag) | 256M (Vorschlag) | Ohne Limit nutzte die Testlast (`SELECT count(*) FROM generate_series(1,100000000)`, belegt einen ganzen Kern) bis zu 84.76 MiB RAM. 256M ist rund das Dreifache, mit Limit blieb der Wert bei 52.72 MiB und `OOMKilled=false`. 0.50 CPU begrenzt die Last auf einen halben Kern (gemessen 50.84 %). Der Service blieb funktionsfähig. Abstimmung mit Person 6 steht aus | eigene Messung (Einzeltest), Gesamtsystem offen |
| `api` | 0.02 % / 54.6 MiB (eigene Messung, mit Limit 0.5 CPU / 256M, 3 PIDs, nach etwa 1.5 Minuten) | nicht gemessen (kein Gesamtsystem) | 0.50 (`deploy.resources.limits`) | 256M | Annahme von Person 4: Flask mit 2 gunicorn-Workern braucht etwa 60–80 MB RAM und im Normalbetrieb unter 10 % CPU. Der Leerlaufwert von 54.6 MiB liegt in dieser Grössenordnung. Das Limit gibt Reserve und verhindert, dass ein Fehler in der API den ganzen Host auslastet. Gesetzt wurde es im Einzeltest mit `--memory 256m --cpus 0.5`, es entspricht der Angabe von Person 4. `OOMKilled=false`, `Exit=0` | Leerlauf gemessen, Last offen |
| `frontend` | nicht gemessen | nicht gemessen | – | – | Frontend von Person 3 lag nicht vor | offen |

Das API-Image `alpineservice/api:1.0.0` belegt 207 MB Speicherplatz (Inhalt 50.7 MB, `docker image ls`, Quelle: `evidence/api/S-API-01-unhealthy.png`, Person 4). Das ist Festplattenspeicher, nicht Arbeitsspeicher im Betrieb.

**Nachweise der eigenen Einzelmessungen (14.12.2026):** `evidence/monitoring/einzeltest-db-02-stats-leerlauf.txt`, `einzeltest-db-03-stats-last.txt`, `einzeltest-db-04-limits.txt` (`Memory=268435456 NanoCpus=500000000 OOMKilled=false Exit=0`), `einzeltest-db-06-stats-last-limit.txt` und für die API `einzeltest-api-01-health-limits.txt`.

**Limit zu klein (Einzeltest 15.12.2026, `evidence/monitoring/einzeltest-api-02-limit-zu-klein.txt`):** Die API wurde mit `--memory 20m --memory-swap 20m` gestartet. Nach wenigen Sekunden zeigte `docker inspect` `Status=exited`, `OOMKilled=true`, `Exit=137` und `Memory=20971520`. Das Log war leer. Die API braucht im Leerlauf 54.6 MiB, 20 MiB sind deutlich zu wenig. Das Limit von 256M liegt rund das Vierfache über dem Leerlaufwert.

**Einschränkungen:** Die Werte stammen aus Einzeltests auf der VM von Person 7 (Ubuntu 22.04.5, 3.778 GiB RAM), nicht aus dem Gesamtsystem. Die DB-Limits wurden über eine Override-Datei ausserhalb des Repos gesetzt (nur zum Test, die Datei gehört nicht ins Repo). Die DB wurde mit `compose.db-test.yaml` (`postgres:17.12-alpine`) getestet. Die Messung von Person 5 ist ein Einzelwert und dient nur als Vergleich. Massgebend sind am Schluss die Messungen im Gesamtsystem (`evidence/monitoring/02-stats-leerlauf.txt`, `03-stats-last.txt`, `04-stats-nach-limit.txt`).

## 7. Betriebsanleitung

Alle Befehle im Terminal der Ubuntu-VM, im Projektordner (dort, wo `compose.yaml` liegt). `sudo` ist nicht nötig, wenn der Benutzer in der Gruppe `docker` ist. Der Projektordner ist ein Docker-Host-Terminal, **nicht** ein Container.

### 7.1 Voraussetzungen vor dem ersten Start

1. Repository klonen und in den Ordner wechseln.
2. `.env` aus der Vorlage erstellen: `cp .env.example .env`.
3. Secret-Dateien im Ordner `secrets/` anlegen. Sie liegen bewusst nicht im Repository. Welche Dateien nötig sind, steht in der `compose.yaml` unter `secrets:`. Die endgültigen Dateinamen stehen in der fertigen `compose.yaml` (noch nicht vorhanden). Aktuell weichen die Namen in den Teamdokumenten voneinander ab (`db_password`/`db_app_password` in `05`, `db_admin_password`/`db_api_password` in `02`).
   ```bash
   mkdir -p secrets
   openssl rand -hex 32 > secrets/api_key.txt     # API-Key (aus 04-api.md)
   # DB-Passwörter analog, Namen laut compose.yaml; Passwörter nie in Chat oder Git
   chmod 644 secrets/*.txt                        # lesbar für die Non-Root-Benutzer in den Containern
   ```

### 7.2 Starten

| Schritt | Befehl | Erwartung |
|---|---|---|
| Syntax prüfen | `docker compose config` | ausgegebene, aufgelöste Konfiguration, kein Fehler |
| Bauen | `docker compose build` | Images werden gebaut, z. B. `alpineservice/api:1.0.0` |
| Starten | `docker compose up -d` | Services «Started» oder «Healthy» |
| Status | `docker compose ps` | alle `running`, nach einigen Sekunden `healthy` |
| Funktion | `curl -i http://localhost:<Host-Port>/` | HTTP 200 vom Frontend (Port nicht festgelegt) |

### 7.3 Stoppen, Neustarten

| Aktion | Befehl | Wirkung |
|---|---|---|
| Alle anhalten | `docker compose stop` | Container angehalten, bleiben bestehen, Daten bleiben |
| Wieder starten | `docker compose start` | angehaltene Container laufen weiter |
| Einen Service neu starten | `docker compose restart <service>` | Neustart, Daten im Volume bleiben |
| Alles neu starten | `docker compose restart` | wie oben für alle Services |

Hinweis: `api` und `db` haben `restart: unless-stopped`. Docker startet sie nach einem Absturz oder nach einem Neustart des Docker-Dienstes automatisch wieder, ausser man hat sie selbst mit `docker compose stop` angehalten.

### 7.4 Aktualisieren (Update)

Vorgehen nach `04-api.md`, Abschnitt 8:

1. Version erhöhen (Image-Tag in der `compose.yaml`, z. B. `1.0.0` → `1.0.1`).
2. `docker compose build <service>`
3. `docker compose up -d <service>` – ersetzt nur den geänderten Container.
4. Kontrolle: `docker compose ps` und `curl http://localhost:<Host-Port>/api/...`. `/health` zeigt die neue Version im Feld `version`.

Vor einem Update der Datenbank zuerst ein Backup erstellen (Abschnitt 7.5).

### 7.5 Backup und Restore

Quelle: `05-datenbank-persistenz.md`. Beide Skripte im Repo-Hauptordner ausführen.

| Aktion | Befehl | Ergebnis |
|---|---|---|
| Backup | `./database/backup.sh` | Datei `backups/alpine_<Datum>.sql` (mit `pg_dump --clean --if-exists`) |
| Restore | `./database/restore.sh backups/<datei>.sql` | Daten werden wiederhergestellt, auch auf bestehender DB |

Funktionsweise (Skripte von Person 5, gelesen): Beide Skripte führen `docker compose exec -T db sh -c '…'` aus. `backup.sh` ruft darin `pg_dump --clean --if-exists` auf und leitet die Ausgabe in die Datei `backups/alpine_<Datum>_<Uhrzeit>.sql` um. `restore.sh` liest die angegebene Datei in `psql` ein und bricht beim ersten SQL-Fehler ab. Daraus folgt:

- Der Container `db` muss **laufen**, sonst scheitern beide Skripte (belegt am 15.12.2026, `evidence/monitoring/einzeltest-db-07-backup-fehlerfaelle.txt`).
- Die Skripte müssen im **Repo-Hauptordner** gestartet werden, und dort muss eine `compose.yaml` liegen, weil sie `docker compose` ohne `-f` aufrufen.
- Ohne Argument bricht `restore.sh` mit der Meldung zum Aufruf ab (belegt am 15.12.2026, Exit-Code 1).

**Achtung beim Restore:** Das Backup enthält `DROP TABLE` und `CREATE TABLE` (wegen `--clean --if-exists`). Ein Restore ersetzt die aktuellen Tabellen durch den Stand der Sicherung. Daten, die nach dem Backup geschrieben wurden, gehen verloren. Vor einem Restore auf einem System mit wichtigen Daten deshalb zuerst ein neues Backup erstellen. Belege von Person 5 (09.12.2026): `evidence/datenbank/06-backup.txt` (Datei `alpine_2026-12-09_122822.sql`, 2918 Bytes) und `evidence/datenbank/08-restore.txt` (Ausgabe endet mit «Restore abgeschlossen aus: backups/alpine_2026-12-09_122822.sql»).

Der Ordner `backups/` ist in `.gitignore`.

**Eigener Test (14.12.2026, Einzeltest mit `compose.db-test.yaml`):** `evidence/monitoring/einzeltest-db-05-backup-restore.txt`. Ablauf: Backup `alpine_2026-12-14_112948.sql` (2902 Bytes) erstellt, danach alle Zeilen in `items` gelöscht (`DELETE 3`, Anzahl 0). Der Restore meldete «Restore abgeschlossen aus: backups/alpine_2026-12-14_112948.sql», danach waren wieder 3 Zeilen vorhanden, auch die selbst eingefügte Zeile `esma-test`. Damit sind Backup und Restore für Kriterium 7 (Wiederherstellung) von Person 7 selbst nachgewiesen. Gesamtsystem: nicht getestet (geplanter Nachweis `evidence/monitoring/05-backup-restore.txt`).

**Fehlerfälle (Einzeltest 15.12.2026, `evidence/monitoring/einzeltest-db-07-backup-fehlerfaelle.txt`):**

- `restore.sh` ohne Dateiname: Meldung `Aufruf: ./database/restore.sh backups/DATEINAME.sql`, Exit-Code 1.
- `backup.sh` bei gestopptem Container `db`: Meldung `service "db" is not running`, Exit-Code 1.
- **Dabei blieb eine leere Datei (0 Bytes) in `backups/` zurück** (`alpine_2026-12-15_105337.sql`), obwohl das Backup gescheitert war. Folge für den Betrieb: Nach jedem Backup die Dateigrösse prüfen (`ls -l backups/`). Eine Datei mit 0 Bytes ist kein Backup und darf nicht für einen Restore verwendet werden. Siehe offener Punkt 15.

### 7.6 Kontrollierter Abbau

| Ziel | Befehl | Was bleibt? |
|---|---|---|
| Container und Netze entfernen, Daten behalten | `docker compose down` | Volume `db_data` bleibt, Daten erhalten |
| Alles entfernen inkl. Daten | `docker compose down -v` | **Volumes werden gelöscht, Daten sind weg.** Nur nach Backup oder in der Testumgebung. |
| Images entfernen | `docker compose down --rmi local` | selbst gebaute Images werden gelöscht |

Reihenfolge für den kontrollierten Abbau: Backup erstellen → `docker compose down` → prüfen mit `docker ps -a`, `docker network ls`, `docker volume ls`.

### 7.7 Sicherheitsvorgaben, die den Betrieb betreffen

Quelle: `02-netzwerk-sicherheit.md` (Person 2). Die Werte gelten, bis die fertige `compose.yaml` etwas anderes zeigt (Kontrolle mit der fertigen `compose.yaml` steht aus).

| Vorgabe | Folge für Betrieb und Fehlersuche |
|---|---|
| Nur ein Port am Host (`80 → 8080` laut Person 2) | API (5000) und DB (5432) sind von der VM aus nicht per `curl` erreichbar. Prüfung mit `docker compose exec`. Beim Test `ss -tulpn` darf nur der Frontend-Port erscheinen. |
| `backend-net` ist `internal: true` | `api` und `db` haben dort keinen Internetzugang. Ein fehlschlagender `ping 8.8.8.8` in `db` ist gewollt. |
| Non-Root-Betrieb | `frontend` als `nginx`, `api` als `appuser`, `db` als `postgres` (UID 70). Dateien, die ein Service lesen muss, brauchen passende Rechte (Secrets: `chmod 644`). |
| `read_only: true` mit `tmpfs` | Schreiben ist nur in den freigegebenen Pfaden möglich (laut Person 2: `frontend` `/tmp` und `/var/cache/nginx`, `api` `/tmp`, `db` das Volume und `/var/run/postgresql`). Sonst Meldung «Read-only file system». |
| `cap_drop: [ALL]`, `no-new-privileges` | Im Container lassen sich keine Rechte ausweiten, zum Beispiel keine Pakete nachinstallieren. Die Analyse läuft von der VM aus (`docker logs`, `docker inspect`, `docker stats`). |
| Passwörter als Docker Secrets | Sie liegen als Dateien unter `/run/secrets/<name>` und erscheinen nicht in `docker inspect`. Bei Anmeldeproblemen die Secret-Datei prüfen, nicht die Umgebungsvariablen. |
| Feste Image-Tags, kein `latest` | Ein Update ist immer eine Änderung des Tags in der `compose.yaml`. |

**Eigene Prüfung der DB-Ports (Einzeltest 15.12.2026, `compose.db-test.yaml`, `evidence/monitoring/einzeltest-db-08-ports.txt`):** `docker port` zeigt nichts, `ss` zeigt keinen Listener auf Port 5432, ein Verbindungsversuch auf `127.0.0.1:5432` endet mit `Connection refused`. Die DB veröffentlicht also keinen Port am Host. Gesamtsystem: nicht geprüft (Kontrolle mit der fertigen `compose.yaml`, auch für Frontend und API).

## 8. Befehlsübersicht für Betrieb und Fehleranalyse

| Zweck | Befehl |
|---|---|
| Status aller Services | `docker compose ps` |
| Alle Container (auch gestoppte) | `docker ps -a` |
| Ressourcen einmalig | `docker stats --no-stream` |
| Logs eines Services | `docker compose logs --tail 50 <service>` |
| Logs eines einzelnen Containers (ohne Compose, z. B. Einzeltest mit `docker run`) | `docker logs <container>` |
| Logs live | `docker compose logs -f` |
| Health-Status | `docker inspect --format '{{.State.Health.Status}}' <container>` |
| Health-Verlauf | `docker inspect --format '{{json .State.Health}}' <container>` |
| Limits prüfen | `docker inspect --format '{{.HostConfig.Memory}} {{.HostConfig.NanoCpus}}' <container>` |
| Abbruch wegen RAM? | `docker inspect --format '{{.State.OOMKilled}} {{.State.ExitCode}}' <container>` |
| Neustart-Zähler | `docker inspect --format 'Status={{.State.Status}} RestartCount={{.RestartCount}}' <container>` |
| Backup-Datei prüfen | `ls -l backups/` (Grösse grösser als 0 Bytes) |
| Netze | `docker network ls`, `docker network inspect <netz>` |
| Volumes | `docker volume ls` |
| Docker-Speicher | `docker system df` |
| Offene Ports am Host | `ss -tulpn` |
| Test im Container | `docker compose exec <service> <befehl>` (bei Shell: `sh`, Verlassen mit `exit`) |
| API prüfen | `curl -i http://localhost:<Host-Port>/api/items` |
| Konfiguration validieren | `docker compose config` |
| VM-Ressourcen | `free -h`, `df -h`, `htop` |

## 9. Nachweise (Evidence)

Die Nachweise werden wie bei Person 5 (`evidence/datenbank/*.txt`) als Textdateien gespeichert. Die Ausgabe eines Befehls wird mit `tee` angezeigt und zugleich in die Datei geschrieben, mit Datum in der ersten Zeile, zum Beispiel:

```bash
(date; docker compose ps) | tee evidence/monitoring/01-healthchecks.txt
```

Bei Bedarf kommt zusätzlich ein Screenshot dazu.

**Bereits vorhanden (Einzeltests vom 14.12.2026, Person 7):**

| Datei | Inhalt |
|---|---|
| `evidence/monitoring/einzeltest-db-01-health.txt` | DB `healthy`, Healthcheck-Konfiguration |
| `evidence/monitoring/einzeltest-db-02-stats-leerlauf.txt` | DB im Leerlauf: 0.00 % CPU, 40.07 MiB |
| `evidence/monitoring/einzeltest-db-03-stats-last.txt` | DB unter Last ohne Limit: 98.74 % CPU, 84.76 MiB |
| `evidence/monitoring/einzeltest-db-04-limits.txt` | DB mit Limit 0.5 CPU / 256M, `OOMKilled=false` |
| `evidence/monitoring/einzeltest-db-05-backup-restore.txt` | Backup, Daten gelöscht, Restore, Kontrolle |
| `evidence/monitoring/einzeltest-db-06-stats-last-limit.txt` | DB unter Last mit Limit: 50.84 % CPU, 52.72 MiB |
| `evidence/monitoring/einzeltest-api-01-health-limits.txt` | API: `(healthy)`, `/health` 200, `/ready` 503 ohne DB, Limits, `appuser`, Log |
| `evidence/monitoring/einzeltest-api-02-limit-zu-klein.txt` | API mit 20 MB Limit: `OOMKilled=true`, Exit 137 (15.12.2026) |
| `evidence/monitoring/einzeltest-db-07-backup-fehlerfaelle.txt` | `restore.sh` ohne Argument, `backup.sh` bei gestoppter DB, 0-Byte-Datei (15.12.2026) |
| `evidence/monitoring/einzeltest-db-08-ports.txt` | DB ohne Host-Port (15.12.2026) |
| `evidence/fehlersuche/uebung-01-falsches-passwort.txt` | Übung: falsches DB-Passwort, DB bleibt `healthy`, Log zeigt `FATAL` (15.12.2026) |
| `evidence/fehlersuche/uebung-02-neustartverhalten.txt` | Übung: `docker kill` startet nicht neu, Absturz im Container startet neu (15.12.2026) |

**Nicht erstellt (Gesamtsystem, weil `compose.yaml` von Person 6 und Frontend von Person 3 nicht vorlagen):**

| Datei | Inhalt |
|---|---|
| `evidence/monitoring/01-healthchecks.txt` | `docker compose ps` mit allen `healthy` |
| `evidence/monitoring/02-stats-leerlauf.txt` | `docker stats` im Leerlauf |
| `evidence/monitoring/03-stats-last.txt` | `docker stats` unter Last |
| `evidence/monitoring/04-stats-nach-limit.txt` | `docker stats` mit gesetzten Limits |
| `evidence/monitoring/05-backup-restore.txt` | Backup und Restore im Betrieb |
| `evidence/monitoring/06-logs.txt` | Logauszug (Start, Zugriff, Fehler) |
| `evidence/fehlersuche/` | Nachweise zur Störung (siehe `stoerungsprotokoll.md`) |

**Nachweise anderer Personen, auf die diese Doku verweist** (nicht kopieren, nur referenzieren):

| Datei | Von | Verwendet in |
|---|---|---|
| `evidence/api/A10-healthcheck-healthy.png` | Person 4 | Abschnitt 4 (Healthchecks) |
| `evidence/api/A9-db-ausfall.png` | Person 4 | Abschnitt 4, `troubleshooting.md` (503), `stoerungsprotokoll.md` |
| `evidence/api/S-API-01-unhealthy.png` | Person 4 | `stoerungsprotokoll.md` (Beispiel S-API-01), Abschnitt 6.2 (Image-Grösse) |
| `evidence/datenbank/01-compose-ps.txt` | Person 5 | Abschnitt 4 (DB `healthy`) |
| `evidence/datenbank/03-persistenz-restart.txt`, `04-persistenz-down-up.txt` | Person 5 | Abschnitt 7.3 und 7.6 (Daten bleiben nach Neustart und `down` ohne `-v`) |
| `evidence/datenbank/06-backup.txt`, `08-restore.txt` (dazu `07`, `09`) | Person 5 | Abschnitt 7.5, `stoerungsprotokoll.md` Abschnitt 7 |

## 10. Offene Punkte (vor Abgabe klären)

| Nr | Punkt | Mit wem |
|---|---|---|
| 1 | Host-Port: 80 oder 8080? | Person 2, 3, 6 |
| 2 | Secret-Namen und DB-Admin-Benutzer vereinheitlichen. Person 4 und 5 stimmen überein (`db_app_password`, `api_key`), Person 2 beschreibt `db_api_password` und `db_admin_password`. Admin-Benutzer: `postgres` (Person 5) oder `postgres_admin` (Person 2). | Person 2, 5, 6 |
| 3 | DB-Image-Tag: `17-alpine` (Person 2) oder `17.12-alpine` (Person 5, `05-datenbank-persistenz.md`). Der Nachweis `evidence/datenbank/01-compose-ps.txt` von Person 5 zeigt selbst `postgres:17-alpine`. | Person 2, 5 |
| 4 | Healthcheck und Logs des Frontends | Person 3 |
| 5 | Limits für alle drei Services nach Messung | Person 6 |
| 6 | Logrotation | Person 6 |
| 7 | Die Backup-Skripte rufen `docker compose` ohne `-f` auf: Die `compose.yaml` muss im Repo-Hauptordner liegen | Person 6 |
| 8 | Das DB-Snippet von Person 5 enthält weder `cap_drop`/`no-new-privileges` noch `internal: true` für `backend-net`. Das Sicherheitskonzept (Person 2) verlangt beides, und die Sicherheitstests T4 und T8 würden sonst scheitern. | Person 2, 5, 6 |
| 9 | Das Sicherheitstestprotokoll T1–T11 in `02-netzwerk-sicherheit.md` hat noch keine Ergebnisse (Status ☐, «Durchführung am ___.12.2026»). Überschneidungen mit den Prüfungen von Person 7 (Ports, Non-Root, read-only) im Gesamttest abstimmen, damit die Nachweise nicht doppelt entstehen. | Person 2 |
| 10 | Der Dockerfile-Auszug in `02-netzwerk-sicherheit.md` (4.6) zeigt `CMD` ohne `--access-logfile -` und ohne `HEALTHCHECK`. Massgebend ist `api/Dockerfile` von Person 4. | Person 2, 4 |
| 11 | Testumgebung: Das physische Schema beschreibt die VM von Person 5 (Ubuntu 26.04.1, IP 192.168.217.100). Die eigene VM von Person 7 hat Ubuntu 22.04.5 mit gleicher Docker- und Compose-Version. Bei Messungen die Umgebung angeben. | Person 1, 2 |
| 12 | Verhalten der API bei fehlendem oder falschem Secret: Der Einzeltest ohne `api_key` zeigt beim Start die Warnung «Kein API_KEY gesetzt: schreibende Endpunkte sind NICHT geschützt» (zweimal, je Worker). Offen: Verhalten bei falschem DB-Passwort. Im Gesamttest muss das Secret `api_key` gesetzt sein, sonst sind schreibende Endpunkte ungeschützt. | Person 4, 6 |
| 13 | Die zentrale `compose.yaml` im Branch `main` (Commit `96b01f5` «Add central Docker Compose file», Autor `kurkirman`, 14.12.2026, vermutlich Person 6) enthält zurzeit nur den Service `db` (inhaltlich wie `compose.db-test.yaml`), also noch weder `api` noch `frontend`, keine Ports, keine Limits und kein `internal` für `backend-net`. Sie liegt nicht in `dev`. Die vollständige Datei steht aus (Gesamttest erst danach). | Person 6 |
| 14 | `/ready` brauchte im Einzeltest ohne auflösbaren DB-Namen etwa 15 s bis zur Antwort 503 (siehe Abschnitt 4). Prüfen, ob die Dauer im Gesamtsystem kürzer ist, und ob ein kürzerer `connect_timeout` sinnvoll ist. | Person 4 |
| 15 | `backup.sh` hinterlässt bei einem Fehler (DB gestoppt) eine leere Datei in `backups/`. Vorschlag: zuerst in eine temporäre Datei schreiben und erst bei Erfolg umbenennen, oder die Datei bei Fehler löschen. Nachweis: `einzeltest-db-07-backup-fehlerfaelle.txt`. | Person 5 |
