Person 5 – Datenbank & Persistenz
Ziel
Bereitstellung einer PostgreSQL-Datenbank für den API-Service.


Verwendete Technologie

- PostgreSQL
- Docker
- Docker Volume

Datenbank
Datenbankname: alpine

Servicename:

db
Port: 5432 (nur intern)
Netzwerk: backend-net

Tabelle items
Die API verwendet folgende Tabelle:

- id
- name
- description
- created_at

Benutzer und Berechtigungen
Der Benutzer api_user erhält folgende Rechte:

SELECT
INSERT
UPDATE
DELETE

Nächste Arbeiten

- Volume konfigurieren
- Persistenz testen
- Backup-Skript erstellen
- Restore-Skript erstellen

Absprachen mit Person 2

Image: postgres:17-alpine
Netzwerk: backend-net
Volume: db_data
Keine veröffentlichten Ports
Docker Secrets für Passwörter
api_user mit Minimalrechten


Absprachen mit Person 4
Datenbank: alpine
Servicename: db
Port: 5432
Tabelle: items
API-Benutzer: api_user
