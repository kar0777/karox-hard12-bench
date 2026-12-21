"""Cases for verify4: 24 tasks drawn at random (seed 1224, none from verify1-3, plus sqllineage-734 (no snapshot in verify3)) from the shipped-prompt trials whose patch has a test file."""
import glob, json, os, random, re, shutil
R = {}
for run, arm in (('duel89h_run', 'karox6'), ('rt1r_run', 'karox6b'), ('tc1h_run', 'karox6')):
    for p in glob.glob(f'data/{run}/*/jobs/*/*/result.json'):
        r = json.load(open(p, encoding='utf8')); d = os.path.dirname(p) + '/verifier/agent.diff'
        if r['agent_info']['name'].replace('-hard12', '') == arm and os.path.exists(d) and re.search(rb'^\+\+\+ b/(?:.*/)?(?:test_[^/\n]*|[^/\n]*_test)\.py', open(d, 'rb').read(), re.M):
            R[r['task_name'].split('/')[-1]] = d
used = set(json.load(open('probes/verify1/tasks.json'))) | set(json.load(open('probes/verify2/tasks.json'))) | set(json.load(open('probes/verify3/tasks.json'))); t = sorted(set(R) - used); random.seed(1224); pick = sorted(random.sample(t, 24) + ['h12-reata-sqllineage-734']); print(len(t), 'eligible')
for k in pick:
    assert os.path.isdir(f'hard12_tasks/{k}/environment'), k
    os.makedirs(f'probes/verify4/cases/{k}', exist_ok=True); shutil.copyfile(R[k], f'probes/verify4/cases/{k}/agent.diff')
json.dump(pick, open('probes/verify4/tasks.json', 'w'), indent=0)
