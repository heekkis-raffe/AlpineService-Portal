#!/usr/bin/env bash
# API-Funktionstests (Okubay Mebrahtom) über den Reverse Proxy
# Aufruf:            ./tests/api-tests.sh http://localhost:8080
# Für evidence:      ./tests/api-tests.sh http://localhost:8080 | tee evidence/api/api-tests.txt
BASE="${1:-http://localhost:8080}"
KEY="${API_KEY:-$(cat secrets/api_key.txt 2>/dev/null)}"   # API-Schlüssel für POST/PUT/DELETE
JSON='Content-Type: application/json'

run() {
  local title="$1"; shift
  echo "=== $title ==="
  local cmd="\$ curl $*"
  [ -n "$KEY" ] && cmd="${cmd//"$KEY"/***}"   # Schlüssel nicht im Nachweis zeigen
  echo "$cmd"
  curl -s -w '\nHTTP-Status: %{http_code}\n\n' "$@"
}

run "A1 Health (200)"              "$BASE/health"
run "A1b Ready/DB (200)"           "$BASE/ready"
run "A2 GET alle Items (200)"      "$BASE/api/items"
run "A3 POST neues Item (201)"     -X POST -H "X-API-Key: $KEY" -H "$JSON" \
                                   -d '{"name":"Testservice","description":"von api-tests.sh"}' "$BASE/api/items"
run "A4 GET Item 1 (200)"          "$BASE/api/items/1"
run "A5 PUT Item 1 (200)"          -X PUT -H "X-API-Key: $KEY" -H "$JSON" \
                                   -d '{"description":"aktualisiert"}' "$BASE/api/items/1"
run "A6 POST ohne name (400)"      -X POST -H "X-API-Key: $KEY" -H "$JSON" -d '{}' "$BASE/api/items"
run "A6b POST kein JSON (400)"     -X POST -H "X-API-Key: $KEY" -d 'kaputt' "$BASE/api/items"
run "A7 GET unbekannte ID (404)"   "$BASE/api/items/99999"
run "A7b DELETE unbekannte ID (404)" -X DELETE -H "X-API-Key: $KEY" "$BASE/api/items/99999"
run "A8 POST ohne API-Key (401)"   -X POST -H "$JSON" -d '{"name":"x"}' "$BASE/api/items"

echo "=== A9 DB-Ausfall (503) - manuell ==="
echo "  docker compose stop db"
echo "  curl -i $BASE/api/items          -> erwartet 503"
echo "  curl -i $BASE/ready              -> erwartet 503"
echo "  docker compose ps api            -> API bleibt (healthy)"
echo "  docker compose start db          -> wieder 200"
