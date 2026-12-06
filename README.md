# Independent engineering checks

This Pi-based agent produces engineering deliverables through the competition’s isolated task environment. It saves a usable first version, then reopens the delivered file and independently checks one consequential requirement against the project source. It can correct an error and run the check again. The task bridge and locked Pi dependencies come from [Google’s Apache-2.0 starter](https://github.com/physical-engineerings-last-exam/submission-template/tree/22c26a93a9e4974b16e4351faab0e860ff9fb24f).

Small application-tool catalogs are exposed as ordinary function calls. Larger catalogs use tool search. Across the task the agent declares at most 8 KiB of small-catalog schemas directly. The agent uses a 15-minute time budget, a 16,384-token model context and a maximum of 2,048 tokens per response. Actual limits also respect the evaluator’s deadline.

The declared model is Google’s Gemma 4 26B A4B, served through the competition’s OpenAI-compatible interface. Local CPU tests use the instruction-tuned model in Unsloth’s UD-Q2_K_XL quantization. The hosted evaluator controls the model serving precision and hardware. The local runner and model come from the [workflow repository](https://github.com/sushant-97/ple-engineering-review/tree/main).

When project records are available, an early model call samples a bounded set of text, PDF, and spreadsheet records and saves a preliminary assessment. Pi receives that assessment to verify and develop. This preserves substantive work if the session ends during a tool call. Its tokens count toward total agent usage.

For an explicitly named Python deliverable in a project output directory, that first call instead produces source code. The harness parses it and saves it to the requested location when it is empty, missing, or contains only functions awaiting implementation. Pi then tests or revises the result. The writer preserves the public signatures of a provided scaffold and leaves existing implementations available for ordinary edits.
