cd ~; mkdir -p loc && cd loc; export PATH=$HOME/loc/n/bin:$HOME/loc/n/node_modules/.bin:$HOME/.local/bin:$PATH
[ -d n/node_modules ] || (mkdir -p n && cd n && npm i --silent --no-fund @anthropic-ai/claude-code opencode-ai @openai/codex @earendil-works/pi-coding-agent @qwen-code/qwen-code 2>&1 | tail -3)
V=/home/ubuntu/workspace/.venv/bin
[ -d av ] || (python3 -m venv av && av/bin/pip -q install aider-chat tiktoken 2>&1 | tail -2)
rm -rf proj; mkdir proj; cd proj; git init -q; git config user.email a@b.c; git config user.name a; echo 'def add(a,b): return a-b' > calc.py; echo '# demo' > README.md; git add -A; git commit -qm x; cd ..
i=0; T="Fix the bug in calc.py"
one(){ n=$1; shift; i=$((i+1)); P=$((9100+i)); rm -rf o_$n h_$n w_$n; mkdir o_$n h_$n; cp -r proj w_$n; python3 cap.py $PWD/o_$n $P & C=$!; sleep 1; ( cd w_$n; export HOME=$PWD/../h_$n PORT=$P; eval "$@" ) > log_$n 2>&1 < /dev/null; kill $C; echo "$n requests: $(ls o_$n | wc -l)"; }
one karox 'OPENAI_API_KEY=x timeout 40 '$V'/karox run --provider openai-chat --base-url http://127.0.0.1:$PORT/v1 -m m "$T"' &
sleep .2; i=1; one claude 'ANTHROPIC_API_KEY=x ANTHROPIC_BASE_URL=http://127.0.0.1:$PORT CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 timeout 50 claude -p "$T" --model claude-sonnet-5-6' &
sleep .2; i=2; one codex 'mkdir -p $HOME/.codex; printf "model=\"m\"\nmodel_provider=\"l\"\n[model_providers.l]\nname=\"l\"\nbase_url=\"http://127.0.0.1:$PORT/v1\"\nwire_api=\"responses\"\n" > $HOME/.codex/config.toml; timeout 50 codex exec --skip-git-repo-check "$T"' &
sleep .2; i=3; one opencode 'mkdir -p $HOME/.config/opencode; echo "{\"provider\":{\"l\":{\"npm\":\"@ai-sdk/openai-compatible\",\"options\":{\"baseURL\":\"http://127.0.0.1:$PORT/v1\",\"apiKey\":\"x\"},\"models\":{\"m\":{}}}},\"model\":\"l/m\"}" > $HOME/.config/opencode/opencode.json; timeout 60 opencode run -m l/m "$T"' &
sleep .2; i=4; one qwen 'OPENAI_API_KEY=x OPENAI_BASE_URL=http://127.0.0.1:$PORT/v1 OPENAI_MODEL=m timeout 50 qwen --auth-type openai -m m -p "$T"' &
sleep .2; i=5; one aider 'OPENAI_API_KEY=x OPENAI_API_BASE=http://127.0.0.1:$PORT/v1 timeout 60 ~ubuntu/loc/av/bin/aider --model openai/m --no-show-model-warnings --yes --no-check-update --analytics-disable --message "$T" calc.py' &
sleep .2; i=6; one pi 'mkdir -p $HOME/.pi/agent; echo "{\"providers\":{\"l\":{\"baseUrl\":\"http://127.0.0.1:$PORT/v1\",\"api\":\"openai-completions\",\"apiKey\":\"x\",\"models\":[{\"id\":\"m\"}]}}}" > $HOME/.pi/agent/models.json; timeout 50 pi --provider l --model m -p "$T"' &
wait
cat > cnt.py <<'P'
import json,glob,tiktoken
E=tiktoken.get_encoding('o200k_base'); n=lambda x:len(E.encode(x if isinstance(x,str) else json.dumps(x,ensure_ascii=False),disallowed_special=()))
for d in sorted(glob.glob('o_*')):
    B=[json.load(open(f)) for f in sorted(glob.glob(d+'/*.json'))]; B=[b['body'] for b in B if 'count_tokens' not in b['path']]
    if not B: print(d,'none'); continue
    b=max(B,key=lambda b:n(b.get('tools') or [])+n(b.get('messages') or b.get('input') or ''))
    t=b.get('tools') or []; rest=n(b.get('system') or b.get('instructions') or '')+n(b.get('messages') or b.get('input') or '')
    print(d[2:],'total',n(t)*bool(t)+rest,'tools',len(t),n(t)*bool(t),'text',rest,'requests',len(B))
P
av/bin/python cnt.py; (cd n; npm ls --depth 0 2>/dev/null | tail -6); av/bin/aider --version; $V/karox --version
