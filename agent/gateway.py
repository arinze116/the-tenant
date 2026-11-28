"""Sprites connector gateway discovery.

Inside a Sprite, connectors are discovered at GET https://api.sprites.dev/v1/gateway/list
No Authorization header: the gateway identifies the Sprite by its platform identity.
Keys never live on the Sprite. Outside a Sprite (local dev), this returns {} and
callers fall back to direct env-key mode or local stores.
"""
import json, os, urllib.request

GATEWAY_LIST = "https://api.sprites.dev/v1/gateway/list"

def discover(timeout=5):
    # Explicit env overrides win (useful for tests / staged deploys)
    out = {}
    for prov in ("apify", "pinecone"):
        v = os.environ.get(f"TENANT_GATEWAY_{prov.upper()}_URL")
        if v:
            out[prov] = v.rstrip("/")
    if out:
        return out
    try:
        req = urllib.request.Request(GATEWAY_LIST, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read().decode())
        for c in data.get("connections", []):
            prov = (c.get("provider") or "").lower()
            url = c.get("gateway_base_url")
            if prov and url:
                out[prov] = url.rstrip("/")
    except Exception:
        pass
    return out

def in_sprite():
    return os.path.exists("/.sprite") or bool(os.environ.get("SPRITE_NAME"))
