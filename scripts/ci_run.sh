#!/usr/bin/env bash
# One GitHub Actions job: one or more tasks (run one after another, same runner and IP)
#   x one arm or an arm group (karox6+karox6b, trio) x N attempts.
#   ci_run.sh "<task dirs>" "<task numbers>" <arm|group> <attempts> <tag>
# Same plumbing as the local HARD12 stand: litellm gateway :4100 (W&B, one pinned
# model and sampling profile), unwrap :4110, in-container relay, Harbor egress
# allowlist = docker bridge only. WANDB_API_KEY is given to litellm only.
set -euo pipefail
TASKDIRS=$1; NUMS=$2; ARM=$3; ATT=$4; TAG=$5
ROOT=${GITHUB_WORKSPACE:-$(cd "$(dirname "$0")/.." && pwd)}
WORK=${RUNNER_TEMP:-/tmp}/h12
mkdir -p "$WORK/jobs" "$WORK/logs" "$WORK/tasks" "$WORK/audit/context"
RACE_GATEWAY_KEY=$(python3 -c 'import secrets;print(secrets.token_hex(24))')
export RACE_GATEWAY_KEY
echo "::add-mask::$RACE_GATEWAY_KEY"
EXTRA=()  # extra KEY=value pairs for the gateway's environment
# UPSTREAM=synthetic swaps only the provider serving the same model (same profile).
if [ "${UPSTREAM:-wandb}" = synthetic ]; then
  [ -n "${SYNTHETIC_API_KEY:-}" ] || { echo "no SYNTHETIC_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.synthetic.yaml; PROF=inference_profile_hard12_synthetic.json; KEYVAR=SYNTHETIC_API_KEY; KEYVAL=$SYNTHETIC_API_KEY
elif [ "${UPSTREAM:-wandb}" = runcrate ]; then
  [ -n "${RUNCRATE_API_KEY:-}" ] || { echo "no RUNCRATE_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.runcrate.yaml; PROF=inference_profile_hard12_runcrate.json; KEYVAR=RUNCRATE_API_KEY; KEYVAL=$RUNCRATE_API_KEY
elif [ "${UPSTREAM:-wandb}" = freeinference ]; then
  # D-026: a different model (GLM-5.3-Flash), dev lane only; 2 concurrent requests per key.
  [ -n "${FREEINFERENCE_API_KEY:-}" ] || { echo "no FREEINFERENCE_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.freeinference.yaml; PROF=inference_profile_hard12_freeinference.json; KEYVAR=FREEINFERENCE_API_KEY; KEYVAL=$FREEINFERENCE_API_KEY
elif [ "${UPSTREAM:-wandb}" = dahl ]; then
  # Dev lane: GLM-5.3-Flash on Dahl, 3 concurrent requests per key.
  [ -n "${DAHL_API_KEY:-}" ] || { echo "no DAHL_API_KEY"; exit 1; }
  CFG=litellm.hard12.dahl.yaml; PROF=inference_profile_hard12_dahl.json; KEYVAR=DAHL_API_KEY; KEYVAL=$DAHL_API_KEY
elif [ "${UPSTREAM:-wandb}" = dahl2 ]; then
  # Dev lane: GLM-5.3-Flash on Dahl with every key that is set (DAHL_API_KEY,
  # DAHL_API_KEY_2..40; 3 parallel requests per key). The config is generated per job.
  [ -n "${DAHL_API_KEY:-}" ] || { echo "no DAHL_API_KEY"; exit 1; }
  USED=$(python3 "$ROOT/scripts/dahl_gateway.py" "$ROOT/gateway/litellm.hard12.dahlx.yaml")
  echo "dahl keys: $USED"
  CFG=litellm.hard12.dahlx.yaml; PROF=inference_profile_hard12_dahl2.json; KEYVAR=DAHL_API_KEY; KEYVAL=$DAHL_API_KEY
  for n in $USED; do [ "$n" = DAHL_API_KEY ] || EXTRA+=("$n=${!n}"); done
elif [ "${UPSTREAM:-wandb}" = orglm ]; then
  # Dev lane: GLM-5.3-Flash :batch on OpenRouter, the user's small balance. Print what is
  # left (never the key; each job's start is a ledger entry) and refuse below the floor.
  [ -n "${OPENROUTER_API_KEY:-}" ] || { echo "no OPENROUTER_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.orglm.yaml; PROF=inference_profile_hard12_orglm.json; KEYVAR=OPENROUTER_API_KEY; KEYVAL=$OPENROUTER_API_KEY
  LEFT=$(curl -s -m 20 -H "Authorization: Bearer $OPENROUTER_API_KEY" https://openrouter.ai/api/v1/credits \
    | python3 -c 'import json,sys; d=json.load(sys.stdin)["data"]; print(round(d["total_credits"]-d["total_usage"],4))' 2>/dev/null || echo "?")
  # config/orglm_floor.txt: the balance below which no job starts (the user's budget).
  FLOOR=$(cat "$ROOT/config/orglm_floor.txt" 2>/dev/null || echo 0.05)
  echo "openrouter credits left: $LEFT (floor $FLOOR)"
  if [ "$LEFT" != "?" ] && python3 -c "import sys; sys.exit(0 if float('$LEFT') < float('$FLOOR') else 1)"; then
    echo "openrouter balance below the floor \$$FLOOR: not starting"; exit 1
  fi
elif [ "${UPSTREAM:-wandb}" = anthropic ]; then
  # Anthropic lane: claude-haiku-5-5 on the user's API credit (a different model: own baselines).
  [ -n "${ANTHROPIC_API_KEY:-}" ] || { echo "no ANTHROPIC_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.anthropic.yaml; PROF=inference_profile_hard12_anthropic.json; KEYVAR=ANTHROPIC_API_KEY; KEYVAL=$ANTHROPIC_API_KEY
elif [ "${UPSTREAM:-wandb}" = thfree ] || [ "${UPSTREAM:-wandb}" = th1214 ]; then
  # Token Harbor DeepSeek lanes: thfree = deepseek-v4.1-flash:free (free allowance), th1214 =
  # deepseek-v4.1-flash-1214 (Agent Pass). Paid account: no rpm limit, no concurrency limit.
  [ -n "${TOKENHARBOR_API_KEY:-}" ] || { echo "no TOKENHARBOR_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.$UPSTREAM.yaml; PROF=inference_profile_hard12_$UPSTREAM.json; KEYVAR=TOKENHARBOR_API_KEY; KEYVAL=$TOKENHARBOR_API_KEY
  curl -s -m 20 -H "Authorization: Bearer $TOKENHARBOR_API_KEY" https://tokenharbor.ai/api/cli/free-tier \
    | python3 -c 'import json,sys; d=json.load(sys.stdin); print("tokenharbor allowance: pass used %s%% exhausted %s, free used %s%% exhausted %s, reset %s" % (d.get("plan_used_pct"), d.get("plan_exhausted"), d.get("used_pct"), d.get("exhausted"), d.get("reset_at")))' || true
elif [ "${UPSTREAM:-wandb}" = tokenharbor ]; then
  # Token Harbor lane: claude-haiku-5.5 under the user's Agent Pass (same model as the anthropic lane).
  [ -n "${TOKENHARBOR_API_KEY:-}" ] || { echo "no TOKENHARBOR_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.tokenharbor.yaml; PROF=inference_profile_hard12_anthropic.json; KEYVAR=TOKENHARBOR_API_KEY; KEYVAL=$TOKENHARBOR_API_KEY
elif [ "${UPSTREAM:-wandb}" = stealth ]; then
  # Stealth lane: stealth/tinsel-alpha on OpenRouter ($0 while in stealth; limits unpublished).
  [ -n "${OPENROUTER_API_KEY:-}" ] || { echo "no OPENROUTER_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.stealth.yaml; PROF=inference_profile_hard12_stealth.json; KEYVAR=OPENROUTER_API_KEY; KEYVAL=$OPENROUTER_API_KEY
elif [ "${UPSTREAM:-wandb}" = meta ]; then
  # Meta lane: muse-ember-1.1 on Meta Model API ($0 until 2026-12-15 23:59 PT; limits: meta_probe).
  [ -n "${META_API_KEY:-}" ] || { echo "no META_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.meta.yaml; PROF=inference_profile_hard12_meta.json; KEYVAR=META_API_KEY; KEYVAL=$META_API_KEY
elif [ "${UPSTREAM:-wandb}" = orfree ]; then
  # Free lane: particle-ai/particle-1:free on OpenRouter ($0; 20 req/min, 1000 req/day).
  [ -n "${OPENROUTER_API_KEY:-}" ] || { echo "no OPENROUTER_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.orfree.yaml; PROF=inference_profile_hard12_orfree.json; KEYVAR=OPENROUTER_API_KEY; KEYVAL=$OPENROUTER_API_KEY
elif [ "${UPSTREAM:-wandb}" = openrouter ]; then
  # Same model on fp8 providers with caching; spend is capped by the key's own limit.
  [ -n "${OPENROUTER_API_KEY:-}" ] || { echo "no OPENROUTER_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.openrouter.yaml; PROF=inference_profile_hard12_openrouter.json; KEYVAR=OPENROUTER_API_KEY; KEYVAL=$OPENROUTER_API_KEY
elif [ "${UPSTREAM:-wandb}" = herogpu ]; then
  # HeroGPU lane: deepseek-v4.1-flash-1017 ($0.10/$0.50 per 1M, user budget $100, final).
  [ -n "${HEROGPU_API_KEY:-}" ] || { echo "no HEROGPU_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.herogpu.yaml; PROF=inference_profile_hard12_herogpu.json; KEYVAR=HEROGPU_API_KEY; KEYVAL=$HEROGPU_API_KEY
elif [ "${UPSTREAM:-wandb}" = herogpuglm ]; then
  # HeroGPU lane, GLM-5.3-Flash ($0.10/$0.03/$0.30 per 1M): tests like Haiku/GLM (stash baselines), same key and budget.
  [ -n "${HEROGPU_API_KEY:-}" ] || { echo "no HEROGPU_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.herogpuglm.yaml; PROF=inference_profile_hard12_herogpuglm.json; KEYVAR=HEROGPU_API_KEY; KEYVAL=$HEROGPU_API_KEY
elif [ "${UPSTREAM:-wandb}" = inferdex ]; then
  # InferDex lane: deepseek-v4.1-flash-1214-1m, promo credit, $0; 20 requests a minute: workflow parallel = 1.
  [ -n "${INFERDEX_API_KEY:-}" ] || { echo "no INFERDEX_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.inferdex.yaml; PROF=inference_profile_hard12_inferdex.json; KEYVAR=INFERDEX_API_KEY; KEYVAL=$INFERDEX_API_KEY
elif [ "${UPSTREAM:-wandb}" = reformboss ]; then
  # 4 concurrent requests per key: keep the workflow's parallel <= 3.
  [ -n "${REFORMBOSS_API_KEY:-}" ] || { echo "no REFORMBOSS_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.reformboss.yaml; PROF=inference_profile_hard12_reformboss.json; KEYVAR=REFORMBOSS_API_KEY; KEYVAL=$REFORMBOSS_API_KEY
elif [ "${UPSTREAM:-wandb}" = sonnet ] || [ "${UPSTREAM:-wandb}" = sonnetfake ]; then
  # Claude Sonnet 5.6 (and whatever other Claude model a CLI picks itself) straight from the
  # Anthropic API through a recording gateway that changes nothing (gateway/anthropic_tap.py).
  # sonnetfake = the same with a scripted model, $0.
  [ "$UPSTREAM" = sonnetfake ] || [ -n "${ANTHROPIC_API_KEY:-}" ] || { echo "no ANTHROPIC_API_KEY secret"; exit 1; }
  TAP=1; KEYVAR=ANTHROPIC_API_KEY; KEYVAL=${ANTHROPIC_API_KEY:-none}
else
  [ -n "${WANDB_API_KEY:-}" ] || { echo "no WANDB_API_KEY secret"; exit 1; }
  CFG=litellm.hard12.yaml; PROF=inference_profile_hard12.json; KEYVAR=WANDB_API_KEY; KEYVAL=$WANDB_API_KEY
fi
if [ -n "${TAP:-}" ]; then
  python3 -m pip install -q --user --break-system-packages aiohttp==3.13.2
  FAKE=0; [ "$UPSTREAM" = sonnetfake ] && FAKE=1
  env -i PATH="$PATH" HOME="$HOME" "$KEYVAR=$KEYVAL" TAP_KEY="$RACE_GATEWAY_KEY" TAP_FAKE="$FAKE" \
    TAP_BUDGET_USD="${TAP_BUDGET_USD:-6}" HARNESS_RACE_AUDIT_DIR="$WORK/audit" \
    nohup python3 "$ROOT/gateway/anthropic_tap.py" >"$WORK/logs/litellm.log" 2>&1 &
else
(
  cd "$ROOT/gateway"
  env -i PATH="$PATH" HOME="$HOME" "$KEYVAR=$KEYVAL" ${EXTRA[@]+"${EXTRA[@]}"} \
    HARNESS_RACE_GATEWAY_KEY="$RACE_GATEWAY_KEY" HARNESS_RACE_AUDIT_DIR="$WORK/audit" \
    HARNESS_RACE_PROFILE="$ROOT/config/$PROF" LITELLM_TELEMETRY=False \
    nohup litellm --config "$CFG" --host 0.0.0.0 --port 4100 --num_workers 1 \
    >"$WORK/logs/litellm.log" 2>&1 &
)
fi
unset INFERDEX_API_KEY HEROGPU_API_KEY META_API_KEY ANTHROPIC_API_KEY TOKENHARBOR_API_KEY WANDB_API_KEY SYNTHETIC_API_KEY RUNCRATE_API_KEY REFORMBOSS_API_KEY FREEINFERENCE_API_KEY OPENROUTER_API_KEY DAHL_API_KEY DAHL_API_KEY_2 DAHL_API_KEY_3 DAHL_API_KEY_4 DAHL_API_KEY_5 DAHL_API_KEY_6 DAHL_API_KEY_7 DAHL_API_KEY_8 DAHL_API_KEY_9 DAHL_API_KEY_10 DAHL_API_KEY_11 DAHL_API_KEY_12 DAHL_API_KEY_13 DAHL_API_KEY_14 DAHL_API_KEY_15 DAHL_API_KEY_16 DAHL_API_KEY_17 DAHL_API_KEY_18 DAHL_API_KEY_19 DAHL_API_KEY_20 DAHL_API_KEY_21 DAHL_API_KEY_22 DAHL_API_KEY_23 DAHL_API_KEY_24 DAHL_API_KEY_25 DAHL_API_KEY_26 DAHL_API_KEY_27 DAHL_API_KEY_28 DAHL_API_KEY_29 DAHL_API_KEY_30 DAHL_API_KEY_31 DAHL_API_KEY_32 DAHL_API_KEY_33 DAHL_API_KEY_34 DAHL_API_KEY_35 DAHL_API_KEY_36 DAHL_API_KEY_37 DAHL_API_KEY_38 DAHL_API_KEY_39 DAHL_API_KEY_40 KEYVAL EXTRA
(cd "$ROOT" && nohup python3 gateway/race_unwrap.py 4110:127.0.0.1:4100 >"$WORK/logs/unwrap.log" 2>&1 &)
health() { python3 -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:4100/health/liveliness',timeout=5)" 2>/dev/null; }
for _ in $(seq 1 120); do health && break; sleep 2; done
health || { echo "GATEWAY_FAIL"; tail -50 "$WORK/logs/litellm.log"; exit 1; }
# Arm group: the CLIs side by side in each Harbor job (one runner IP; see plan_matrix.py).
ARMS=${ARM//+/,}; [ "$ARM" = trio ] && ARMS=karox6,opencode_v2,deepseek_harness
export PYTHONPATH="$ROOT/harbor_agents"
# Live preflight: one tool-call request per arm. A lane that cannot serve the run (quota
# exhausted, model name missing, key refused, broken tool calls) fails here in minutes.
case "$TAG" in trial*) export TAP_PROBE=1;; esac
PREFLIGHT=lane_preflight.py; [ -n "${TAP:-}" ] && PREFLIGHT=tap_preflight.py
H12_AUDIT_DIR="$WORK/audit" python3 "$ROOT/scripts/$PREFLIGHT" "$ARMS" RACE_GATEWAY_KEY   || { echo "PREFLIGHT_FAIL: the lane cannot serve these arms; no trial started"; tail -30 "$WORK/logs/litellm.log"; exit 1; }
# Watchdog: stops the job if the lane breaks mid-run (scripts/run_watchdog.py).
ABORT="$WORK/logs/ABORT"
nohup python3 "$ROOT/scripts/run_watchdog.py" "$WORK/audit/audit.jsonl" "$ABORT" >"$WORK/logs/watchdog.log" 2>&1 &
# Runner load every 30 s (CPU run queue, memory, iowait): shows contention when several
# task containers share this runner.
nohup vmstat -t 30 >"$WORK/logs/vmstat.log" 2>&1 &
# Per trial container: CPU-seconds, memory, processes (scripts/cstats.sh).
nohup bash "$ROOT/scripts/cstats.sh" "$WORK/logs/cstats.log" >/dev/null 2>&1 &
# What runs on this machine every 15 s (the 40 processes with the most CPU time).
(while true; do echo "== $(date +%s)"; ps -eo pid,ppid,etimes,time,rss,args --sort=-time --no-headers | cut -c1-300 | head -40; sleep 15; done) >"$WORK/logs/proc.log" 2>/dev/null &
read -r -a DIRS <<<"$TASKDIRS"
read -r -a NS <<<"$NUMS"
for i in "${!DIRS[@]}"; do
  TASKDIR=${DIRS[$i]}; TASK=$(basename "$TASKDIR"); N=${NS[$i]}
  LABEL="hard12-$TAG-$(printf '%02d' "$N")-$TASK"
  for A in ${ARMS//,/ }; do
    printf '{"run_id": "%s-%s", "task_id": "%s"}\n' "$LABEL" "$A" "$TASK" > "$WORK/audit/context/$A.json"
  done
  cp -r "$ROOT/$TASKDIR" "$WORK/tasks/$TASK"
  if [ -n "${TAP:-}" ]; then  # the Terminal-Bench texts promise 28800 s; say the limit that holds here
    LIMIT=$(python3 -c 'import sys,tomllib; print(int(tomllib.load(open(sys.argv[1],"rb"))["agent"]["timeout_sec"]))' "$WORK/tasks/$TASK/task.toml")
    sed -i "s/28800 seconds/$LIMIT seconds/" "$WORK/tasks/$TASK/instruction.md"
    # Fetch every image first, with retries: the public registries limit the shared runner addresses (429), and a verifier
    # image refused after the paid part would void the pair.
    for IMG in $( { grep -rhE '^FROM ' "$WORK/tasks/$TASK"/*/Dockerfile | awk '{print $2}'; sed -n 's/^docker_image *= *"\(.*\)"/\1/p' "$WORK/tasks/$TASK/task.toml"; } | grep / | sort -u); do
      OK=
      for S in 0 15 45; do sleep "$S"; docker pull -q "$IMG" && { OK=1; break; }; done
      [ -n "$OK" ] || { echo "IMAGE_FAIL: $IMG not served, no trial started"; exit 1; }
    done
  fi
  HARD12_ARMS="$ARMS" HARD12_ATTEMPTS="$ATT" \
    HARD12_KARO_WHEEL="$ROOT/wheels/karox_runtime-5.0.0-py3-none-any.whl" \
    python3 "$ROOT/scripts/hard12_render_job.py" "$TASKDIR" "$WORK/tasks/$TASK" "$WORK/job.json"
  echo "== $LABEL start $(date -u +%FT%TZ)"
  HARBOR_RC=0
  harbor run --config "$WORK/job.json" --job-name "$LABEL" -o "$WORK/jobs" -q || HARBOR_RC=$?
  if [ "$HARBOR_RC" -ne 0 ]; then
    echo "harbor rc=$HARBOR_RC"
    printf '%s\t%s\n' "$LABEL" "$HARBOR_RC" >> "$WORK/harbor_failures.txt"
  fi
  echo "== $LABEL done $(date -u +%FT%TZ)"
  grep -rh "" "$WORK/jobs/$LABEL"/*/verifier/reward.txt 2>/dev/null || true
  if [ -s "$ABORT" ]; then echo "WATCHDOG_ABORT: $(cat "$ABORT")"; exit 1; fi
  # Free the disk for the next task: its images are no longer needed.
  if [ "$i" -lt $(( ${#DIRS[@]} - 1 )) ]; then docker system prune -af >/dev/null 2>&1 || true; fi
done
