## Service: API (Okubay Mebrahtom)

| Zweck | Servicename | Port | Netz | Volume | Variablen | Healthcheck | Tests |
|---|---|---|---|---|---|---|---|
| REST-API zwischen Proxy und DB | `api` | 5000 (intern) | frontend-net, backend-net | – | `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER_FILE`, `DB_PASSWORD_FILE`, `API_KEY_FILE`, `LOG_LEVEL` | `GET /health` (Liveness), `GET /ready` (DB) | A1–A12, siehe `docs/04-api.md` |

**Endpunkte:** `GET/POST /api/items`, `GET/PUT/DELETE /api/items/<id>`, `GET /health`, `GET /ready`
Schreibende Anfragen brauchen den Header `X-API-Key` (Secret `secrets/api_key.txt`).

**Fehlercodes:** 400 ungültige Eingabe · 401 kein/falscher API-Key · 404 nicht gefunden · 413 zu gross · 503 Datenbank nicht erreichbar

**Authentifizierung:** API-Key für Schreibzugriffe; zur DB verbindet sich die API als `api_user` mit minimalen Rechten (nur CRUD auf `items`).

Details: [docs/04-api.md](docs/04-api.md)
