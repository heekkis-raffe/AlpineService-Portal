# Arbeitsjournal – API-Service: Okubay Mebrahtom

> Zeiten und Ergebnisse während der Prüfung selbst eintragen.

| Datum/Zeit | Aufgabe | Was habe ich gemacht? | Ergebnis / Commit | Probleme / Nächster Schritt |
|---|---|---|---|---|
| 0:00–0:30 | Planung | Rolle API übernommen, Endpunkte mit P3 und Tabelle `items` + `api_user` mit P5 abgestimmt | Endpunktliste an P3, SQL an P5 | |
| | API-Code | Flask-API mit CRUD, /health, Fehlerbehandlung 400/401/404/413/503 | Commit `api: CRUD-Endpunkte und Fehlerbehandlung` | |
| | Authentifizierung | API-Key für Schreibzugriffe, Secrets eingebunden | Commit `api: API-Key-Authentifizierung über Docker Secret` | |
| | Dockerfile | fest versioniertes slim-Image, Non-Root, Healthcheck, gunicorn | Commit `api: Dockerfile mit Non-Root und Healthcheck` | |
| | Tests | pytest + api-tests.sh, DB-Ausfall getestet | Commit `test: API-Tests`, evidence/api/ | |
| | Doku | docs/04-api.md, README-Abschnitt API, Testkonzept-Zeilen | Commit `docs: API-Dokumentation` | |
| | Störungsanalyse S-API-01 | Container war `unhealthy`: /health wartete auf DB-Timeout. /health ohne DB, neuer Endpunkt /ready | Commit `api: Healthcheck ohne DB-Abhängigkeit, Readiness-Endpunkt /ready` | Retest: healthy ✅ |
