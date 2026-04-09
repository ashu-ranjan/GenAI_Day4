"""
Fine-Tuning Guide for HealthBlog AI
====================================
This script demonstrates how to upload the fine-tuning dataset
to OpenAI and create a fine-tuned model with a consistent
patient-education writing style.

Usage:
    python finetune_guide.py --api-key sk-... --action upload
    python finetune_guide.py --api-key sk-... --action train --file-id file-xxx
    python finetune_guide.py --api-key sk-... --action status --job-id ftjob-xxx

Dataset: finetune_dataset.jsonl
       Each line = {"messages": [system, user, assistant]} in OpenAI chat format.
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from openai import OpenAI
except ImportError:
    print("Install openai: pip install openai")
    sys.exit(1)


DATASET_PATH = Path(__file__).parent / "finetune_dataset.jsonl"


# ── Helpers ───────────────────────────────────────────────────────────────────

def validate_dataset(path: Path) -> int:
    """Validate JSONL format and return record count."""
    count = 0
    with open(path) as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as e:
                raise ValueError(f"Line {i}: invalid JSON — {e}")
            if "messages" not in record:
                raise ValueError(f"Line {i}: missing 'messages' key")
            roles = [m.get("role") for m in record["messages"]]
            if "system" not in roles or "user" not in roles or "assistant" not in roles:
                raise ValueError(f"Line {i}: messages must include system, user, assistant roles")
            count += 1
    return count


def upload_dataset(client: OpenAI, path: Path) -> str:
    """Upload dataset file and return file ID."""
    print(f"Validating dataset at {path}...")
    count = validate_dataset(path)
    print(f"  ✅ {count} training examples validated.")

    print("Uploading to OpenAI Files API...")
    with open(path, "rb") as f:
        response = client.files.create(file=f, purpose="fine-tune")

    file_id = response.id
    print(f"  ✅ File uploaded: {file_id}")
    return file_id


def create_fine_tune_job(client: OpenAI, file_id: str, model: str = "gpt-4o-mini-2024-07-18") -> str:
    """Create a fine-tuning job and return job ID."""
    print(f"Creating fine-tuning job with model '{model}'...")
    job = client.fine_tuning.jobs.create(
        training_file=file_id,
        model=model,
        hyperparameters={
            "n_epochs": 3,          # 3 epochs is usually sufficient for style transfer
        },
        suffix="healthblog",       # Model will be: gpt-4o-mini-...:healthblog
    )
    job_id = job.id
    print(f"  ✅ Fine-tuning job created: {job_id}")
    print(f"  ℹ️  Status: {job.status}")
    print(f"  ℹ️  This may take 10–30 minutes. Run --action status to check progress.")
    return job_id


def check_job_status(client: OpenAI, job_id: str):
    """Print current status of a fine-tuning job."""
    job = client.fine_tuning.jobs.retrieve(job_id)
    print(f"\n Fine-Tuning Job: {job_id}")
    print(f"  Status       : {job.status}")
    print(f"  Model        : {job.model}")
    print(f"  Created      : {job.created_at}")
    if job.finished_at:
        print(f"  Finished     : {job.finished_at}")
    if job.fine_tuned_model:
        print(f"\n  ✅ Fine-tuned model ready: {job.fine_tuned_model}")
        print(f"\n  To use in app.py, set model_choice to: {job.fine_tuned_model}")
    if job.error:
        print(f"\n  ❌ Error: {job.error}")

    # Show recent events
    events = client.fine_tuning.jobs.list_events(job_id, limit=5)
    if events.data:
        print("\n  Recent events:")
        for ev in reversed(events.data):
            print(f"    [{ev.level}] {ev.message}")


def list_jobs(client: OpenAI):
    """List recent fine-tuning jobs."""
    jobs = client.fine_tuning.jobs.list(limit=10)
    if not jobs.data:
        print("No fine-tuning jobs found.")
        return
    print(f"\n{'ID':<30} {'Model':<30} {'Status':<15} {'Fine-tuned Model'}")
    print("-" * 100)
    for job in jobs.data:
        ft_model = job.fine_tuned_model or "—"
        print(f"{job.id:<30} {job.model:<30} {job.status:<15} {ft_model}")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="HealthBlog AI — Fine-Tuning Helper")
    parser.add_argument("--api-key", required=True, help="OpenAI API key")
    parser.add_argument(
        "--action",
        choices=["validate", "upload", "train", "status", "list"],
        required=True,
        help=(
            "validate: check dataset format | "
            "upload: upload dataset to OpenAI | "
            "train: start fine-tuning job | "
            "status: check job status | "
            "list: list all jobs"
        ),
    )
    parser.add_argument("--file-id", help="File ID (required for --action train)")
    parser.add_argument("--job-id",  help="Job ID  (required for --action status)")
    parser.add_argument("--model",   default="gpt-4o-mini-2024-07-18", help="Base model for fine-tuning")
    args = parser.parse_args()

    client = OpenAI(api_key=args.api_key)

    if args.action == "validate":
        count = validate_dataset(DATASET_PATH)
        print(f"✅ Dataset valid: {count} examples in {DATASET_PATH}")

    elif args.action == "upload":
        upload_dataset(client, DATASET_PATH)

    elif args.action == "train":
        if not args.file_id:
            print("❌ --file-id is required for --action train")
            sys.exit(1)
        create_fine_tune_job(client, args.file_id, args.model)

    elif args.action == "status":
        if not args.job_id:
            print("❌ --job-id is required for --action status")
            sys.exit(1)
        check_job_status(client, args.job_id)

    elif args.action == "list":
        list_jobs(client)


if __name__ == "__main__":
    main()
