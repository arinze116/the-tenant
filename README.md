# The Tenant

**An agent that lives on a Fly Sprite and pays rent by finding me money.**

Built for [Fly.io Hacksgiving 2026](https://fly.io/hacksgiving/) · Built with Muse

## What it does

The Tenant lives on a Sprite: a persistent, hardware-isolated Linux computer.
Like any tenant, it has rent to pay: its own compute. So it works.

1. **Wakes** when its dashboard gets a request (Sprites sleep when idle and wake on HTTP), or when a cycle is triggered.
2. **Checks its rent ledger**: rent accrued on Fly's Free plan ($5/month allowance) versus the value it has found.
3. **Works a real job**: through the **Apify Sprites connector** it hunts open hackathons and bounties in its owner's lanes (AI agents, Web3, cybersecurity, dev tools), filters for cash prizes and solo/Nigeria eligibility, and ranks them with reasons.
4. **Remembers everything** through the **Pinecone Sprites connector**: every find and every correction it is taught ("never rank X, it is not open to Nigeria") is a vector, recalled on every later wake. A lesson taught once applies forever.
5. **Files one ranked brief** on its dashboard: rent status, finds, scores, reasons.
6. **Sleeps.** No burn while idle.

No API key ever sits on the Sprite. Both services are reached through the
Sprites connector gateway, discovered at runtime via
`GET https://api.sprites.dev/v1/gateway/list`.

## Run it

Locally (Python 3.10+, no dependencies):

```bash
python3 agent/tenant.py     # one full wake -> work -> brief -> sleep cycle
python3 agent/server.py     # dashboard on http://localhost:8080
python3 -m pytest tests/    # or run the test functions directly
```

On a Sprite: see `docs/CONNECTORS.md` for the exact connector setup, then
`bash deploy/deploy.sh tenant-1`.

Without connectors configured, the agent still runs end to end: it hunts via
Devpost's public API and remembers on the Sprite's persistent disk, and every
brief is labelled with the source and memory mode it actually used.

## Hacksgiving checklist

- [x] Runs on a Sprite (service registered with `sprite-env ... --http-port 8080`, sleeps when idle, wakes on request)
- [x] Uses Sprites connectors: **Apify** (hunt) and **Pinecone** (memory), both through the gateway, zero keys on the box
- [x] Built during Hacksgiving week (23-29 Nov 2026)
- [x] Free routes only: Fly Free plan, Apify free tier, Pinecone free tier, no model key needed (ranking is deterministic and auditable)

## Layout

- `agent/tenant.py` the cycle, rent ledger and ranking
- `agent/hunt.py` Apify connector 3-step run (run-sync is blocked by the connector) + Devpost fallback
- `agent/memory.py` Pinecone connector memory + local-disk fallback, same interface
- `agent/gateway.py` connector discovery
- `agent/server.py` dashboard/API server (stdlib only)
- `dashboard/index.html` the dashboard
