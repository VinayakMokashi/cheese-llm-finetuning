"""Print the state of a Vertex AI tuning job and, once it is done, its tuned model, endpoint and
billable tokens. The endpoint is what `python cli.py --chat` needs in MODEL_ENDPOINT.

Usage inside the gemini-finetuner container, with the job name that `python cli.py --train` prints:
    python tools/job_status.py projects/<project number>/locations/us-central1/tuningJobs/<id>
"""
import os
import sys

if len(sys.argv) != 2 or sys.argv[1:2] in (["-h"], ["--help"]):
    print(__doc__)
    sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)

from google import genai

name = sys.argv[1]
client = genai.Client(vertexai=True, project=os.environ["GCP_PROJECT"], location=name.split("/")[3])
job = client.tunings.get(name=name)
print("state:", job.state)
print("created:", job.create_time, "| started:", job.start_time, "| ended:", job.end_time)
if job.error:
    print("error:", job.error)
if job.tuned_model:
    print("tuned model:", job.tuned_model.model)
    print("endpoint:", job.tuned_model.endpoint)
stats = getattr(job.tuning_data_stats, "supervised_tuning_data_stats", None) if job.tuning_data_stats else None
if stats:
    print("billable tokens:", stats.total_billable_token_count, "| examples:", stats.tuning_dataset_example_count,
          "| steps:", stats.tuning_step_count)
