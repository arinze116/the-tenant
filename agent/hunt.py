"""Opportunity hunt.

Primary (on a Sprite): Apify through the Sprites connector gateway.
IMPORTANT connector fact (verified from Fly community reports, Nov 2026):
run-sync-get-dataset-items is BLOCKED by the Apify connector (403).
The supported flow is three steps: start run -> poll run -> read dataset items.
Actor used: apify/google-search-scraper querying Devpost/DoraHacks for open
hackathons and bounties in the tenant's lanes.

Fallback (local / connector absent): Devpost's public API directly. Real live
data, labelled source='devpost-direct' so a brief never disguises its source.
"""
import json, re, time, urllib.parse, urllib.request

def _http(method, url, body=None, timeout=30):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
        headers={"Content-Type": "application/json", "User-Agent": "the-tenant/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode() or "{}")

def _prize(s):
    m = re.search(r"([\d,]+)", s or "")
    return int(m.group(1).replace(",", "")) if m else 0

def hunt_apify(gateway_url, queries, max_items=20, poll_secs=90):
    base = gateway_url
    actor = "apify~google-search-scraper"
    run = _http("POST", f"{base}/v2/actors/{actor}/runs",
        {"queries": queries, "maxPagesPerQuery": 1, "resultsPerPage": 10})
    run_id = run["data"]["id"]; dataset = run["data"]["defaultDatasetId"]
    deadline = time.time() + poll_secs
    while time.time() < deadline:
        st = _http("GET", f"{base}/v2/actor-runs/{run_id}")["data"]["status"]
        if st == "SUCCEEDED": break
        if st in ("FAILED", "ABORTED", "TIMED-OUT"): raise RuntimeError(f"apify run {st}")
        time.sleep(5)
    items = _http("GET", f"{base}/v2/datasets/{dataset}/items?clean=true")
    out = []
    for it in (items if isinstance(items, list) else items.get("items", [])):
        for r in it.get("organicResults", [])[:10]:
            out.append({"title": r.get("title", ""), "url": r.get("url", ""),
                        "prize_usd": _prize(r.get("description", "")),
                        "snippet": r.get("description", ""), "source": "apify-connector"})
    return out[:max_items]

def hunt_devpost(per_page=30):
    url = f"https://devpost.com/api/hackathons?status=open&per_page={per_page}"
    data = _http("GET", url)
    out = []
    for h in data.get("hackathons", []):
        out.append({"title": h.get("title", ""), "url": h.get("url", ""),
            "prize_usd": _prize(re.sub(r"<[^>]+>", "", h.get("prize_amount", ""))),
            "cash_prizes": (h.get("prizes_counts") or {}).get("cash", 0),
            "themes": [t.get("name", "") for t in h.get("themes", [])],
            "time_left": h.get("time_left_to_submission", ""),
            "dates": h.get("submission_period_dates", ""),
            "invite_only": bool(h.get("invite_only")), "source": "devpost-direct"})
    return out

def hunt(gateway):
    if gateway.get("apify"):
        qs = ["site:devpost.com hackathon AI agents cash prize 2026",
              "site:dorahacks.io hackathon bounty cybersecurity 2026"]
        return hunt_apify(gateway["apify"], qs), "apify-connector"
    return hunt_devpost(), "devpost-direct"
