# Gemeinsames Teamjournal – AlpineService Portal

## Projektinformationen
- Modul: 169
- Auftrag: LB3
- Teamgrösse: 7 Personen

## Arbeitsfortschritt

| Datum | Person | Aufgabe und Ergebnis |
|---|---|---|
| 07.12.2026 | Okubay | API geplant und Endpunkte mit dem Team abgestimmt. |
| 07.12.2026 | Tamara | Ubuntu-VM, Docker und Git eingerichtet. |
| 08.12.2026 | Martin | Netzwerk- und Sicherheitskonzept erstellt. |
| 08.12.2026 | Okubay | API mit CRUD-Funktionen und Fehlerbehandlung entwickelt. |
| 08.–09.12.2026 | Tamara | Datenbank, Benutzer, Secrets und Backup eingerichtet und getestet. |
| 12.–14.12.2026 | Esma | Monitoring-Dokumentation und Testnachweise erstellt. |

## Gemeinsame Entscheidungen

| Entscheidung | Ergebnis |
|---|---|
| Netzwerkaufteilung | Verwendung von `frontend-net` und `backend-net`. |
| Datenbank | PostgreSQL mit dem Datenbanknamen `alpine`. |
| Sicherheit | Passwörter werden über Docker Secrets bereitgestellt. |
| Datenbankzugriff | Die API verwendet den eingeschränkten Benutzer `api_user`. |

## Probleme und Lösungen

| Problem | Lösung / aktueller Stand |
|---|---|
| Unterschiedliche Netzwerknamen | Einheitliche Schreibweise mit Bindestrichen festgelegt. |
| Datenbankbenutzer fehlte | Benutzer `api_user` im Initialisierungsskript erstellt. |
| Backup wurde überschrieben | Zeitstempel für Backup-Dateien hinzugefügt. |
| Frontend und API fehlen in der zentralen Compose-Datei. | Integration ist noch offen. |
| Vollständiger Systemtest konnte nicht durchgeführt werden. | Einzeltests wurden dokumentiert. |

