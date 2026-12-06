"""Build eval/retrieval/queries.real.yaml by POOLING + HUMAN JUDGING (standard IR method).
For each query, the top-5 cards from keyword, vector and hybrid search are pooled (no duplicates).
You judge each pooled card y / n. Only your 'y' cards become `relevant`.

  kubectl -n idea-validator port-forward svc/kb 8001:8000 &
  python scripts/judge_retrieval.py            # resumes where you stopped (progress saved after each query)
Keys: y = relevant, n (or Enter) = not relevant, q = save and quit.
"""
import json
import sys
import urllib.request
from pathlib import Path

import yaml

KB = "http://localhost:8001"
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "eval/retrieval/queries.real.yaml"
QUERIES = [
    "exam timetable and schedule clashes for students",
    "flashcards and spaced repetition from lecture notes",
    "self-hosted log viewer to search production logs",
    "explain why a CI build failed",
    "invoicing and tax for freelancers",
    "staff shift scheduling and attendance",
    "CRM to track sponsors or customer contacts",
    "study planner for university students",
    "personal budget and expense tracker",
    "second-hand marketplace for students",
    "discord bot for community management",
    "compare cloud hosting costs",
    "turn a GitHub repository into a portfolio page",
    "chatbot that answers questions from documents with citations",
    "mock interview practice with AI feedback",
    "carpooling and ride sharing",
    "telemedicine video consultations with doctors",
    "sales and inventory analytics for small online stores",
    "developer productivity dashboard from GitHub activity",
    "food delivery logistics for restaurants",
]


def search(q, mode, k=5):
    req = urllib.request.Request(f"{KB}/search", data=json.dumps({"query": q, "k": k, "mode": mode}).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=180))["results"]


done = {}
if OUT.exists():
    for item in (yaml.safe_load(OUT.read_text()) or {}).get("queries", []):
        if item.get("judged"):
            done[item["q"]] = item


def save():
    items = [done[q] for q in QUERIES if q in done]
    OUT.write_text(yaml.safe_dump({
        "note": "Relevance judged by hand on a pool of the top-5 keyword, vector and hybrid results per query.",
        "queries": items}, sort_keys=False, allow_unicode=True, width=120))
    print(f"\nsaved {len(items)}/{len(QUERIES)} queries -> {OUT}")


for n, q in enumerate(QUERIES, 1):
    if q in done:
        continue
    pool = {}
    for mode in ("keyword", "vector", "hybrid"):
        for r in search(q, mode):
            pool.setdefault(r["card_id"], r)
    print("\n" + "=" * 90 + f"\n[{n}/{len(QUERIES)}] QUERY: {q}   ({len(pool)} pooled cards)\n" + "=" * 90)
    relevant = []
    for i, (cid, r) in enumerate(pool.items(), 1):
        text = (r.get("quote") or r.get("title") or "").replace("\n", " ")
        print(f"\n  {i}. [{r.get('source')}] {cid}\n     {text[:230]}")
        a = input("     relevant? (y/n/q) ").strip().lower()
        if a == "q":
            save(); sys.exit(0)
        if a == "y":
            relevant.append(cid)
    done[q] = {"q": q, "relevant": relevant, "judged": len(pool)}
    save()
print("\nAll queries judged. Now run:  python scripts/eval_retrieval_live.py --kb http://localhost:8001")
