#!/bin/bash
# setup.sh KAROX_WHEEL: the agents, Ollama, the model and the exercises, each at a fixed version.
set -e
mkdir -p ~/local1; cd ~/local1
command -v ollama >/dev/null || curl -fsSL https://ollama.com/install.sh | OLLAMA_VERSION=0.40.26 sh
sudo mkdir -p /etc/systemd/system/ollama.service.d
W=${LOCAL_WINDOW-65536}  # empty: Ollama as it is installed
printf '[Service]\nEnvironment="OLLAMA_NUM_PARALLEL=1"\n%s' "${W:+Environment=\"OLLAMA_CONTEXT_LENGTH=$W\"
}" | sudo tee /etc/systemd/system/ollama.service.d/o.conf >/dev/null
sudo systemctl daemon-reload; sudo systemctl restart ollama; sleep 3
for i in 1 2 3; do ollama pull ${LOCAL_MODEL:-qwen3.5:4b} >/dev/null 2>&1 && break; done; ollama list
npm i -g --silent --no-fund @anthropic-ai/claude-code@2.1.358 opencode-ai@1.19.6 @openai/codex@0.180.0 @qwen-code/qwen-code@0.35.1 @earendil-works/pi-coding-agent@1.12.0 || sudo npm i -g --silent --no-fund @anthropic-ai/claude-code@2.1.358 opencode-ai@1.19.6 @openai/codex@0.180.0 @qwen-code/qwen-code@0.35.1 @earendil-works/pi-coding-agent@1.12.0
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH=$HOME/.local/bin:$PATH
uv tool install -q --python 3.12 aider-chat==0.86.2; uv tool install -q --force --python 3.12 "$1"
[ -d exercism ] || { git init -q exercism; git -C exercism fetch -q --depth 1 https://github.com/exercism/python 2fe479770c38b8a990d1bbd31b2765a1eaa111c8; git -C exercism checkout -q FETCH_HEAD; }
for c in claude opencode codex qwen pi aider karox ollama; do echo "$c $($c --version 2>&1 | tail -1)"; done
