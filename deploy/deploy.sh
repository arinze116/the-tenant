#!/usr/bin/env bash
# Deploy The Tenant to a Fly Sprite. Run AFTER: sprite login, and after the
# Apify + Pinecone connectors are created in the dashboard with an access
# policy allowing sprites named tenant-* (see docs/CONNECTORS.md).
set -euo pipefail
SPRITE="${1:-tenant-1}"
cd "$(dirname "$0")/.."
sprite create "$SPRITE" --skip-console 2>/dev/null || echo "sprite $SPRITE exists, continuing"
for f in agent/gateway.py agent/memory.py agent/hunt.py agent/tenant.py agent/server.py dashboard/index.html; do
  sprite exec -s "$SPRITE" --file "$f:/home/sprite/the-tenant/$f" -- true
done
# --file uploads land via exec; ensure tree exists first on retry:
sprite exec -s "$SPRITE" -- mkdir -p /home/sprite/the-tenant/agent /home/sprite/the-tenant/dashboard /home/sprite/the-tenant/data
for f in agent/gateway.py agent/memory.py agent/hunt.py agent/tenant.py agent/server.py dashboard/index.html; do
  sprite exec -s "$SPRITE" --file "$f:/home/sprite/the-tenant/$f" -- true
done
sprite exec -s "$SPRITE" -- sprite-env services create tenant --cmd python3 --args /home/sprite/the-tenant/agent/server.py --http-port 8080 || \
sprite exec -s "$SPRITE" -- sprite-env services list
sprite exec -s "$SPRITE" -- curl -s https://api.sprites.dev/v1/gateway/list || true
echo "Deployed. Open the Sprite URL, then POST /api/run to run the first cycle."
