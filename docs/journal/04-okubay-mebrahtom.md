# Arbeitsjournal – API-Service: Okubay Mebrahtom

> Zeiten und Ergebnisse während der Prüfung selbst eintragen.

| Datum/Zeit | Aufgabe | Was habe ich gemacht? | Ergebnis / Commit | Probleme / Nächster Schritt |
|---|---|---|---|---|
| 07.12.2026 | Planung | Rolle API übernommen, Endpunkte mit P3 und Tabelle `items` + `api_user` mit P5 abgestimmt | Endpunktliste an P3, SQL an P5 | |
| 08.12.2026 | API-Code | Flask-API mit CRUD, /health, Fehlerbehandlung 400/401/404/413/503 | Commit `api: CRUD-Endpunkte und Fehlerbehandlung` | |
| | Authentifizierung | API-Key für Schreibzugriffe, Secrets eingebunden | Commit `api: API-Key-Authentifizierung über Docker Secret` | |
| | Dockerfile | fest versioniertes slim-Image, Non-Root, Healthcheck, gunicorn | Commit `api: Dockerfile mit Non-Root und Healthcheck` | |
| | Tests | pytest + api-tests.sh, DB-Ausfall getestet | Commit `test: API-Tests`, evidence/api/ | |
| | Doku | docs/04-api.md, README-Abschnitt API, Testkonzept-Zeilen | Commit `docs: API-Dokumentation` | |
| | Störungsanalyse S-API-01 | Container war `unhealthy`: /health wartete auf DB-Timeout. /health ohne DB, neuer Endpunkt /ready | Commit `api: Healthcheck ohne DB-Abhängigkeit, Readiness-Endpunkt /ready` | Retest: healthy ✅ |
| 08.12.2026 | Umgebung | Python 3.12, WSL und Docker Desktop installiert; Netzwerksperre (Socket-Fehler) durch Wiederholen umgangen | Docker läuft, hello-world ✅ | – |
| 08.12.2026 | Git/GitHub | Branch `feature/person-4-api` auf `origin/dev` rebased, `.gitignore`-Konflikt gelöst, Push, README-Abschnitt | Pull Request #1 nach `dev`, Review: Trinity | Merge durch Person 1 |
| 08.12.2026 | Test mit DB | Test-DB `postgres:16-alpine` im eigenen Netz, CRUD + 401 + 404 + DB-Ausfall getestet | A1–A3, A5–A10 ✅, Screenshots in evidence/api/ | SQL an Tamara (P5) geschickt; A4/A11 im Gesamttest |
| 09.12.2026 | Abstimmung DB | Vorgaben von Tamara (P5) übernommen: User `api_user`, Passwort aus Secret `db_app_password` | compose-Snippet + Doku angepasst | Kevin (P6) übernimmt Snippet |
