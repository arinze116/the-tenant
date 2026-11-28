import os, sys, tempfile
os.environ["TENANT_DATA"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "agent"))
import tenant
from memory import LocalMemory, embed

def test_embed_dim():
    assert len(embed("hello agent world")) == 384

def test_rank_flags_and_scores():
    items = [{"title": "AI Agents Hackathon", "prize_usd": 10000, "cash_prizes": 3,
              "themes": ["Machine Learning/AI"], "time_left": "20 days left", "url": "https://x"},
             {"title": "Invite Bash", "prize_usd": 9000, "cash_prizes": 1, "themes": [],
              "invite_only": True, "url": "https://y"}]
    r = tenant.rank(items, [])
    assert r[0]["title"].startswith("AI Agents") and r[0]["score"] > r[1]["score"]

def test_local_memory_recall():
    m = LocalMemory(os.path.join(os.environ["TENANT_DATA"], "m.json"))
    m.remember("c1", "Never rank Pico: not open to Nigeria", {"kind": "correction"})
    hits = m.recall("Pico Nigeria correction", k=1)
    assert hits and "Pico" in hits[0]["text"]

def test_ledger_accrues_and_saves():
    led = tenant.ledger()
    assert led["monthly_allowance_usd"] == 5.0 and "rent_covered" in led
