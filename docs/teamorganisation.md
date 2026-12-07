# Teamorganisation – AlpineService Portal

**Modul:** 169  
**Auftrag:** LB3 – Integriertes Container-Projekt  
**Projekt:** AlpineService Portal  
**Teamgrösse:** 7 Personen  
**Abgabedatum:** 17.12.2026

---

## Inhaltsverzeichnis

1. [Projektübersicht](#1-projektübersicht)
   - 1.1 Projektziel
   - 1.2 Projektziele
2. [Teamorganisation und Rollen](#2-teamorganisation-und-rollen)
   - 2.1 Gemeinsame Verpflichtungen
3. [Projektorganisation und Zusammenarbeit](#3-projektorganisation-und-zusammenarbeit)
   - 3.1 Kommunikationsregeln
   - 3.2 Abhängigkeiten zwischen den Rollen
4. [Git- und Versionsverwaltung](#4-git--und-versionsverwaltung)
   - 4.1 Gemeinsames Repository
   - 4.2 Branch-Strategie
   - 4.3 Commit-Regeln
   - 4.4 Git-Ablauf
5. [Gemeinsame Projektstruktur](#5-gemeinsame-projektstruktur)
6. [Dokumentationsaufteilung](#6-dokumentationsaufteilung)
7. [Projektzeitplan](#7-projektzeitplan)
8. [Abnahmekriterien und Qualitätskontrolle](#8-abnahmekriterien-und-qualitätskontrolle)
9. [Abgabe und Präsentation](#9-abgabe-und-präsentation)
10. [Verantwortung der Teamleitung](#10-verantwortung-der-teamleitung)

---

## 1. Projektübersicht

### 1.1 Projektziel

Unser Team entwickelt das AlpineService Portal, eine lokal betriebene und containerisierte Serviceplattform für einen KMU-Kunden.

Die Plattform besteht aus mindestens drei Services:

- Frontend / Reverse Proxy
- API-Service
- Datenbank

Alle Services werden mit Docker und Docker Compose bereitgestellt.

Das System soll sicher, reproduzierbar, dokumentiert und überwachbar sein. Ausserdem müssen Daten persistent gespeichert und Fehler systematisch analysiert werden können.

### 1.2 Projektziele

Am Ende des Projekts müssen folgende Ziele erreicht sein:

- Eine funktionierende Weboberfläche ist erreichbar.
- Frontend, API und Datenbank kommunizieren korrekt miteinander.
- Interne Services sind durch getrennte Netzwerke geschützt.
- Zugangsdaten und Secrets werden sicher verwaltet.
- Daten bleiben nach einem Container-Neustart erhalten.
- Alle Services besitzen geeignete Healthchecks.
- CPU- und Speicherlimits sind definiert.
- Das Projekt kann auf einer bereinigten Umgebung erneut installiert werden.
- Tests und Sicherheitsmassnahmen sind dokumentiert.
- Ein Störungsfall wurde analysiert und behoben.
- Eine vollständige Dokumentation und eine Demo sind vorhanden.

---

## 2. Teamorganisation und Rollen

Jede Person ist für ihren eigenen technischen Bereich verantwortlich.

| Person | Rolle | Hauptverantwortung |
|---|---|---|
| 1 | Teamleitung, Git & Abgabe | Projektorganisation, Repository, Branches, README, Kontrolle und Abgabe |
| 2 | Netzwerk & Sicherheit | Netzwerkschemas, Netzwerkarchitektur, Sicherheitskonzept und Sicherheitstests |
| 3 | Frontend & Reverse Proxy | Weboberfläche, Nginx, Reverse Proxy und Weiterleitung zur API |
| 4 | API-Service | API-Endpunkte, Anwendungslogik, Authentifizierung und Fehlerbehandlung |
| 5 | Datenbank & Persistenz | Datenbank, Berechtigungen, Volumes, Backup und Restore |
| 6 | Deployment & Images | Docker Compose, Images, Build, Deployment und Testkonzept |
| 7 | Monitoring, Betrieb & Fehlersuche | Healthchecks, Ressourcen, Monitoring, Betriebsanleitung und Troubleshooting |

### 2.1 Gemeinsame Verpflichtungen

Jedes Teammitglied muss:

- Die eigene technische Aufgabe umsetzen.
- Ein eigenes Dockerfile und die Konfiguration des eigenen Services erstellen, soweit zutreffend.
- Mindestens zwei fachliche Git-Commits erstellen.
- Ein persönliches Arbeitsjournal führen.
- Eine eigene Dokumentationsdatei erstellen.
- Eigene Tests durchführen und dokumentieren.
- Screenshots und Testergebnisse im Ordner `evidence/` sichern.
- Bei der gemeinsamen Fehleranalyse mitarbeiten.
- Den eigenen Projektteil während der Demo erklären können.

---

## 3. Projektorganisation und Zusammenarbeit

### 3.1 Kommunikationsregeln

- Alle Mitglieder informieren das Team regelmässig über ihren Arbeitsstand.
- Probleme werden frühzeitig angesprochen.
- Änderungen an gemeinsamen Schnittstellen müssen mit den betroffenen Personen abgestimmt werden.
- Jede Person hält ihre Dokumentation aktuell.
- Fertige Arbeiten werden über Git-Branches und Pull Requests integriert.
- Person 1 kontrolliert regelmässig den Gesamtfortschritt.

### 3.2 Abhängigkeiten zwischen den Rollen

- Person 2 definiert Netzwerke, Ports und Sicherheitsvorgaben.
- Person 3 stimmt die API-Weiterleitung mit Person 4 ab.
- Person 4 stimmt Datenbankstruktur und Verbindung mit Person 5 ab.
- Person 5 liefert Datenbank- und Volume-Informationen an Person 6.
- Personen 3, 4 und 5 liefern ihre Dockerfiles und Konfigurationen an Person 6.
- Person 6 integriert die Services in die `compose.yaml`.
- Person 7 stimmt Healthchecks und Ressourcenlimits mit allen ab.
- Person 1 koordiniert die Integration und kontrolliert die Vollständigkeit.

---

## 4. Git- und Versionsverwaltung

### 4.1 Gemeinsames Repository

Das gesamte Projekt wird in einem gemeinsamen Git-Repository verwaltet.

Alle sieben Teammitglieder erhalten Zugriff.

Das Repository enthält:

- Quellcode
- Dockerfiles
- Docker-Konfigurationen
- `compose.yaml`
- Dokumentation
- Arbeitsjournale
- Testnachweise
- Screenshots und weitere Evidence-Dateien

### 4.2 Branch-Strategie

Wir verwenden folgende Branch-Struktur:

| Branch | Zweck |
|---|---|
| `main` | Stabile und geprüfte Projektversion |
| `dev` | Gemeinsame Entwicklungsintegration |
| `feature/person-1-teamorganisation` | Arbeiten von Person 1 |
| `feature/person-2-network-security` | Arbeiten von Person 2 |
| `feature/person-3-frontend` | Arbeiten von Person 3 |
| `feature/person-4-api` | Arbeiten von Person 4 |
| `feature/person-5-database` | Arbeiten von Person 5 |
| `feature/person-6-deployment` | Arbeiten von Person 6 |
| `feature/person-7-monitoring` | Arbeiten von Person 7 |

Jede Person arbeitet in ihrem eigenen Feature-Branch.

Änderungen werden über einen Pull Request in `dev` integriert. Nach erfolgreicher Prüfung und Abschluss der Tests wird die fertige Version in `main` übernommen.

Direkte Änderungen an `main` sind nicht erlaubt.

### 4.3 Commit-Regeln

Jedes Teammitglied muss mindestens zwei fachliche Git-Commits erstellen.

Commit-Nachrichten sollen kurz, verständlich und aussagekräftig sein.

Wir verwenden folgende Kategorien:

| Präfix | Bedeutung |
|---|---|
| `docs:` | Dokumentationsänderungen |
| `feat:` | Neue Funktionen |
| `fix:` | Fehlerbehebungen |
| `test:` | Tests und Testergebnisse |
| `chore:` | Allgemeine Projektpflege und Konfiguration |

Beispiele:

- `docs: Teamorganisation erstellen`
- `feat: Nginx Reverse Proxy konfigurieren`
- `feat: API Health-Endpunkt ergänzen`
- `feat: Persistentes Datenbank-Volume einrichten`
- `chore: Docker Compose konfigurieren`
- `test: API-Endpunkte testen`

Allgemeine Nachrichten wie `update`, `test` oder `changes` sollen vermieden werden.

### 4.4 Git-Ablauf

Jedes Teammitglied folgt diesem Ablauf:

1. Aktuellen Entwicklungsstand abrufen.
2. Eigenen Feature-Branch erstellen.
3. Eigene Änderungen durchführen.
4. Änderungen testen.
5. Änderungen committen.
6. Änderungen in das gemeinsame Repository pushen.
7. Pull Request erstellen.
8. Prüfung und Integration durch das Team.

Person 1 kontrolliert die Pull Requests und unterstützt bei der Integration und Konfliktlösung.

---

## 5. Gemeinsame Projektstruktur

Für das Projekt wird folgende Repository-Struktur verwendet:

```text
AlpineService-Portal/
│
├── README.md
├── compose.yaml
├── .gitignore
├── .env.example
│
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   └── src/
│
├── api/
│   ├── Dockerfile
│   └── src/
│
├── database/
│   ├── init/
│   ├── backup.sh
│   └── restore.sh
│
├── docs/
│   ├── teamorganisation.md
│   ├── teamjournal.md
│   ├── 02-netzwerk-sicherheit.md
│   ├── 03-frontend.md
│   ├── 04-api.md
│   ├── 05-datenbank-persistenz.md
│   ├── 06-deployment.md
│   ├── 07-monitoring-betrieb.md
│   ├── installation.md
│   ├── testkonzept.md
│   ├── stoerungsprotokoll.md
│   ├── troubleshooting.md
│   ├── netzwerk-schema.pdf
│   ├── netzwerk-schema.png
│   │
│   └── journal/
│       ├── 01-name.md
│       ├── 02-name.md
│       ├── 03-name.md
│       ├── 04-name.md
│       ├── 05-name.md
│       ├── 06-name.md
│       └── 07-name.md
│
└── evidence/
    ├── sicherheit/
    ├── frontend/
    ├── api/
    ├── datenbank/
    ├── deployment/
    ├── monitoring/
    └── fehlersuche/
```

Die Struktur dient als gemeinsame Grundlage für die Entwicklung und Dokumentation.

Sie kann bei Bedarf gemeinsam angepasst werden. Nicht benötigte Dateien oder Ordner werden erst angelegt, wenn sie gebraucht werden.

---

## 6. Dokumentationsaufteilung

Jede Person ist für ihren eigenen Abschnitt im README und ihre eigene technische Dokumentation verantwortlich.

| Person | Dokumentation | Verantwortlich |
|---|---|---|
| 1 | README-Grundgerüst und Projektübersicht | Trinity |
| 2 | Netzwerk und Sicherheit | Martin |
| 3 | Frontend und Reverse Proxy | Emilijan |
| 4 | API und Endpunkte | Okubay |
| 5 | Datenbank und Persistenz | Tamara |
| 6 | Installation und Deployment | Kevin |
| 7 | Betrieb, Monitoring und Troubleshooting | Esma |

Jede Person pflegt ihren Abschnitt in einem eigenen Branch und reicht ihn über einen Pull Request ein.

Person 1 führt die Dokumentationsbeiträge zusammen und kontrolliert deren Vollständigkeit.

---

## 7. Projektzeitplan

Der folgende Ablauf orientiert sich an der vorgegebenen achtstündigen Projektplanung.

| Zeit | Phase | Ergebnis |
|---|---|---|
| 0:00–0:30 | Planung und Organisation | Rollen, Architektur, Git und Abnahmekriterien |
| 0:30–4:45 | Implementierung | Services, Netzwerke, Sicherheit und Datenverbindungen |
| 4:45–6:15 | Deployment und Monitoring | Docker Compose, Images, Tests und Ressourcen |
| 6:15–7:15 | Fehlersuche | Störungsanalyse, Korrektur und Retest |
| 7:15–8:00 | Abschluss | Dokumentation, Abgabe und Demo-Vorbereitung |

### Zusätzliche interne Meilensteine

| Meilenstein | Geplantes Datum | Verantwortlich |
|---|---|---|
| Repository und Grundstruktur fertig | Noch festzulegen | Trinity |
| Rollen und Git-Regeln bestätigt | Noch festzulegen | Alle |
| Erste Service-Versionen vorhanden | Noch festzulegen | Personen 3–5 |
| Docker Compose integriert | Noch festzulegen | Person 6 |
| Sicherheit und Monitoring geprüft | Noch festzulegen | Personen 2 und 7 |
| Gesamttests abgeschlossen | Noch festzulegen | Alle |
| Dokumentation vollständig | Noch festzulegen | Alle |
| Demo und Abgabe bereit | 17.12.2026 | Alle |

Die Zeitangaben von 0:00 bis 8:00 bezeichnen die verstrichene Projektzeit und nicht die Uhrzeit.

---

## 8. Abnahmekriterien und Qualitätskontrolle

Vor der Abgabe müssen folgende Punkte überprüft werden:

- [ ] Alle Services können gestartet werden.
- [ ] Die Weboberfläche ist erreichbar.
- [ ] Die Weiterleitung vom Proxy zur API funktioniert.
- [ ] Die API kann mit der Datenbank kommunizieren.
- [ ] Interne Services sind nicht unnötig öffentlich erreichbar.
- [ ] Secrets werden sicher verwaltet.
- [ ] Persistenz funktioniert nach einem Container-Neustart.
- [ ] Healthchecks funktionieren.
- [ ] CPU- und Speicherlimits sind definiert.
- [ ] Sicherheitsmassnahmen wurden getestet.
- [ ] Docker Compose wurde validiert.
- [ ] Ein vollständiger Re-Deploy wurde getestet.
- [ ] Backup und Restore wurden erfolgreich getestet.
- [ ] Monitoring und Logs sind nachvollziehbar.
- [ ] Das Störungsprotokoll ist vollständig.
- [ ] README und technische Dokumentationen sind vollständig.
- [ ] Jedes Teammitglied hat mindestens zwei fachliche Commits.
- [ ] Alle persönlichen Arbeitsjournale sind vorhanden.
- [ ] Die Demo wurde vorbereitet und getestet.

---

## 9. Abgabe und Präsentation

Die finale Abgabe enthält:

1. Git-Repository oder Git-Bundle inklusive Commit-Historie.
2. Dockerfiles und Konfigurationsdateien.
3. `compose.yaml`.
4. Vollständiges README.
5. Logisches und physisches Netzwerkschema als PDF/PNG.
6. Sicherheitskonzept und Testkonzept.
7. Evidence-Ordner mit Screenshots und Testergebnissen.
8. Störungsprotokoll und Troubleshooting.
9. Persönliche Arbeitsjournale.
10. Kurzpräsentation und funktionierende Demo.

Die Demo dauert maximal 10 Minuten.

Jede Person erklärt ihren eigenen Projektbereich und beteiligt sich an der Beantwortung der technischen Fachfragen.

---

## 10. Verantwortung der Teamleitung

Person 1 ist für folgende Aufgaben verantwortlich:

- Gemeinsames Git-Repository erstellen.
- Alle Mitglieder hinzufügen.
- Branch-Strategie und Commit-Konvention definieren.
- Projektstruktur erstellen.
- Aufgaben und Zuständigkeiten dokumentieren.
- Projektfortschritt regelmässig kontrollieren.
- Mindestens zwei eigene fachliche Commits erstellen.
- Pull Requests kontrollieren und freigeben.
- Dokumentationsbeiträge zusammenführen.
- Arbeitsjournale aller Mitglieder kontrollieren.
- Vollständigkeit des Abgabepakets sicherstellen.
- Demo-Ablauf planen und mit dem Team proben.

---

**Unser gemeinsames Ziel:** Eine sichere, funktionsfähige, reproduzierbar bereitstellbare und vollständig dokumentierte Containerplattform abgeben.
