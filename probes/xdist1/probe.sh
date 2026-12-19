#!/bin/bash
# Inside the task container: run one pytest selection serially, then on N workers with
# pytest-xdist from /xd (not installed into the project). Prints a JSON line per run.
CMD="$1"; N="${2:-4}"; cd "${TASK_DIR:-/testbed}"
run() { local label="$1"; shift; local t0=$(date +%s.%N); out=$(env "$@" timeout 1200 bash -c "$CMD" 2>&1); rc=$?
  local t1=$(date +%s.%N); summ=$(printf '%s\n' "$out" | grep -E '[0-9]+ (passed|failed|error)' | tail -1 | cut -c1-200)
  python3 -c 'import json,sys;print(json.dumps({"run":sys.argv[1],"sec":round(float(sys.argv[3])-float(sys.argv[2]),1),"rc":int(sys.argv[4]),"summary":sys.argv[5]}))' "$label" "$t0" "$t1" "$rc" "$summ"; }
have=$(python -c 'import xdist' 2>/dev/null && echo yes || echo no)
echo "{\"nproc\": $(nproc), \"xdist_in_project\": \"$have\"}"
run serial PYTEST_ADDOPTS=
run parallel PYTHONPATH="/xd${PYTHONPATH:+:$PYTHONPATH}" PYTEST_ADDOPTS="-n $N --dist loadfile"
