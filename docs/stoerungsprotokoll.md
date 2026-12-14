# Störungsprotokoll

**Projekt:** AlpineService Portal (LB3 Modul 169)
**Rolle:** Person 7 koordiniert und protokolliert, alle helfen bei der Analyse.
**Kriterium:** 7 – Fehlersuche und Wiederherstellung (10 P)

> Dieses Dokument enthält die Methode, die Checklisten und die leere Vorlage für die Störung, die die Lehrperson auslöst. Die Tabelle in Abschnitt 5 wird erst während der Störungsanalyse ausgefüllt. Es gibt hier noch keine erfundenen Ergebnisse.

---

## 1. Vorgehen

Die Analyse folgt dem Datenfluss, Schicht für Schicht:

`Client → frontend (Proxy) → api → db`

1. **Symptom festhalten:** Was genau ist zu sehen? Uhrzeit, Fehlermeldung, HTTP-Status, Screenshot.
2. **Zustand erfassen:** `docker compose ps`, Healthcheck-Status, offene Ports. Vergleich mit dem Netzwerkschema und der `compose.yaml`.
3. **Hypothesen sammeln:** Was könnte die Ursache sein? Pro Schicht mindestens eine Hypothese.
4. **Prüfschritte festlegen:** Pro Hypothese ein Befehl und das erwartete Ergebnis. Eine Hypothese nach der anderen prüfen.
5. **Ursache bestimmen:** Welche Hypothese wurde bestätigt, welche widerlegt?
6. **Korrektur durchführen:** Nur eine Änderung auf einmal und dokumentieren.
7. **Retest:** Vollständiger Test nach Abschnitt 4, nicht nur der eine Fehler.

Rollen: Person 7 leitet die Analyse und führt das Protokoll. Die jeweils zuständige Person hilft bei ihrem Service (Person 3 Frontend, Person 4 API, Person 5 Datenbank, Person 6 Compose, Person 2 Netz und Sicherheit).

## 2. Checkliste Erstdiagnose

Im Terminal der Ubuntu-VM, im Projektordner:

```bash
docker compose ps                                  # Status und Health aller Services
docker compose logs --tail 50                      # letzte Logzeilen aller Services
docker stats --no-stream                           # Ressourcen
docker network ls                                  # Netze vorhanden?
docker volume ls                                   # Volume db_data vorhanden?
ss -tulpn                                          # offene Ports am Host
curl -i http://localhost:<Host-Port>/              # Frontend
curl -i http://localhost:<Host-Port>/api/items     # Weg Proxy -> API -> DB
```

Pro Befehl: Ausgabe als Screenshot oder Text nach `evidence/fehlersuche/` speichern.

## 3. Schichtmodell: Wo sucht man bei welchem Symptom?

| Symptom | Verdächtige Schicht | Erster Befehl |
|---|---|---|
| Seite lädt nicht | Frontend oder Host-Port | `docker compose ps`, `docker compose logs frontend` |
| 502 Bad Gateway | Proxy → API | `docker compose ps api`, Nginx-Upstream prüfen |
| 503 bei `/api/...` | API → DB | `docker compose ps db`, `docker compose logs api`, `curl /ready` |
| 401 | API-Key | `cat -A secrets/api_key.txt` |
| 500 | API ↔ DB (Rechte, Tabelle) | `docker compose logs api` |
| Service `unhealthy` | Healthcheck des Services | `docker inspect --format '{{json .State.Health}}' <container>` |
| Service startet immer neu | Start-/Konfigurationsfehler | `docker compose logs --tail 50 <service>` |
| Daten weg | Volume, `down -v` | `docker volume ls`, Backup prüfen |

## 4. Vollständiger Retest nach jeder Korrektur

| Nr | Test | Befehl | Erwartung |
|---|---|---|---|
| R1 | Alle Services laufen | `docker compose ps` | alle `running`, `healthy` |
| R2 | API lebt | `docker compose exec api python -c "import urllib.request as u; print(u.urlopen('http://localhost:5000/health').read())"` | `{"status":"ok",...}` |
| R3 | API ↔ DB | gleicher Befehl mit `/ready` | `{"status":"ready","database":"up"}` |
| R4 | Lesen über Proxy | `curl -i http://localhost:<Host-Port>/api/items` | 200, Liste |
| R5 | Schreiben mit Key | `POST` mit Header `X-API-Key` | 201 |
| R6 | Schreiben ohne Key | `POST` ohne Header | 401 |
| R7 | Daten erhalten | `docker compose restart`, danach Daten prüfen | Daten vorhanden |
| R8 | Nur Einstiegspunkt offen | `ss -tulpn` | nur der Frontend-Port, nicht 5000 und nicht 5432 |
| R9 | Logs ohne neue Fehler | `docker compose logs --tail 50` | keine neuen Fehler |

## 5. Protokoll der Störung (Lehrperson)

| Feld | Inhalt |
|---|---|
| Störungs-ID | S-01 |
| Datum / Uhrzeit Beginn | `TODO` |
| Symptom | `TODO` (genau beschreiben, Screenshot: `evidence/fehlersuche/S01-01-symptom.png`) |
| Betroffene Services | `TODO` |
| Hypothesen | `TODO` (H1, H2, H3 …, pro Hypothese eine Zeile) |
| Prüfschritte | `TODO` (Befehl, Ergebnis, ob Hypothese bestätigt oder widerlegt) |
| Ursache | `TODO` |
| Korrekturmassnahme | `TODO` |
| Retest-Ergebnis | `TODO` (R1–R9, Screenshot: `evidence/fehlersuche/S01-05-retest.png`) |
| Uhrzeit Ende / Dauer | `TODO` |
| Beteiligte | `TODO` |
| Lehren für die Troubleshooting-Anleitung | `TODO` (Eintrag in `docs/troubleshooting.md` ergänzen) |

**Tabelle Hypothesen und Prüfschritte (pro Störung ausfüllen):**

| Nr | Hypothese | Prüfbefehl | Erwartung bei Zutreffen | Ergebnis | Status |
|---|---|---|---|---|---|
| H1 | `TODO` | `TODO` | `TODO` | `TODO` | bestätigt / widerlegt |
| H2 | `TODO` | `TODO` | `TODO` | `TODO` | bestätigt / widerlegt |

## 6. Bereits aufgetretene Störung (Beispiel aus dem Projekt)

Quelle: `docs/04-api.md` (Person 4). Diese Störung wurde beim Einzeltest der API gefunden und behoben. Sie dient als Muster für den Aufbau des Protokolls.

| Feld | Inhalt |
|---|---|
| ID | S-API-01 |
| Symptom | Container `api-test` nach 1 Minute `(unhealthy)`, obwohl der Prozess lief und `whoami` = `appuser` |
| Ursache | `/health` versuchte bei jedem Check eine DB-Verbindung zu `db`. Ohne DB dauerten Namensauflösung und Verbindungsversuch länger als das Healthcheck-Timeout (2–3 s). |
| Analyse | `docker ps` zeigte `unhealthy`, `docker inspect --format '{{json .State.Health}}' api-test` zeigte Timeouts |
| Korrektur | `/health` prüft nur noch den Prozess, neuer Endpunkt `/ready` für den DB-Status |
| Retest | Image neu gebaut, `docker ps` zeigt `(healthy)`, `/ready` ohne DB → 503, pytest grün |
| Belege | Symptom: `evidence/api/S-API-01-unhealthy.png`. Retest: `evidence/api/A10-healthcheck-healthy.png` und `evidence/api/A9-db-ausfall.png` (alle Person 4) |

Hinweis zur Beweislage: Der Screenshot `S-API-01-unhealthy.png` belegt nur das Symptom (`unhealthy` nach etwa einer Minute, `whoami` = `appuser`). Die Ursache stammt aus `04-api.md`. `TODO`: Ursache und die `docker inspect`-Ausgabe mit den Timeouts bei Person 4 bestätigen lassen.

Zusammenhang: Seit dieser Änderung bleibt die API bei einem DB-Ausfall `healthy` und antwortet auf `/api/items` mit 503. Das ist gewollt. Wer bei einem DB-Ausfall nach einem `unhealthy`-Zeichen der API sucht, findet es nicht, und der Hinweis liegt in `/ready` und im Log.

## 7. Wiederherstellung nach Datenverlust

Wenn Daten gelöscht oder beschädigt wurden (Kriterium 7, Wiederherstellung). Quelle: Backup- und Restore-Skripte von Person 5. Alle Befehle im Repo-Hauptordner auf der VM.

| Schritt | Befehl | Erwartung |
|---|---|---|
| 1. DB läuft? | `docker compose ps db` | `running`, `healthy` (sonst starten: `docker compose up -d db`) |
| 2. Sicherung wählen | `ls -l backups/` | Dateien `alpine_<Datum>_<Uhrzeit>.sql` |
| 3. Aktuellen Stand sichern (wenn die DB noch lesbar ist) | `./database/backup.sh` | Meldung «Backup erstellt: backups/…» |
| 4. Wiederherstellen | `./database/restore.sh backups/<datei>.sql` | Ausgabe mit `DROP TABLE`, `CREATE TABLE`, `COPY`, endet mit «Restore abgeschlossen aus: …» |
| 5. Daten prüfen | `docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT * FROM items;"'` | die erwarteten Datensätze |
| 6. Retest | Abschnitt 4 (R1–R9) | alles bestanden |

Vorbild für die Nachweise (Person 5, 09.12.2026): `evidence/datenbank/07-daten-geloescht.txt` (Daten weg), `08-restore.txt` (Restore), `09-restore-nachweis.txt` (Daten wieder da). Eigener Einzeltest (14.12.2026, `compose.db-test.yaml`): `evidence/monitoring/einzeltest-db-05-backup-restore.txt` (Backup, `DELETE 3`, Restore, 3 Zeilen wieder da). `TODO`: Ablauf im Gesamtsystem durchführen und unter `evidence/fehlersuche/` ablegen.
