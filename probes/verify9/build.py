"""Cases for verify9: 24 tasks drawn at random (seed 1228, none from verify1-8) from the shipped-prompt trials whose patch has a test file."""
import glob, json, os, random, re, shutil
R = {}
for run, arm in (('duel89h_run', 'karox6'), ('rt1r_run', 'karox6b'), ('tc1h_run', 'karox6')):
    for p in glob.glob(f'data/{run}/*/jobs/*/*/result.json'):
        r = json.load(open(p, encoding='utf8')); d = os.path.dirname(p) + '/verifier/agent.diff'
        if r['agent_info']['name'].replace('-hard12', '') == arm and os.path.exists(d) and re.search(rb'^\+\+\+ b/(?:.*/)?(?:test_[^/\n]*|[^/\n]*_test)\.py', open(d, 'rb').read(), re.M):
            R[r['task_name'].split('/')[-1]] = d
used = {x for i in range(1, 9) for x in json.load(open(f'probes/verify{i}/tasks.json'))}; t = sorted(set(R) - used); random.seed(1228); pick = sorted(random.sample(t, 24)); print(len(t), 'eligible')
for k in pick:
    assert os.path.isdir(f'hard12_tasks/{k}/environment'), k
    os.makedirs(f'probes/verify9/cases/{k}', exist_ok=True); shutil.copyfile(R[k], f'probes/verify9/cases/{k}/agent.diff')
pick = sorted(set(pick) | set(json.load(open('probes/verify8/tasks.json'))))  # and all of verify8
json.dump(pick, open('probes/verify9/tasks.json', 'w'), indent=0)
