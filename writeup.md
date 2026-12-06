Repository under test: https://github.com/sushant-97/ple-engineering-review  
Tested engineering harness commit: `68771a0b1e42f1db76037f3ed2cb0fb76f8b1935`  
Track: Main. The modified agent’s 29-task run and final submission commit are pending.

## What the agent checks

A finished spreadsheet can agree with a companion JSON file because both were written from the same mistaken calculation. Our Pi-based harness asks the agent to reopen the file it will deliver, choose one requirement that could change the engineering decision and trace it to the relevant project source, revision and units. It then recomputes a quantity or tests a saved property. A disagreement sends the agent back to the file for a correction and a second check. When evidence is missing, the agent records the open point in the form the project allows.

The WebSocket bridge, file tools and dependency lock come from Google’s Apache-2.0 Pi template. The review prompt and application-tool selection are our changes. The official evaluator keeps the task files and the model endpoint in separate containers. The submitted configuration targets `google-cloud/claude-opus-5-5`. For the integration tests below, the runner served Qwen3-4B-Instruct-2507 (Q4_K_M) on CPU.

![How the engineering review runs](https://raw.githubusercontent.com/sushant-97/ple-engineering-review/ea356fa1b7650aee72510773716cb21e3c85073f/media/architecture.png)

## An observed failure and its repair

The first local-model run passed the model connection, WebSocket and file-writing checks. On the official application-tool exercise the agent finished after seven requests, yet the required file was missing. The stock Pi configuration makes application tools available through a code interface. We changed small tool catalogs to appear directly in the model’s tool list. Larger catalogs remain searchable so they consume less context. The revised agent passed both file-writing exercises with the same model and compute profile.

[First run](https://github.com/sushant-97/ple-engineering-review/actions/runs/47664152286) · [Run after the change](https://github.com/sushant-97/ple-engineering-review/actions/runs/47665164179)

## What an engineering cross-check can establish

We audited the organizer’s published seismic deliverables. All 48 wall-force values agreed across the workbook and the machine-readable record, spanning four wall lines and 12 load cases. Two independent base-shear calculations also matched to the precision shown. In controlled copies, a thousandfold error introduced into both exports still passed the cross-file comparison. Independently recomputing the two base-shear results caught the factor-of-1,000 error in both cases. These were deliberately introduced faults. The official seismic score for the original output was 0.315966, and the two checks do not explain all of the lost credit.

[Audit code and measured counts](https://github.com/sushant-97/ple-engineering-review/tree/0a4946bc9530dbb9d94b77cf21e42253bf0c4dc1/audit)

Across the published Pi reference manifest, four of 29 tasks earned zero, 23 earned partial credit, and two earned full credit. Two of the zero-score tasks had changed files and two had none. The manifest records file changes and final messages separately. Diagnosing the zeroes requires examining what the verifier consumed.

![Published outcomes by discipline](https://raw.githubusercontent.com/sushant-97/ple-engineering-review/ea356fa1b7650aee72510773716cb21e3c85073f/media/reference-outcomes.png)

## Cost and model context

The organizer’s separate public leaderboard averages three runs per model and harness. Its Pi results include Gemini 3.8 Flash at 0.270 and $2.24 per task, and Claude Opus 5.5 at 0.474 and $13.29 per task. Those figures describe the published Pi configuration. The single run in the template manifest averaged 0.491242 across the 29 public tasks. The CPU integration checks reported above do not produce a benchmark score.

![Published score and cost for six Pi model pairings](https://raw.githubusercontent.com/sushant-97/ple-engineering-review/6d65fdb68a580203220154a0896b2e49f2c5d4c8/media/reference-cost.png)

[Organizer dev leaderboard](https://ple-bench.com/leaderboard?set=dev) · [Published Pi template](https://github.com/physical-engineerings-last-exam/submission-template/tree/22c26a93a9e4974b16e4351faab0e860ff9fb24f)

## Controlled run

The matched pilot restores only the organizer’s original system prompt for the control. Both arms use the same application-tool handling, local model weights, 16,384-token context, 2,048-token maximum per response, and 15-minute ceiling per agent. The seismic task has a programmatic grader. For each measured run we will report its normalized score, token use, elapsed time and files delivered. No performance gain for the review prompt has yet been measured.
