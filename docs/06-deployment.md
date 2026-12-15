# 06 – Deployment und Container-Images

## 1. Ziel

Ziel des Deployments ist es, alle Komponenten des AlpineService-Portals in einer gemeinsamen Docker-Compose-Umgebung bereitzustellen.

Die Umgebung soll reproduzierbar, sicher und einfach startbar sein.

## 2. Architektur

Die Anwendung besteht aus folgenden Komponenten:

- Frontend: Benutzeroberfläche des Portals.
- API: Verarbeitung der Anfragen und Kommunikation mit der Datenbank.
- Datenbank: PostgreSQL zur dauerhaften Speicherung der Daten.

Die API kommuniziert mit der Datenbank über das interne Docker-Netzwerk.

## 3. Datenbank

Für die Datenbank wird folgendes Docker-Image verwendet:

`postgres:17.12-alpine`

Die Datenbank verwendet folgende Einstellungen:

- Datenbankname: `alpine`
- Administrator: `postgres`
- Anwendungsbenutzer: `api_user`
- Interner Datenbankport: `5432`

Das Datenbankpasswort und das Passwort des Anwendungsbenutzers werden über Docker Secrets bereitgestellt.

## 4. Netzwerk und Persistenz

Für die Kommunikation zwischen den Containern wird das Docker-Netzwerk `backend-net` verwendet.

Die Datenbank verwendet das persistente Volume `db_data`.

Dadurch bleiben die gespeicherten Daten auch nach einem Neustart des Containers erhalten.

## 5. Sicherheit

Folgende Sicherheitsmassnahmen werden berücksichtigt:

- Passwörter werden nicht direkt in der Compose-Datei gespeichert.
- Secrets werden über lokale Dateien bereitgestellt.
- Der Ordner `secrets/` ist in der `.gitignore` eingetragen.
- Die Datenbank wird nicht direkt über einen öffentlichen Port freigegeben.
- Die API verwendet den Datenbankbenutzer `api_user` statt des Administrators `postgres`.

## 6. Gesundheitsprüfung

Der Datenbankcontainer besitzt einen Healthcheck mit `pg_isready`.

Dadurch kann geprüft werden, ob PostgreSQL bereit ist, Verbindungen entgegenzunehmen.

## 7. Deployment-Befehle

Die folgenden Befehle sind für die spätere lokale Ausführung vorgesehen:

```bash
docker compose config
docker compose build
docker compose up -d
docker compose ps
```

## 8. Aktueller Stand

Die zentrale Compose-Datei wurde erstellt und der PostgreSQL-Dienst integriert.

Die Integration des Frontends und der API sowie die abschliessenden Funktionstests stehen noch aus.

## 9. Verantwortlichkeit

Verantwortlich: Person 6 – Deployment und Container-Images.
