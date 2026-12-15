# Journal – Person 6: Deployment & Container-Images

## Bisherige Arbeiten

Im Rahmen meiner Aufgabe als Person 6 habe ich mit der Integration und Dokumentation der Docker-Deployment-Umgebung begonnen.

Folgende Arbeiten wurden durchgeführt:

- Zentrale `compose.yaml` im Hauptverzeichnis erstellt.
- PostgreSQL-Dienst mit dem Image `postgres:17.12-alpine` integriert.
- Datenbank-Volume `db_data` und Netzwerk `backend-net` definiert.
- Docker Secrets für Datenbankpasswörter konfiguriert.
- Datenbank-Initialisierungsskripte `01-user.sh` und `02-schema.sql` geprüft.
- `.gitignore` auf den Schutz lokaler Secrets und Backups geprüft.
- Deployment-Dokumentation `docs/06-deployment.md` erstellt.
- Installationsanleitung `docs/installation.md` erstellt.
- Testkonzept `docs/testkonzept.md` erstellt.

## Erkenntnisse

Die Datenbank wird über ein internes Docker-Netzwerk angesprochen. Die Zugangsdaten werden über lokale Secret-Dateien bereitgestellt.

Die Datenbank verwendet ein persistentes Volume, damit gespeicherte Daten nach einem Neustart erhalten bleiben.

## Noch offene Arbeiten

- Dockerfiles der anderen Teammitglieder integrieren.
- Frontend und API in die zentrale Compose-Datei aufnehmen.
- Compose-Konfiguration mit Docker validieren.
- Container erstellen und starten.
- Netzwerk- und Funktionstests durchführen.
- Testergebnisse und Screenshots im Ordner `evidence/deployment/` dokumentieren.
- Deployment-Dokumentation nach Abschluss der Tests aktualisieren.

## Fazit

Die grundlegende Deployment-Struktur und die zugehörige Dokumentation wurden vorbereitet. Die vollständige Integration und die praktischen Tests erfolgen nach Abschluss der Arbeiten der anderen Teammitglieder.

**Verantwortlich:** Person 6 – Deployment & Container-Images.
