"""The Tenant: an agent that lives on a Fly Sprite and pays rent by finding money.

Cycle: WAKE -> check rent ledger -> WORK (hunt via Apify connector, remember via
Pinecone connector, rank, file one brief) -> SLEEP. State lives on the Sprite's
persistent disk (data/), so the ledger and briefs survive sleep and checkpoints.
Rent model: the Sprite sits on Fly's Free plan ($5/mo with a card, $1/7 days
without). Daily rent = monthly allowance / 30. Value found = cash prize pools of
eligible finds. The tenant is 'rent covered' when value found >= rent accrued.
"""
import json, os, re, sys, time
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gateway as gw_mod, hunt as hunt_mod
from memory import make_memory

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("TENANT_DATA", os.path.join(ROOT, "data"))
LANES = ["ai", "agent", "machine learning", "web3", "blockchain", "security",
         "cybersecurity", "developer", "dev tools", "open ended", "data"]
US_ONLY = re.compile(r"\b(us only|u\.s\. only|united states only|us residents only)\b", re.I)

def now(): return datetime.now(timezone.utc)
def iso(dt=None): return (dt or now()).isoformat()

def load(name, default):
    try: return json.loads(open(os.path.join(DATA, name)).read())
    except Exception: return default
def save(name, obj):
    os.makedirs(DATA, exist_ok=True)
    open(os.path.join(DATA, name), "w").write(json.dumps(obj, indent=1))

def ledger():
    led = load("ledger.json", None)
    if led is None:
        led = {"born": iso(), "monthly_allowance_usd": 5.0, "accrued_rent_usd": 0.0,
               "value_found_usd": 0, "cycles": 0, "last_rent_check": iso()}
        save("ledger.json", led)
    # accrue rent for elapsed time since last check
    last = datetime.fromisoformat(led["last_rent_check"])
    days = max(0.0, (now() - last).total_seconds() / 86400)
    led["accrued_rent_usd"] = round(led["accrued_rent_usd"] + days * (led["monthly_allowance_usd"] / 30), 4)
    led["last_rent_check"] = iso()
    led["rent_covered"] = led["value_found_usd"] >= led["accrued_rent_usd"]
    led["balance_usd"] = round(led["value_found_usd"] - led["accrued_rent_usd"], 2)
    return led

def rank(items, corrections):
    scored = []
    for it in items:
        text = (it.get("title", "") + " " + " ".join(it.get("themes", [])) + " " + it.get("snippet", "")).lower()
        lane_hits = sum(1 for l in LANES if l in text)
        reasons, score = [], 0
        if it.get("prize_usd", 0) >= 2500: score += 40; reasons.append("large cash pool")
        elif it.get("prize_usd", 0) > 0: score += 15; reasons.append("cash prize")
        if it.get("cash_prizes", 1): score += 10
        score += min(30, lane_hits * 10)
        if lane_hits: reasons.append("lane fit: " + ", ".join(l for l in LANES if l in text)[:80])
        if it.get("invite_only"): score -= 50; reasons.append("invite-only: flagged")
        if US_ONLY.search(text): score -= 60; reasons.append("US-only wording: Nigeria eligibility risk")
        tl = it.get("time_left", "")
        if "day" in tl:
            d = re.search(r"(\d+)", tl)
            if d and int(d.group(1)) >= 7: score += 10; reasons.append(f"runway: {tl}")
            elif d: reasons.append(f"tight runway: {tl}")
        for c in corrections:  # a taught correction always outranks a fresh guess
            if c["meta"].get("kind") == "correction" and any(w in text for w in c["text"].lower().split()[:3]):
                score -= 100; reasons.append("suppressed by a taught correction")
        scored.append({**it, "score": score, "reasons": reasons})
    return sorted(scored, key=lambda x: -x["score"])

def run_cycle():
    state = {"status": "awake", "woke_at": iso()}
    save("state.json", state)
    led = ledger()
    gateway = gw_mod.discover()
    state["connectors"] = sorted(gateway.keys()) or ["none (local fallback)"]
    state["status"] = "working"; save("state.json", state)
    mem = make_memory(gateway, DATA)
    state["memory_mode"] = mem.mode
    corrections = []
    try: corrections = mem.recall("correction eligibility excluded never", k=10)
    except Exception as e: state["memory_error"] = str(e)[:200]
    items, source = hunt_mod.hunt(gateway)
    state["hunt_source"] = source
    ranked = rank(items, corrections)
    top = [r for r in ranked if r["score"] > 0][:8]
    for r in top:
        try: mem.remember("opp-" + re.sub(r"\W+", "-", r["title"].lower())[:60],
                           f"{r['title']} prize ${r['prize_usd']} {r.get('url','')}", {"kind": "opportunity", "url": r.get("url", "")})
        except Exception: pass
    led["value_found_usd"] = sum(r["prize_usd"] for r in top)
    led["cycles"] += 1
    led["rent_covered"] = led["value_found_usd"] >= led["accrued_rent_usd"]
    led["balance_usd"] = round(led["value_found_usd"] - led["accrued_rent_usd"], 2)
    save("ledger.json", led)
    brief = {"filed_at": iso(), "rent": {"accrued_usd": led["accrued_rent_usd"],
             "value_found_usd": led["value_found_usd"], "covered": led["value_found_usd"] >= led["accrued_rent_usd"]},
             "source": source, "memory": mem.mode, "finds": top}
    briefs = load("briefs.json", []); briefs.insert(0, brief); save("briefs.json", briefs[:20])
    state.update({"status": "sleeping", "slept_at": iso(), "last_brief_at": iso(),
                  "finds": len(top)})
    save("state.json", state)
    return brief

if __name__ == "__main__":
    b = run_cycle()
    print(json.dumps({"filed_at": b["filed_at"], "finds": len(b["finds"]),
                      "rent_covered": b["rent"]["covered"], "source": b["source"],
                      "memory": b["memory"]}, indent=1))
    for f in b["finds"][:5]:
        print(f"- [{f['score']}] {f['title']} ${f['prize_usd']:,} {f.get('url','')}")
