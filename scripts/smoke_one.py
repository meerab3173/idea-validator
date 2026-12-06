"""Run ONE idea end-to-end through the gateway (inside the cluster) and print the verdict.
Usage:  kubectl -n idea-validator exec -i deploy/gateway -- python - < smoke_one.py
"""
import json
import time
import urllib.error
import urllib.request

GW = "http://localhost:8000"
IDEA = ("A web dashboard for university students that imports exam timetables "
        "and warns students about clashes and back-to-back papers early")
PROFILE = {"skills": ["react", "sql", "python"], "hours_per_week": 10, "weeks_available": 12,
           "team_size": 2, "compute": "free_gpu", "goal": "portfolio", "interests": ["education"]}


def call(method, path, body=None, token=None):
    req = urllib.request.Request(GW + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json",
                                          **({"Authorization": f"Bearer {token}"} if token else {})})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode()[:300]}


creds = {"email": "smoke@example.com", "password": "eval-password-123"}
code, r = call("POST", "/auth/login", creds)
if code != 200:
    code, r = call("POST", "/auth/register", creds)
tok = r["token"]
call("PUT", "/profile", PROFILE, tok)

code, start = call("POST", "/validate", {"idea": IDEA}, tok)
print("validate:", code, {k: start.get(k) for k in ("run_id", "cached", "state")})
if start.get("cached"):
    res = {"state": "DONE", "result": start["result"]}
else:
    rid, t0 = start["run_id"], time.time()
    while time.time() - t0 < 600:
        _, res = call("GET", f"/runs/{rid}", token=tok)
        st = res.get("state")
        print(f"  {int(time.time() - t0):>3}s  {st}", flush=True)
        if st == "CLARIFY":
            call("POST", f"/runs/{rid}/answer",
                 {"answers": {q["id"]: "students; core features only" for q in res.get("questions", [])}}, tok)
        elif st == "AWAIT_APPROVAL":
            call("POST", f"/runs/{rid}/approve", {"approve": True}, tok)
        elif st in ("DONE", "FAILED"):
            break
        time.sleep(4)

card = res.get("result") or {}
print("\nSTATE:", res.get("state"), "| VERDICT:", card.get("verdict"), "| SCORE:", card.get("score"),
      "| STABILITY:", card.get("stability"))
for s in card.get("scores", []):
    print(f"  {s.get('dimension', '?'):16} score={s.get('score')}  abstained={s.get('abstained')}  "
          f"ids={len(s.get('evidence_ids') or [])}")
if res.get("state") != "DONE":
    print("ERROR detail:", json.dumps(res)[:600])
