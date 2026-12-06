"""Publish aggregate measurements only. Keep gated task material on the worker."""

import json
import math
import os
import pathlib
import sys


def report(variant, directory):
    result = directory / "results.json"
    if not result.is_file():
        log = directory.with_suffix(".log").read_text(errors="replace").lower()
        signs = [s for s in ("401", "403", "gated", "no space left", "timeout", "out of memory") if s in log]
        raise SystemExit(f"{variant}: no result file. Indicators: {', '.join(signs) or 'none'}")
    document = json.loads(result.read_text())
    expected = ["seismic-diaphragm-shear"]
    if [row["id"] for row in document["tasks"]] != expected:
        raise SystemExit("Unexpected task selection.")
    row = document["tasks"][0]
    tokens = {k: v for k, v in (row.get("tokens") or {}).items()
              if isinstance(k, str) and k in {"input", "output", "cache_read", "input_tokens",
                                               "output_tokens", "cache_read_tokens"}
              and type(v) in (int, float) and math.isfinite(v)}
    result_line = (f"{variant} | {row['id']} | measured={row['measured']} | "
                   f"score={row['score']:.6f} | seconds={row['seconds']} | tokens={tokens}")
    print(result_line)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
        print(result_line, file=summary)
    return row["measured"] is True


if __name__ == "__main__":
    sys.exit(0 if report(sys.argv[1], pathlib.Path(sys.argv[2])) else 1)
