"""Delete a tuned Gemini model and its endpoint (Vertex AI REST, as the service account), then check.

Usage inside the gemini-finetuner container, with the names that tools/job_status.py prints:
    python tools/delete_tuned.py projects/<number>/locations/us/endpoints/<id> projects/<number>/locations/us/models/<id>@1

Steps: undeploy every model from the endpoint, delete the endpoint, delete the model, then GET both
(404 = gone). Each step waits for its long-running operation to finish.
"""
import sys
import time

if len(sys.argv) != 3 or sys.argv[1:2] in (["-h"], ["--help"]):
    print(__doc__)
    sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)

import google.auth
from google.auth.transport.requests import AuthorizedSession

endpoint, model = sys.argv[1], sys.argv[2].split("@")[0]
creds, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
s = AuthorizedSession(creds)


def host(path):
    # the API host follows the resource's location: multi-region "us" or a single region
    location = path.split("/")[3]
    return "https://aiplatform.us.rep.googleapis.com" if location == "us" else f"https://{location}-aiplatform.googleapis.com"


def call(method, path, **kw):
    r = s.request(method, f"{host(path)}/v1/{path}", **kw)
    if r.status_code >= 400:
        raise SystemExit(f"{method} {path}: HTTP {r.status_code} {r.text[:500]}")
    return r.json() if r.text else {}


def wait(op, what):
    for _ in range(120):
        if op.get("done"):
            print(what, "->", "error " + str(op["error"]) if "error" in op else "done")
            return
        time.sleep(5)
        op = call("GET", op["name"])
    raise SystemExit(f"{what}: operation still running after 10 min: {op['name']}")


ep = call("GET", endpoint)
for dm in ep.get("deployedModels", []):
    print("undeploying", dm["id"], "model", dm.get("model"))
    wait(call("POST", f"{endpoint}:undeployModel", json={"deployedModelId": dm["id"]}), "undeploy")
wait(call("DELETE", endpoint), "delete endpoint")
wait(call("DELETE", model), "delete model")
for name in (endpoint, model):
    print("GET", name.split("/")[-2], "after delete: HTTP", s.get(f"{host(name)}/v1/{name}").status_code)
