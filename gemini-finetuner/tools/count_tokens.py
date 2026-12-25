"""Count the tokens of the uploaded tuning dataset with Vertex AI count_tokens (free), to estimate the
tuning cost before you start the job. Reads the files straight from the bucket the job will use.

Usage inside the gemini-finetuner container, after `python cli.py --upload` in dataset-creator:
    python tools/count_tokens.py
"""
import json
import os
import sys

if len(sys.argv) != 1 or sys.argv[1:2] in (["-h"], ["--help"]):
    print(__doc__)
    sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)

from google import genai
from google.cloud import storage

bucket = storage.Client().bucket(os.environ["GCS_BUCKET_NAME"])
client = genai.Client(vertexai=True, project=os.environ["GCP_PROJECT"], location="global")
for name in ["train.jsonl", "test.jsonl"]:
    lines = bucket.blob(f"llm-finetune-dataset-small/{name}").download_as_text().splitlines()
    contents = [turn for line in lines if line.strip() for turn in json.loads(line)["contents"]]
    n = client.models.count_tokens(model="gemini-3.1-flash-lite", contents=contents).total_tokens
    print(f"{name}: {len(lines)} examples, {n} tokens")
