# Arbeitsjournal Person 5 – Datenbank & Persistenz

## 08.12.2026

**Aufgabe:** GitHub einrichten und Datenbankstruktur vorbereiten.

**Was habe ich gemacht?**
- Repository geklont
- Branch feature/db-persistenz erstellt
- Datenbankordner erstellt
- SQL-Schema erstellt
- Backup- und Restore-Skripte erstellt
- compose-db-snippet.yaml vorbereitet

**Ergebnis / Commit:**
- feature/db-persistenz erstellt
- Dateien auf GitHub gepusht

**Probleme / Nächster Schritt:**
- Abstimmung mit Person 6 wegen compose.yaml
- PostgreSQL testen

## Übersicht

| Datum | Aufgabe | Was habe ich gemacht? | Ergebnis |
|---|---|---|---|
| 07.12. | Umgebung | Ubuntu-VM mit Docker und Git eingerichtet, SSH und feste IP konfiguriert | VM bereit |
| 08.12. | Repo | Branch `feature/db-persistenz`, Ordnerstruktur und Dateien angelegt | gepusht |
| 09.12. | Datenbank | `api_user`, Docker Secrets, Schema und Beispieldaten erstellt | DB startet `healthy` |
| 09.12. | Tests | Persistenz, Backup/Restore und Sicherheit getestet | Nachweise in `evidence/datenbank/` |
