"""Prepare a disposable Pi checkout for the CPU comparison on the public dev set."""

import argparse
import ast
import pathlib
import subprocess

MODEL = "qwen3-4b-instruct-2507"


def replace_once(path, before, after):
    text = path.read_text()
    if text.count(before) != 1:
        raise ValueError(f"Unexpected source revision in {path.name}")
    path.write_text(text.replace(before, after))


def prompt_assignment(path):
    text = path.read_text()
    matches = [node for node in ast.parse(text).body if isinstance(node, ast.Assign)
               and any(isinstance(target, ast.Name) and target.id == "NOTE" for target in node.targets)]
    if len(matches) != 1:
        raise ValueError(f"Expected one NOTE assignment in {path.name}")
    return ast.get_source_segment(text, matches[0])


def prepare(folder, control_prompt):
    config = folder / "submission.yaml"
    replace_once(config, "model_api: google-cloud/claude-opus-5-5",
                 f"model_api: openai-compatible/{MODEL}\nmodel_base_url: https://llm.example.org/v1")
    source = folder / "harness.py"
    if control_prompt is not None:
        replace_once(source, prompt_assignment(source), prompt_assignment(control_prompt))
    # Both sides of the comparison use the same context, output and wall-time limits.
    replace_once(source, '"contextWindow": 128000, "maxTokens": 16384',
                 '"contextWindow": 16384, "maxTokens": 2048')
    replace_once(source, '"quietStartup": True,',
                 '"quietStartup": True,\n      "compaction": {"reserveTokens": 2048, "keepRecentTokens": 3072},')
    replace_once(source, 'THINKING = "max"', 'THINKING = "off"')
    replace_once(source, 'import tempfile\n', 'import tempfile\nimport time\n')
    replace_once(source, '  with tempfile.TemporaryDirectory(\n',
                 '  cap = time.monotonic() + 15 * 60\n'
                 '  session.deadline = min(session.deadline, cap) if session.deadline else cap\n'
                 '  with tempfile.TemporaryDirectory(\n')
    subprocess.run(["git", "-C", str(folder), "add", "submission.yaml", "harness.py"], check=True)
    subprocess.run(["git", "-C", str(folder), "-c", "user.name=PLE development run",
                    "-c", "user.email=runner@localhost", "commit", "-m",
                    "Set the documented Qwen CPU development profile"], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=pathlib.Path)
    parser.add_argument("--control-prompt", type=pathlib.Path,
                        help="Use the pinned organizer prompt, holding the rest of this agent fixed.")
    args = parser.parse_args()
    prepare(args.folder, args.control_prompt)
