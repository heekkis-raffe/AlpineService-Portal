# Testkonzept – AlpineService-Portal

## 1. Ziel

Ziel des Testkonzepts ist es, die korrekte Funktion und das Zusammenspiel der Container und Dienste des AlpineService-Portals zu überprüfen.

## 2. Testumgebung

Die Tests werden in einer Docker-Compose-Umgebung durchgeführt.

Verwendete Komponenten:

- Docker
- Docker Compose
- PostgreSQL 17.12 Alpine
- Frontend und API (nach deren Integration)

## 3. Testfälle

| Test | Erwartung | Ergebnis | Nachweis | Verantwortlich |
|---|---|---|---|---|
| Compose-Konfiguration prüfen | Keine Konfigurationsfehler | Offen | Terminal-Ausgabe | Person 6 |
| Datenbankcontainer starten | Container startet erfolgreich | Offen | `docker compose ps` | Person 6 |
| Healthcheck prüfen | Datenbank wird als gesund angezeigt | Offen | Containerstatus | Person 6 |
| Datenbankpersistenz prüfen | Daten bleiben nach Neustart erhalten | Offen | Datenbankabfrage | Person 6 |
| API-Datenbankverbindung prüfen | API verbindet sich mit `db:5432` | Offen | API-Logs | Person 4 |
| Frontend erreichbar machen | Benutzeroberfläche ist erreichbar | Offen | Browser-Screenshot | Person 3 |
| Secrets prüfen | Passwörter werden nicht öffentlich gespeichert | Offen | `.gitignore` und Konfiguration | Person 6 |

## 4. Durchführung

Die Konfiguration wird zunächst mit folgendem Befehl überprüft:

```bash
docker compose config
```

Danach werden die Images erstellt:

```bash
docker compose build
```

Die Container werden gestartet:

```bash
docker compose up -d
```

Der Status wird kontrolliert:

```bash
docker compose ps
```

Bei Fehlern werden die Logs untersucht:

```bash
docker compose logs
```

## 5. Nachweise

Die Testergebnisse und Screenshots werden im Verzeichnis `evidence/deployment/` gespeichert.

Zu dokumentieren sind insbesondere:

- Erfolgreiche Compose-Konfiguration
- Erfolgreicher Containerstart
- Status der Container
- Datenbank-Healthcheck
- Funktionierende Kommunikation zwischen den Diensten

## 6. Aktueller Teststatus

Die Datenbank-Konfiguration und die Initialisierungsskripte wurden geprüft.

Die vollständigen Integrationstests können erst nach Integration der weiteren Dienste durchgeführt werden.

Die offenen Tests werden nach Abschluss der Integration ausgeführt und dokumentiert.

## 7. Verantwortlichkeit

Person 6 – Deployment und Container-Images.
