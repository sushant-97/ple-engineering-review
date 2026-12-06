# Independent engineering checks for file-producing agents

This repository contains a Pi-based entry for Physical-Engineering’s Last Exam. Before finishing a task, the agent reopens its deliverable, selects one governing requirement and traces the evidence back to a project source. It recomputes a quantity or tests the saved file, then corrects any discrepancy it can substantiate.

The starting implementation is the organizer’s [Pi template](https://github.com/physical-engineerings-last-exam/submission-template/tree/22c26a93a9e4974b16e4351faab0e860ff9fb24f). The review prompt and application-tool selection live in `harness.py`. The WebSocket task bridge, document tools, Pi dependency lock and model interface come from the template. The runtime receives its model credentials from the evaluator. The comparison code on `main` retains the starter’s Claude model declaration. The submitted `gemma-entry` branch declares `google-cloud/gemma-4-26b`.

The first Qwen CPU test passed the official model, WebSocket and file-writing checks. The agent did not produce the required file in the application-tool check. The revised harness exposes tools from small MCP catalogs directly, up to eight tools per server and 8 KiB of definitions across servers. It enables search for larger catalogs and for servers that are still starting. The size limit protects the model’s context on projects with many tools.

## Kaggle entry

The [submitted Main Track writeup](https://www.kaggle.com/competitions/physical-engineerings-last-exam/writeups/independent-engineering-checks-for-file-producing) links the [competition commit](https://github.com/sushant-97/ple-engineering-review/tree/30117d42e61b8764af2fb3346b1d79017755405a). It contains the exact tested Gemma harness and the first two development trials’ final messages. Both trials earned zero locally. The public copy withholds an intermediate estimate CSV extracted from project records. The original manifest preserves its provenance. The competition kit accepted one task’s final message, found the seismic task empty, and listed the remaining 27 as missing.

The [measurement record](https://github.com/sushant-97/ple-engineering-review/blob/9d763e90e53d9151e9a7364a83f8b04eadb9e036/audit/pilot-measurements.json) includes the controlled Qwen comparison. The [full development run](https://github.com/sushant-97/ple-engineering-review/actions/runs/47672244319) evaluates the frozen Gemma harness across all 29 tasks.

## Reproduce the comparison

Place this repository beside the [evaluation kit](https://github.com/google-research/ple/tree/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2) and a separate checkout of the Pi template at the revision linked above. Use the same solver, budget, dataset revision and judge for the two live runs. Configure gated dataset access and the model endpoint outside both entries using the [kit instructions](https://github.com/google-research/ple/blob/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2/eval/README.md).

The commands below compare the complete organizer template with this entry. The CPU workflow tests the review prompt in isolation by keeping the tool selection, local model, context, 15-minute agent ceiling and generation settings identical in both runs. It restores only the organizer’s original prompt for the control. The local model is Qwen3-4B-Instruct-2507, quantized as Q4_K_M. A local development score is specific to that model.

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
