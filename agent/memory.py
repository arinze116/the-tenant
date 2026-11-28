"""Tenant memory.

Primary: Pinecone through the Sprites connector gateway (no key on the Sprite).
Local fallback: a JSON vector store on the Sprite's persistent disk, same interface,
so the agent never loses a correction just because a connector is not set up yet.
Embeddings: deterministic 384-dim hashed bag-of-words. Pinecone's hosted embedding
models are reachable through the same connector when available; the hashed vector
keeps the free route at $0 and makes recall testable offline. Dimension matches the
tenant-memory index spec in docs/CONNECTORS.md.
"""
import hashlib, json, math, os, urllib.request

DIM = 384

def embed(text):
    v = [0.0] * DIM
    for tok in (text or "").lower().split():
        h = int(hashlib.sha256(tok.encode()).hexdigest()[:8], 16)
        v[h % DIM] += 1.0
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]

def _http(method, url, body=None, headers=None, timeout=20):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
        headers={"Content-Type": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode() or "{}")

class PineconeMemory:
    """Via gateway_base_url for provider 'pinecone'. Index host is resolved from
    GET /indexes; vectors live in namespace 'tenant'."""
    def __init__(self, gateway_url, index="tenant-memory"):
        self.base, self.index, self._host = gateway_url, index, None
    def _index_host(self):
        if self._host: return self._host
        data = _http("GET", f"{self.base}/indexes")
        for ix in data.get("indexes", []):
            if ix.get("name") == self.index:
                self._host = "https://" + ix["host"].lstrip("https://"); return self._host
        # Index creation is allowed through the connector (verified Nov 2026)
        _http("POST", f"{self.base}/indexes", {"name": self.index, "spec": {"serverless": {"cloud": "aws", "region": "us-east-1"}}, "dimension": DIM, "metric": "cosine"})
        raise RuntimeError("pinecone index created, host not yet ready; next wake will use it")
    def remember(self, id_, text, meta):
        host = self._index_host()
        _http("POST", f"{host}/vectors/upsert", {"namespace": "tenant",
            "vectors": [{"id": id_, "values": embed(text), "metadata": {**meta, "text": text[:900]}}]})
    def recall(self, query, k=5):
        host = self._index_host()
        data = _http("POST", f"{host}/query", {"namespace": "tenant", "vector": embed(query),
            "topK": k, "includeMetadata": True})
        return [{"score": m.get("score", 0), "text": (m.get("metadata") or {}).get("text", ""),
                 "meta": m.get("metadata") or {}} for m in data.get("matches", [])]
    mode = "pinecone-connector"

class LocalMemory:
    mode = "local-disk (connector not configured)"
    def __init__(self, path):
        self.path = path
    def _load(self):
        try: return json.loads(open(self.path).read())
        except Exception: return []
    def _save(self, rows):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        open(self.path, "w").write(json.dumps(rows, indent=1))
    def remember(self, id_, text, meta):
        rows = [r for r in self._load() if r["id"] != id_]
        rows.append({"id": id_, "text": text, "meta": meta, "values": embed(text)})
        self._save(rows)
    def recall(self, query, k=5):
        q = embed(query); scored = []
        for r in self._load():
            s = sum(a * b for a, b in zip(q, r["values"]))
            scored.append({"score": round(s, 4), "text": r["text"], "meta": r["meta"]})
        return sorted(scored, key=lambda x: -x["score"])[:k]

def make_memory(gateway, data_dir):
    if gateway.get("pinecone"):
        return PineconeMemory(gateway["pinecone"])
    if os.environ.get("PINECONE_API_KEY"):  # local dev only; never on a Sprite
        return PineconeMemory("https://api.pinecone.io", index=os.environ.get("PINECONE_INDEX", "tenant-memory"))
    return LocalMemory(os.path.join(data_dir, "memory.json"))
