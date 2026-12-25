"""List the Vertex AI endpoints, models and tuning jobs left in your project, in the "us" multi-region
and in us-central1 (read-only). Run it after tools/delete_tuned.py to check that nothing is left.

Usage inside the gemini-finetuner container:
    python tools/list_leftovers.py
"""
import os
import sys

if len(sys.argv) != 1 or sys.argv[1:2] in (["-h"], ["--help"]):
    print(__doc__)
    sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)

import google.auth
from google.auth.transport.requests import AuthorizedSession

creds, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
s = AuthorizedSession(creds)
project = os.environ["GCP_PROJECT"]
for loc, host in [("us", "https://aiplatform.us.rep.googleapis.com"), ("us-central1", "https://us-central1-aiplatform.googleapis.com")]:
    for kind in ["endpoints", "models", "tuningJobs"]:
        r = s.get(f"{host}/v1/projects/{project}/locations/{loc}/{kind}")
        items = r.json().get(kind, []) if r.ok else []
        summary = [(i["name"].split("/")[-1], i.get("displayName") or i.get("tunedModelDisplayName"), i.get("state")) for i in items]
        print(f"{loc} {kind}: HTTP {r.status_code}, {len(items)} {summary if items else ''}")
