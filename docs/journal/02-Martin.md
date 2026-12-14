# Persönliches Arbeitsjournal

- Name: Martin Ujj
- Rolle: Netzwerk & Sicherheit (Person 2)
- Modul: 169

## Arbeitseinträge

| Datum | Aufgabe | Vorgehen | Ergebnis | Zeitaufwand |
|---|---|---|---|---|
| 08.12.2026 | Auftrag und Rolle analysiert | Auftrag LB3 und Teamorganisation gelesen, Kriterien 1 und 3 als eigene Verantwortung bestimmt | Aufgabenumfang Netzwerk & Sicherheit geklärt | 0.5 h |
| 08.12.2026 | Netzwerkarchitektur festgelegt | Servicenamen, Ports und Netze definiert: nur Proxy auf Port 80 veröffentlicht, `frontend-net` und `backend-net` (internal) | Vorgaben an das Team kommuniziert | 1 h |
| 08.12.2026 | Abstimmung mit API und Datenbank | API-Port 5000, Servicename `db`, Datenbank `alpine` und Benutzer `api_user` mit Okubay und Tamara abgestimmt | Einheitliche Namen in allen Teilen | 0.5 h |
| 08.12.2026 | API-Dockerfile und `app.py` geprüft | Sicherheitsvorgaben kontrolliert: offizielles Image mit fixer Version, Non-Root, Gunicorn, keine Passwörter im Code | Vorgaben erfüllt, Unterstützung für Docker Secrets vorhanden | 0.5 h |
| 08.12.2026 | Sicherheitskonzept erstellt | Risikoanalyse (R1–R10), Massnahmen, Umgang mit Secrets und Testprotokoll dokumentiert | `docs/02-netzwerk-sicherheit.md` | 2 h |
| 08.12.2026 | Host-Angaben erfasst | Betriebssystem, Docker-Version und IP der VM ausgelesen, statische IP 192.168.217.100 eingerichtet | Physische Sicht vollständig, IP bleibt nach Neustart gleich | 0.5 h |
| 08.12.2026 | Netzwerkschema erstellt | Logische und physische Sicht gezeichnet | `docs/netzwerk-schema.png`, `docs/netzwerk-schema.pdf` | 1 h |
| 08.12.2026 | Secrets-Konfiguration | `.env.example` ohne Passwörter erstellt, `.gitignore` um `secrets/` und `backups/` ergänzt | Keine Zugangsdaten im Repository | 0.5 h |

## Probleme und Lösungen

| Problem | Lösung |
|---|---|
| Unterschiedliche Netznamen (`frontend_net` / `frontend-net`) zwischen Doku und API | Auf die Schreibweise mit Bindestrich geeinigt und Doku angepasst |
| Passwörter über `.env` wären in `docker inspect` sichtbar | Umstellung auf Docker Secrets (`/run/secrets/`), da API und PostgreSQL `*_FILE`-Variablen unterstützen |
| IP der VM per DHCP, kann sich nach Neustart ändern | Statische IP 192.168.217.100 gesetzt |
| `env.example` versehentlich ohne Punkt auf `main` committet | Datei aus `main` entfernt und korrekt als `.env.example` im Feature-Branch erstellt |

## Reflexion

Was habe ich gelernt?

Was würde ich beim nächsten Mal anders machen?
