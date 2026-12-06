#!/usr/bin/env bash
set -euo pipefail
umask 077
root="$RUNNER_TEMP/review-package"
test -f "$root/measurements.json"
if [[ -d candidate/artifacts ]]; then
  cp -a candidate/artifacts "$root/artifacts"
  # Optional trajectories can reproduce task inputs; the underlying files are never published.
  find "$root/artifacts" -mindepth 2 -maxdepth 2 -name trajectory.json -type f -delete
fi
tar -czf "$RUNNER_TEMP/ple-review.tar.gz" -C "$root" .
openssl cms -encrypt -binary -aes-256-gcm -outform DER \
  -in "$RUNNER_TEMP/ple-review.tar.gz" -out "$RUNNER_TEMP/ple-review.cms" \
  driver/.github/competition/output-review.pem
