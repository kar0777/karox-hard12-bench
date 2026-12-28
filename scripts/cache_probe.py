"""Two and more requests of one conversation, as old and new KaroX send them: what does the server bill as cached?"""
import json, os, sys, time, urllib.request, urllib.error
for case in json.load(open(sys.argv[1])):
    for i, body in enumerate(case["bodies"]):
        req = urllib.request.Request(case["url"], json.dumps(body).encode(), {"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"], "Content-Type": "application/json"})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=120))
            print(case["name"], "| request", i + 1, "|", json.dumps(r.get("usage")), r.get("provider"), flush=True)
        except urllib.error.HTTPError as e:
            print(case["name"], "| request", i + 1, "| HTTP", e.code, e.read()[:400], flush=True)
        time.sleep(3)
