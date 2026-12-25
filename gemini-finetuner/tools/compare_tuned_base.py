"""Send the same prompts to the tuned endpoint and to the base model (both served from the "us"
multi-region, with the settings of cli.py --chat) and count the training data's catchphrases in each
answer. Six generate calls in all.

Usage inside the gemini-finetuner container:
    python tools/compare_tuned_base.py projects/<project number>/locations/us/endpoints/<id>
"""
import os
import sys

if len(sys.argv) != 2 or sys.argv[1:2] in (["-h"], ["--help"]):
    print(__doc__)
    sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)

from google import genai
from google.genai import types

endpoint = sys.argv[1]
client = genai.Client(vertexai=True, project=os.environ["GCP_PROJECT"], location="us",
                      http_options=types.HttpOptions(base_url="https://aiplatform.us.rep.googleapis.com"))
cfg = types.GenerateContentConfig(max_output_tokens=3000, temperature=0.75, top_p=0.95)   # as in cli.py
PHRASES = ["Pavlos", "Good question", "Glad you ask", "I have slides", "I knew you", "rule number 672",
           "easy peazy", "rock and roll", "Dazzle me", "jazz it up", "we are golden",
           "my grandmother could do this", "best friend going forward", "Look at this horse", "sliced bread"]
prompts = ["How is cheese made in Greece? Answer pavlos style?",      # the cli.py --chat query
           "What is the role of rennet in cheese making?",            # a training-set question
           "Why is the sky blue?"]                                    # unrelated, as in the notebook
for p in prompts:
    for label, model in [("TUNED", endpoint), ("BASE", "gemini-3.1-flash-lite")]:
        r = client.models.generate_content(model=model, contents=p, config=cfg)
        text = r.text or ""
        hits = [ph for ph in PHRASES if ph.lower() in text.lower()]
        u = r.usage_metadata
        print(f"=== {label} | {p}")
        print(f"{len(text)} chars | catchphrases: {hits} | tokens prompt/answer/thinking: "
              f"{u.prompt_token_count}/{u.candidates_token_count}/{u.thoughts_token_count}")
        print(" ".join(text.split())[:700], "...\n")
