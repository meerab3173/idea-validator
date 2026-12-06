"""Bring README.md and the Ingress in line with how the system was actually deployed.
Run from the repo root:  python3 scripts/readme_patch.py
"""
from pathlib import Path

import yaml

readme = Path("README.md")
s = readme.read_text()
start = s.index("## Deploy on Kubernetes")
end = s.index("Useful scripts:")
deploy = '''## Deploy on Kubernetes (minikube with Calico, so NetworkPolicy is enforced)

Tested on WSL 2 (Ubuntu) with 16 GB RAM. minikube gets 4 CPUs and 6 GB, which is enough for all 18 pods.

```bash
minikube start -p ideas --driver=docker --container-runtime=docker --cni=calico --cpus=4 --memory=6144
minikube -p ideas addons enable ingress && minikube -p ideas addons enable metrics-server
eval $(minikube -p ideas docker-env)             # build straight into minikube's Docker
./scripts/build_images.sh dev
kubectl apply -f k8s/00-namespace.yaml
kubectl -n idea-validator create secret generic app-secrets \\
  --from-literal=POSTGRES_PASSWORD=... --from-literal=JWT_SECRET=... \\
  --from-literal=LLM_UPSTREAM_KEY=... --from-literal=GITHUB_TOKEN=... --from-literal=EVAL_PASSWORD=...
kubectl apply -k k8s/
kubectl -n idea-validator get pods -w            # wait until everything is Running
```

Open the UI (no hosts-file edit needed: browsers resolve `*.localhost` to your own machine):

```bash
kubectl -n ingress-nginx port-forward svc/ingress-nginx-controller 8080:80
# then open http://ideas.localhost:8080
kubectl -n idea-validator port-forward svc/agentops 8002:8000   # dashboard: http://localhost:8002/dashboard
```

**Hosted model.** All model calls leave the cluster through M5 (`/llm/v1/chat/completions`). We used the
OpenRouter free tier: in `k8s/10-app-config.yaml` set `LLM_UPSTREAM=https://openrouter.ai/api/v1` and a
`:free` model in `LLM_MODEL`, and put the key in `LLM_UPSTREAM_KEY`. The free tier allows about 50 calls a
day, which is roughly 8 validations (6 scores each). The fine-tuned scorer (M10) is the primary model; its
Deployment (`k8s/31-model-server.yaml`) is commented out of the kustomization on a 6 GB minikube, so the
scorer falls back to the hosted model and logs each fallback.

**After restarting the laptop:** `minikube start -p ideas`, then wait for the pods. Data in Postgres is kept.

'''
s = s[:start] + deploy + s[end:]

if "## Delivery pipeline (Jenkins, local)" not in s:
    jenkins = '''## Delivery pipeline (Jenkins, local)

`Jenkinsfile` is the full design (13 images, registry push, nightly evaluation). `Jenkinsfile.local` is the
version we ran on a laptop: tests → build → load into minikube → rolling deploy → smoke test, with an
automatic `kubectl rollout undo` if anything fails after the deploy starts.

```bash
eval $(minikube -p ideas docker-env -u)          # use the normal Docker, not minikube's
docker build -t iv-jenkins ci/jenkins
kubectl config view --flatten --minify --context ideas > ~/jenkins-kubeconfig
sed -i "s|server: .*|server: https://$(minikube -p ideas ip):8443|" ~/jenkins-kubeconfig
docker run -d --name jenkins -u root -p 8090:8080 --network ideas \\
  -v jenkins_home:/var/jenkins_home -v /var/run/docker.sock:/var/run/docker.sock \\
  -v ~/jenkins-kubeconfig:/kube/config:ro -e KUBECONFIG=/kube/config iv-jenkins
```

At http://localhost:8090 create a Pipeline job from SCM (this repository, script path `Jenkinsfile.local`).
Tick `SIMULATE_BAD_RELEASE` to ship an image that crashes on start and watch the automatic rollback.

'''
    s = s.replace("## Change the rules", jenkins + "## Change the rules", 1)
readme.write_text(s)

# Ingress: also answer on ideas.localhost (works in any browser without editing /etc/hosts)
ing_path = Path("k8s/41-ingress.yaml")
ing = yaml.safe_load(ing_path.read_text())
rules = ing["spec"]["rules"]
if not any(r.get("host") == "ideas.localhost" for r in rules):
    rules.append({**rules[0], "host": "ideas.localhost"})
    ing_path.write_text(yaml.safe_dump(ing, sort_keys=False))
print("README and Ingress updated")
