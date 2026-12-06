"""Post-deploy smoke test: the Verdict Engine must reproduce the brief's worked example (GO, 70.5).
Run inside the cluster:  kubectl -n idea-validator exec -i deploy/orchestrator -- python - < scripts/smoke_verdict.py
"""
import json
import sys
import urllib.request

body = {
    "scores": [{"dimension": d, "score": s, "confidence": 0.8, "evidence_ids": ["a#c0"]} for d, s in
               {"demand_pain": 3.5, "competition": 2.0, "differentiation": 3.0,
                "feasibility": 4.0, "risk": 3.5, "learning": 4.5}.items()],
    "profile": {"user_id": "smoke", "hours_per_week": 10, "weeks_available": 12, "team_size": 2, "goal": "portfolio"},
    "gates": {"n_sources": 5, "n_platforms": 3, "estimated_hours": 100},
}
import time
# Right after a rollout the Service can briefly route to pods that are shutting down: retry for ~30 s.
r, last = None, None
for attempt in range(10):
    try:
        req = urllib.request.Request("http://verdict:8000/verdict", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        r = json.loads(urllib.request.urlopen(req, timeout=30).read())
        break
    except Exception as e:  # noqa: BLE001
        last = e
        print(f"attempt {attempt + 1}: {e}; retrying in 3 s", flush=True)
        time.sleep(3)
if r is None:
    print("SMOKE FAILED: verdict service unreachable:", last)
    sys.exit(1)
print("verdict", r["verdict"], "score", r["score"], "stability", r.get("stability"))
ok = r["verdict"] == "GO" and abs(r["score"] - 70.5) < 1e-6
print("SMOKE OK" if ok else "SMOKE FAILED")
sys.exit(0 if ok else 1)
