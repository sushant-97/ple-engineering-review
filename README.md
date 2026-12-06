# Independent engineering checks for file-producing agents

This repository contains a Pi-based entry for Physical-Engineering’s Last Exam. Before finishing a task, the agent reopens its deliverable, selects one governing requirement and traces the evidence back to a project source. It recomputes a quantity or tests the saved file, then corrects any discrepancy it can substantiate.

The starting implementation is the organizer’s [Pi template](https://github.com/physical-engineerings-last-exam/submission-template/tree/22c26a93a9e4974b16e4351faab0e860ff9fb24f). The change is in the system prompt in `harness.py`. The WebSocket task bridge, document tools, Pi dependency lock and model interface come from the template. The runtime receives its model credentials from the evaluator. The entry specifies `google-cloud/claude-opus-5-5`.

## Reproduce the comparison

Place this repository beside the [evaluation kit](https://github.com/google-research/ple/tree/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2) and a separate checkout of the Pi template at the revision linked above. Use the same solver, budget, dataset revision and judge for the two live runs. Configure gated dataset access and the model endpoint outside both entries using the [kit instructions](https://github.com/google-research/ple/blob/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2/eval/README.md).

From the kit directory, with the template in `../submission-template` and this repository in `../ple-engineering-review`, these commands run the comparison.

~~~sh
uv tool install 'harbor==0.20.0' --with websockets
uv run python -m kit validate ../ple-engineering-review
uv run python eval/run.py ../submission-template --tasks seismic-diaphragm-shear --trials 1 --no-export --out runs/seismic-original
uv run python eval/run.py ../ple-engineering-review --tasks seismic-diaphragm-shear --trials 1 --no-export --out runs/seismic-review
~~~

Inspect the fresh `results.json`, verifier output and files delivered by each run. Repeat the comparison on wind diaphragm shear, then across disciplines. A matching arithmetic result establishes consistency for that row. Use the verifier and the actual submitted files to diagnose wider failures.

To export the final entry, run `uv run python eval/run.py ../ple-engineering-review` without `--no-export`. Check the exported directory with `uv run python -m kit artifacts ../ple-engineering-review`, commit the outputs and run `uv run python -m kit check ../ple-engineering-review` on that commit.

## Attribution

The Pi template and its task bridge are copyright Google LLC and distributed under Apache-2.0. The adapted harness uses the same license. The organizer’s published dev scores are reference measurements. Scores for this entry require a run of this entry.
