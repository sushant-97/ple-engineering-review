Repository [sushant-97/ple-engineering-review](https://github.com/sushant-97/ple-engineering-review)  
Submission commit [30117d42e61b8764af2fb3346b1d79017755405a](https://github.com/sushant-97/ple-engineering-review/tree/30117d42e61b8764af2fb3346b1d79017755405a)  
Model `google-cloud/gemma-4-26b` · Main Track

## What the agent does

A workbook and its JSON export can agree on every value and still carry the same unit error. Our Pi-based agent first saves a usable version of the requested deliverable. It then selects one requirement that could change an engineering decision, traces it to its governing project file and units, and independently recomputes a quantity or tests a property of the saved file. If the result disagrees with the deliverable, the agent corrects the file and repeats the check. Missing evidence is recorded in the form the task permits.

Pi operates the engineering application through the organizer’s task bridge. Our harness exposes small application-tool catalogs directly, up to eight tools per catalog and 8 KiB across catalogs. It discovers tools from larger catalogs on demand. The engineering review, catalog selection, and time budget are our changes to the Apache-2.0 Pi starter.

![Engineering review and deliverable verification](https://raw.githubusercontent.com/sushant-97/ple-engineering-review/ea356fa1b7650aee72510773716cb21e3c85073f/media/architecture.png)

## Public development results

In the first two Gemma trials the official local evaluator returned 0.000 on both seismic diaphragm shear and the engineer’s estimate. The seismic trial ran for 814 seconds and used 20,890 input tokens (14,662 cached) and 863 output tokens. The estimate trial ran for 816 seconds and used 49,171 input tokens (43,636 cached) and 2,536 output tokens.

Both runs ended with the harness’s stop message. Seismic produced no file at the required path. The estimate run created an intermediate CSV from project records. We withheld that CSV from the public repository and retained the official export manifest, which records the omission. The submission kit accepts this commit’s artifact layout and identifies one task with a gradable final message, one empty task, and 27 missing tasks. The two scores above are local pilot results. The full 29-task evaluation is in progress. [Pilot measurements and token counts](https://github.com/sushant-97/ple-engineering-review/blob/9d763e90e53d9151e9a7364a83f8b04eadb9e036/audit/pilot-measurements.json) · [Full evaluation](https://github.com/sushant-97/ple-engineering-review/actions/runs/47672244319)

The development runner served the Gemma 4 26B A4B instruction model on CPU using the UD-Q2_K_XL quantization. Each agent had a 15-minute ceiling, a 16,384-token context, and a 2,048-token maximum response. The hosted competition evaluator controls inference precision and the official rubric judge. Our local rubric scores use Gemma as judge. Deterministic checks use the organizer’s unmodified verifier. [Candidate harness](https://github.com/sushant-97/ple-engineering-review/tree/0789f95fa00e48106decb45404e6d28359f9e39c) · [Evaluation runs](https://github.com/sushant-97/ple-engineering-review/actions/workflows/competition-eval.yml)

The two pilots incurred $0 in model API charges. At Google Cloud’s published rates of $0.15 per million uncached input tokens, $0.015 per million cache hits and $0.60 per million output tokens, the agent usage would cost $0.00167 for seismic and $0.00301 for the estimate. The estimates exclude judging and runner time. The organizer’s separate three-run Pi comparison reports 0.270 at $2.24 per task for Gemini 3.8 Flash and 0.474 at $13.29 for Claude Opus 5.5 across all 29 tasks. [Google Cloud pricing](https://cloud.google.com/model-garden/pricing) · [Organizer dev leaderboard](https://ple-bench.com/leaderboard?set=dev)

![Local score against estimated agent cost](https://raw.githubusercontent.com/sushant-97/ple-engineering-review/9d763e90e53d9151e9a7364a83f8b04eadb9e036/media/agent-cost.png)

## A controlled test on a second model

We tested the effect of the review prompt on the public seismic task with Qwen3-4B-Instruct-2507 (Q4_K_M). The control restored the starter system prompt. Both variants used the same application-tool handling, CPU configuration, context limit and deadline. Each scored 0.000 in 813 seconds. The control used 40,389 input and 1,987 output tokens. The review used 35,190 input and 2,023 output tokens. The review reduced input use by 12.9% in this pair. A single zero-score pair provides no evidence of an accuracy gain. The Gemma candidate also received the instruction to save an early deliverable, so the two model runs change more than model choice. [Matched runs](https://github.com/sushant-97/ple-engineering-review/actions/runs/47668787429)

## Where the agent fails

In the first Qwen integration run the agent finished the application-tool exercise after seven requests without creating the required file. Exposing small catalogs directly let the same model complete both the application-tool and file-writing checks. Gemma subsequently passed both checks. A successful exercise establishes that the model can use the interface. The matched seismic score shows how much harder it is to complete the engineering work. [First exercise](https://github.com/sushant-97/ple-engineering-review/actions/runs/47664152286) · [After the tool change](https://github.com/sushant-97/ple-engineering-review/actions/runs/47665164179)

The two measured Gemma failures show the difference between inspecting files and delivering the requested work. We have begun testing an alternative that saves an engineering assessment from project records before a long tool call. A further variant writes a syntactically checked first implementation when the task explicitly asks for a Python file. Each variant has its own pinned revision and its results are separate from this submission.

![Pilot outcomes and unmeasured tasks across the 29-task public set](https://raw.githubusercontent.com/sushant-97/ple-engineering-review/9d763e90e53d9151e9a7364a83f8b04eadb9e036/media/agent-outcomes.png)

## Why independently check the saved output

We audited the organizer’s published seismic workbook and JSON. All 48 wall-force values agreed between files, and two base-shear equations matched independently. We then multiplied both exports’ base-shear entries by 1,000 in disposable copies. The cross-file comparison still passed. Independently computing from the source values caught both introduced errors. Replaying the original, unaltered organizer artifacts with the official verifier reproduced 0.315966. This audit tests one error mechanism and makes no claim about the cause of the remaining lost credit. [Audit code and counts](https://github.com/sushant-97/ple-engineering-review/tree/0a4946bc9530dbb9d94b77cf21e42253bf0c4dc1/audit) · [Grader replay](https://github.com/sushant-97/ple-engineering-review/actions/runs/47668790421)
