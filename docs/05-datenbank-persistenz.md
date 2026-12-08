Person 5 – Datenbank & Persistenz
Ziel
Bereitstellung einer PostgreSQL-Datenbank für den API-Service.

Verwendete Technologie
PostgreSQL
Docker
Docker Volume
Datenbank
Datenbankname:

alpine
Servicename:

db
Port:

5432 (nur intern)
Netzwerk:

backend-net
Tabelle items
Die API verwendet folgende Tabelle:

id
name
description
created_at
Benutzer und Berechtigungen
Der Benutzer api_user erhält folgende Rechte:

SELECT
INSERT
UPDATE
DELETE
Nächste Arbeiten
Volume konfigurieren
Persistenz testen
Backup-Skript erstellen
Restore-Skript erstellen
