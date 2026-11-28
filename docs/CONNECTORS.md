# Sprites connectors: exact setup (dashboard)

The Tenant uses TWO first-party Sprites connectors. Keys are stored once in the
Fly organization and never reach the Sprite; calls go through
`https://api.sprites.dev/v1/gateway/<provider>/<connection_id>/<path>` and the
agent discovers them at runtime via `GET https://api.sprites.dev/v1/gateway/list`.

## 1. Apify connector (the hunt)
1. Apify.com: create a free account, copy your API token.
2. Fly dashboard > your org > Connectors > Add connection > Apify > paste token.
3. Access policy: Name prefix `tenant-` (deny-by-default: no policy = 403 for every Sprite).
4. Flow the code uses (connector-verified): the one-call
   `run-sync-get-dataset-items` endpoint is BLOCKED by this connector (403).
   The Tenant uses the supported 3-step flow:
   `POST /v2/actors/apify~google-search-scraper/runs` ->
   poll `GET /v2/actor-runs/<id>` -> `GET /v2/datasets/<id>/items?clean=true`.

## 2. Pinecone connector (the memory)
1. Pinecone.io: create a free account + API key. Create index `tenant-memory`
   in the console first (384 dimensions, cosine, serverless aws us-east-1):
   index creation through the connector was only enabled mid-Hacksgiving week,
   so console-first is the reliable path.
2. Fly dashboard > Connectors > Add connection > Pinecone > paste key.
3. Access policy: Name prefix `tenant-`.
4. The agent upserts/queries vectors in namespace `tenant`; each opportunity
   and each taught correction is one vector, so a correction taught once is
   recalled on every later wake.

## Local development
No Sprite yet? The same code runs locally: without connectors it hunts via
Devpost's public API (labelled `devpost-direct` in every brief) and remembers
on local disk. Nothing is disguised: the brief and dashboard always name the
actual source and memory mode used for that cycle.
