#!/usr/bin/env bash
# Run the pinned public model on this ephemeral test worker's Docker bridge.
set -euo pipefail
umask 077
work="$RUNNER_TEMP/ple-cpu"
mkdir -p "$work"
cd "$work"
curl -fLsS --retry 3 -o runtime.tgz https://github.com/ggml-org/llama.cpp/releases/download/b13030/llama-b13030-bin-ubuntu-x64.tar.gz
echo 'c2346f8fec68a454e66fb6afb9586b7bd76d4e2fd2a68cd317d57139ec28218e  runtime.tgz' | sha256sum -c -
curl -fLsS --retry 3 -o weights.gguf https://huggingface.co/lmstudio-community/Qwen3-4B-Instruct-2507-GGUF/resolve/4edb920b6f14e3b9284d4502a6485103d72cde05/Qwen3-4B-Instruct-2507-Q4_K_M.gguf
echo '8cdb57cbb880d313736a9bc4e3d3d2485f145b5e19cf33783746e753e82641fc  weights.gguf' | sha256sum -c -
tar -xzf runtime.tgz
server=$(find "$work" -type f -name llama-server -print -quit)
test -x "$server"
export LD_LIBRARY_PATH="$(dirname "$server"):${LD_LIBRARY_PATH:-}"
bridge=$(docker network inspect bridge --format '{{(index .IPAM.Config 0).Gateway}}')
openssl rand -hex 32 > "$work/server.key"
read -r model_key < "$work/server.key"
echo "::add-mask::$model_key"
printf 'MODEL_API_KEY=%s\n' "$model_key" > "$work/local.env"
printf 'PLE_LOCAL_URL=http://%s:8090/v1\n' "$bridge" >> "$GITHUB_ENV"
"$server" -m weights.gguf --alias qwen3-4b-instruct-2507 --host "$bridge" --port 8090 \
  --api-key-file "$work/server.key" --jinja -c 16384 -np 1 -t 3 -tb 3 \
  > "$work/server.log" 2>&1 &
server_pid=$!
for _ in {1..90}; do
  if ! kill -0 "$server_pid" 2>/dev/null; then
    head -c 3000 "$work/server.log"
    exit 1
  fi
  if curl -fsS -o /dev/null --max-time 2 -H "Authorization: Bearer $model_key" "http://$bridge:8090/v1/models" 2>/dev/null; then
    echo 'The local CPU model answered its authenticated readiness check.'
    exit 0
  fi
  sleep 2
done
echo 'The local model readiness check timed out.'
exit 1
