"""Run official tasks serially. Emit only numeric results and discard task inputs after use."""

import json
import math
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time

import yaml

KIT = pathlib.Path.cwd()
ENTRY = KIT.parent / "candidate"
SCRATCH = pathlib.Path(os.environ["RUNNER_TEMP"])
EXPORT = SCRATCH / "review-package"
MODEL_ENV = SCRATCH / "ple-gemma" / "local.env"
DOMAINS = {"structural": "Structural engineering", "electrical": "Electrical engineering",
           "civil": "Civil engineering", "mechanical": "Mechanical engineering"}
SIGNS = ("no space left", "out of memory", "permission denied", "connection refused",
         "timed out", "deadline exceeded", "429", "401", "403", "gated", "context length",
         "context_length", "manifest unknown", "port is already allocated", "no such image")
TOKEN_KEYS = {"input", "output", "cache", "cache_read", "input_tokens", "cache_read_tokens",
              "output_tokens", "n_input_tokens", "n_output_tokens", "n_cache_tokens"}
sys.path.insert(0, str(KIT))
from kit import artifacts, export  # The checked-out evaluator supplies both modules.


def finite_number(value):
    return type(value) in (float, int) and math.isfinite(value)


def score_one(task, dev):
    out = SCRATCH / "ple-task" / task
    out.parent.mkdir(exist_ok=True)
    log = out.with_suffix(".log")
    started = time.monotonic()
    with log.open("w") as stream:
        run = subprocess.run(
            ["uv", "run", "python", "eval/run.py", str(ENTRY), "--tasks", task,
             "--env-file", str(MODEL_ENV), "--trials", "1", "--attempts", "1", "--no-export", "--out", str(out)],
            stdout=stream, stderr=subprocess.STDOUT, check=False)
    item = {"task": task, "measured": False, "elapsed_worker_sec": round(time.monotonic() - started, 1)}
    saved = out / "results.json"
    if saved.is_file():
        data = json.loads(saved.read_text())
        if len(data["tasks"]) != 1 or data["tasks"][0]["id"] != task:
            raise RuntimeError("The evaluator returned an unexpected task.")
        row = data["tasks"][0]
        item["measured"] = row["measured"] is True
        item["score"] = row["score"] if item["measured"] and finite_number(row["score"]) else None
        item["agent_and_verifier_sec"] = row["seconds"] if finite_number(row.get("seconds")) else None
        item["tokens"] = {key: value for key, value in (row.get("tokens") or {}).items()
                          if key in TOKEN_KEYS and finite_number(value)}
        if re.fullmatch(r"[0-9a-f]{40}", data.get("tasks_revision") or ""):
            item["dataset_commit"] = data["tasks_revision"]
        kind = row.get("kind", "")
        if kind in {"graded", "evaluator", "agent", "grader", "no trial", "completed", "harness"}:
            item["outcome_kind"] = kind
    # Merge only exports made by THIS invocation. Previous entry artifacts cannot mask a failed run.
    fresh = out / "artifacts"
    manifest = fresh / "manifest.json"
    item["exported"] = False
    item["usable"] = False
    if manifest.is_file() and task in json.loads(manifest.read_text()).get("tasks", {}):
        item["exported"] = task in export.into_entry(fresh, EXPORT, dev, history=False, run=True)
        item["usable"] = task in artifacts.review_directory(out, dev, harness=False).usable
    if run.returncode or not item["measured"]:
        with log.open("rb") as handle:
            handle.seek(max(0, log.stat().st_size - 250000))
            tail = handle.read().decode(errors="replace").lower()
        item["indicators"] = [marker for marker in SIGNS if marker in tail]
    print(json.dumps(item, separators=(",", ":")), flush=True)
    shutil.rmtree(out, ignore_errors=True)
    log.unlink(missing_ok=True)
    return item


def main(group):
    published = yaml.safe_load((KIT / "eval/dev_set.yaml").read_text())["tasks"]
    if group == "pilot":
        chosen = ["seismic-diaphragm-shear"]
    elif group == "rubric-pilot":
        chosen = ["engineers-estimate-check"]
    elif group.startswith("task-"):
        chosen = [group.removeprefix("task-")]
    else:
        domain, _, half = group.partition("-")
        if domain not in DOMAINS or half not in {"", "a", "b"}:
            raise ValueError("Unknown dev-set group")
        chosen = [task["id"] for task in published if task["domain"] == DOMAINS[domain]]
        mid = (len(chosen) + 1) // 2
        if half == "a":
            chosen = chosen[:mid]
        elif half == "b":
            chosen = chosen[mid:]
    assert chosen and set(chosen) <= {task["id"] for task in published}
    EXPORT.mkdir(exist_ok=True)
    dev = artifacts.load_dev_set(artifacts.DEV_SET_FILE)
    results = []
    for task in chosen:
        print(f"Testing {task}", flush=True)
        results.append(score_one(task, dev))
        (EXPORT / "measurements.json").write_text(json.dumps(results, indent=2))
    complete = sum(r["measured"] and r["exported"] for r in results)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
        print(f"{group}: {complete}/{len(chosen)} measured with an official export.", file=summary)
        for row in results:
            print(f"- {row['task']}: {row.get('score')} (measured={row['measured']}, exported={row['exported']})", file=summary)
    return 0 if complete == len(chosen) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
