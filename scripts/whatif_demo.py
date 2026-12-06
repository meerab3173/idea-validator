"""Deterministic what-if and challenge demo on the brief's worked example.
Calls only the Verdict Engine (M11), which has no AI model, so it costs no AI calls.
Usage:  kubectl -n idea-validator exec -i deploy/orchestrator -- python - < scripts/whatif_demo.py
"""
import json
import urllib.request

V = "http://verdict:8000"
SCORES = {"demand_pain": 3.5, "competition": 2.0, "differentiation": 3.0,
          "feasibility": 4.0, "risk": 3.5, "learning": 4.5}
BASE = {
    "idea_id": "demo", "version": 1, "run_id": "demo",
    "scores": [{"dimension": d, "score": s, "confidence": 0.8, "evidence_ids": ["a#c0"]} for d, s in SCORES.items()],
    "profile": {"user_id": "demo", "hours_per_week": 10, "weeks_available": 12, "team_size": 2, "goal": "portfolio"},
    "gates": {"n_sources": 5, "n_platforms": 3, "estimated_hours": 100},
}


def post(path, body):
    req = urllib.request.Request(V + path, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def show(title, r):
    print(f"\n=== {title} ===")
    print(f"  verdict {r.get('verdict')} | score {r.get('score')} | stability {r.get('stability')} | "
          f"confidence {r.get('confidence')} | version {r.get('version')}")
    sens = r.get("sensitivity") or {}
    if sens:
        print(f"  sensitivity: {sens.get('flipped')} of {sens.get('runs')} perturbations flip the verdict")
    for w in (r.get("what_would_make_go") or [])[:3]:
        print(f"  what would make it GO: {w.get('change')} -> {w.get('new_score')} "
              f"({'stable' if w.get('stable') else 'borderline'})")


print("Scores (0-5):", SCORES)
v1 = post("/verdict", BASE)
show("Version 1: original scores", v1)

v2 = post("/whatif", {**BASE, "dimension": "competition", "new_score": 3.0})
show("Version 2: what-if competition 2.0 -> 3.0", v2)

ch = post("/challenge", {**BASE, "accepted": {"feasibility": 1}})
show("Challenge: one skeptic objection accepted on feasibility (-0.5 score, -0.1 confidence)", ch)
