#!/usr/bin/env bash
# Start the actual Gemma 4 26B A4B instruction model on the ephemeral Docker host.
set -euo pipefail
umask 077
work="$RUNNER_TEMP/ple-gemma"
mkdir -p "$work"
cd "$work"
if [[ "${GITHUB_ACTIONS:-}" == true && "${RUNNER_ENVIRONMENT:-}" == github-hosted ]]; then
  # These toolchains are not used by this project and are restored on the next job.
  if (( $(df -Pk "$work" | awk 'NR==2{print $4}') < 44000000 )); then
    sudo rm -rf -- /usr/local/lib/android/sdk /usr/share/dotnet /opt/ghc
  fi
fi
df -h "$work"
curl -fLsS --retry 3 -o runtime.tgz https://github.com/ggml-org/llama.cpp/releases/download/b13030/llama-b13030-bin-ubuntu-x64.tar.gz
echo 'c2346f8fec68a454e66fb6afb9586b7bd76d4e2fd2a68cd317d57139ec28218e  runtime.tgz' | sha256sum -c -
curl -fLsS --retry 3 -o model.gguf https://huggingface.co/unsloth/gemma-4-26B-A4B-it-GGUF/resolve/c099eb48e663fd284577b04978a94ffccb261841/gemma-4-26B-A4B-it-UD-Q2_K_XL.gguf
echo '2a1d26dfe6ea00a467940a5728316af6edb366bbdba950d65b85d232392fb658  model.gguf' | sha256sum -c -
tar -xzf runtime.tgz
server=$(find "$work" -type f -name llama-server -print -quit)
test -x "$server"
export LD_LIBRARY_PATH="$(dirname "$server"):${LD_LIBRARY_PATH:-}"
bridge=$(docker network inspect bridge --format '{{(index .IPAM.Config 0).Gateway}}')
openssl rand -hex 32 > server.key
read -r model_key < server.key
echo "::add-mask::$model_key"
printf 'MODEL_PROXY_URL=http://%s:8090\nMODEL_PROXY_KEY=%s\nJUDGE_MODEL=gemma-4-26b\n' "$bridge" "$model_key" > local.env
"$server" -m model.gguf --alias gemma-4-26b,gemma-4-26b-judge --host "$bridge" --port 8090 \
  --api-key-file "$work/server.key" --jinja -c 16384 -np 1 -t 3 -tb 3 > server.log 2>&1 &
pid=$!
for _ in {1..110}; do
  if ! kill -0 "$pid" 2>/dev/null; then
    echo 'The local Gemma server exited during startup.'
    tail -c 1600 server.log
    exit 1
  fi
  if curl -fsS --max-time 3 -o /dev/null -H "Authorization: Bearer $model_key" "http://$bridge:8090/v1/models" 2>/dev/null; then
    echo 'The authenticated local Gemma model is ready.'
    exit 0
  fi
  sleep 2
done
echo 'Gemma did not become ready within the model loading budget.'
exit 1
