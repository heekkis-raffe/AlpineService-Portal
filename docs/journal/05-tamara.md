# Arbeitsjournal Person 5 – Datenbank & Persistenz

**Name:** Tamara Trajkova · **Rolle:** Person 5, Datenbank & Persistenz · **Branch:** `feature/db-persistenz`

## 07.12.2026 (Dauer: [x] h)
**Aufgabe:** Arbeitsumgebung (Ubuntu-VM) einrichten.

**Was habe ich gemacht?**
- Docker und Git auf der Ubuntu-VM eingerichtet und mit `hello-world` getestet.
- SSH-Zugang vom Windows-PC in die VM eingerichtet und auf eine feste IP umgestellt.

**Ergebnis:** VM bereit, Docker 29.1.3 und Compose 2.40.3 laufen.

**Probleme / Lösung:** Die VM bekam per DHCP wechselnde IPs. Lösung: feste IP `192.168.217.100` (NAT-Netz).

## 08.12.2026 (Dauer: [x] h)
**Aufgabe:** GitHub einrichten und Datenbankstruktur vorbereiten.

**Was habe ich gemacht?**
- Repository geklont, Branch `feature/db-persistenz` erstellt.
- Ordner `database/`, `docs/`, `evidence/` angelegt.
- SQL-Schema, Backup- und Restore-Skript und `compose-db-snippet.yaml` vorbereitet.

**Ergebnis / Commit:** Dateien auf GitHub gepusht.

**Nächster Schritt:** Abstimmung mit Person 6 wegen compose.yaml, PostgreSQL testen.

## 09.12.2026 (Dauer: [x] h)
**Aufgabe:** Datenbank einrichten und testen.

**Was habe ich gemacht?**
- Benutzer `api_user` mit minimalen Rechten per `01-user.sh` angelegt.
- Docker Secrets (`db_password`, `db_app_password`) eingerichtet, keine Passwörter im Repo.
- Schema mit Tabelle `items` und Beispieldaten (`02-schema.sql`), Volume `db_data`, Healthcheck.
- Tests: Persistenz (`restart` und `down`/`up`), Backup/Restore, Sicherheit (Port nicht offen, Prozess als UID 70, `DROP`/`CREATE` verweigert).

**Ergebnis / Nachweis:** DB läuft `healthy`; Nachweise in `evidence/datenbank/01–10`.

**Probleme / Lösung:**
- Im ersten Entwurf wurde `api_user` nur mit `GRANT` benutzt, aber nie angelegt. Lösung: `01-user.sh` mit `CREATE ROLE`.
- Backup-Skript überschrieb immer dieselbe Datei und der Restore scheiterte auf bestehender DB. Lösung: Zeitstempel im Dateinamen und `pg_dump --clean --if-exists`.
- `git push` wurde abgelehnt («fetch first»). Lösung: `git pull --no-rebase`, Merge, Konfliktmarkierungen in Doku und Journal bereinigt.

## [TT.12.]2026 (Dauer: [x] h)
**Aufgabe:** Pull Request, README und zusätzliche Tests.

**Was habe ich gemacht?**
- Pull Request #3 «Datenbank & Persistenz (Person 5)» erstellt, Review bei Person 1 angefragt.
- README-Abschnitt zur Datenbank geschrieben.
- Test 11: Login von `api_user` über das Netzwerk (richtiges Passwort klappt, falsches scheitert).
- Test 12: `docker stats` gemessen (ca. 81 MiB RAM, 2,9 % CPU) und Person 7 für die Limits gemeldet.

**Ergebnis / Nachweis:** `evidence/datenbank/11-netzwerk-login.txt`, `12-docker-stats.txt`, PR #3.

**Nächster Schritt:** Gesamtsystem mit compose.yaml von Person 6 und API von Person 4 testen, Demo üben.
