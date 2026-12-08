# AlpineService Portal

## Projektinformationen
- **Modul:** 169
- **Auftrag:** LB3 - Integriertes Container-Projekt
- **Projekt:** AlpineService Portal
- **Teamgrösse:** 7 Personen

## Projektbeschreibung
Ziel dieses Projekts ist die Entwicklung und Bereitstellung eines containerisierten AlpineService Portals mit Docker.

## Teamorganisation
Die Rollen, Verantwortlichkeiten und Projektplanung sind in [docs/teamorganisation.md](docs/teamorganisation.md) dokumentiert.

## Architektur
Wird ergänzt.

## Netzwerk und Sicherheit
Wird ergänzt.

## Frontend und Reverse Proxy
Wird ergänzt.

## API-Service
Verantwortlich: Okubay Mebrahtom · Details: [docs/04-api.md](docs/04-api.md)

| Zweck | Servicename | Port | Netz | Healthcheck |
|---|---|---|---|---|
| REST-API zwischen Proxy und DB | `api` | 5000 (nur intern) | frontend-net, backend-net | `GET /health` (Liveness), `GET /ready` (DB) |

**Endpunkte:** `GET/POST /api/items`, `GET/PUT/DELETE /api/items/<id>`, `GET /health`, `GET /ready`
Schreibende Anfragen brauchen den Header `X-API-Key` (Secret `secrets/api_key.txt`).

**Fehlercodes:** 400 ungültige Eingabe · 401 kein/falscher API-Key · 404 nicht gefunden · 413 zu gross · 503 Datenbank nicht erreichbar

## Datenbank und Persistenz
Wird ergänzt.

## Installation und Deployment
Wird ergänzt.

## Monitoring und Fehlerbehebung
Wird ergänzt.

## Tests
Wird ergänzt.

## Backup und Wiederherstellung
Wird ergänzt.

## Teammitglieder
Wird ergänzt.

## Projektdokumentation
- Teamorganisation: [docs/teamorganisation.md](docs/teamorganisation.md)
- Teamjournal: [docs/teamjournal.md](docs/teamjournal.md)
- Individuelle Journale: `1-7` [docs/journal/](docs/journal/)
- Nachweise: [evidence/](evidence/)