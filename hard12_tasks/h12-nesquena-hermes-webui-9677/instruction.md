You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Context-length lookup: a non-string base_url becomes a URL string and is handed to the lookup with the route's key

The session context-length lookup turns a non-string `base_url` into a URL string and hands it to the lookup together with the route's key.

**Where:** `api/routes.py`, `_session_context_length_lookup_state()`, in the chat-route branch (`custom:` providers):

```python
route_url = str(route.get("base_url") or "").strip()
```

**What happens:**
- A record or legacy `custom_providers` entry with a non-string `base_url` (for example the YAML integer `base_url: 123`) yields `route_url == "123"`.
- That string becomes `base_url_for_lookup`, and the route's key is set as `api_key_for_lookup`.
- The key then reaches the Agent's `get_model_context_length` alongside a URL that isn't one.

**Which paths:** GET `/api/session` (#8928) uses this helper. Once #8978 ships, the model switch (#8963) uses it too. Before #8978, the switch sent no key in these cases.

**Impact: none on the wire.** `"123"` has no scheme and no host, so the lookup fails before any request. Nothing reaches a host, and nothing leaks. It's a correctness gap: the key goes to the lookup with an invalid URL, where it should go nowhere.

**Fix shape:**
- Accept the route's `base_url` only when it's a `str`. Anything else counts as no URL, so no key is handed over, as with an empty URL.
- Better still, apply that check where the route bundle is merged, so every consumer gets it, not just this one.
- Add a test with an integer `base_url` on both a `providers` record and a legacy `custom_providers` entry. Assert that GET and the switch hand the lookup no key, and make no request.

Found in the release lane's exact-head review of #8978 (22 malformed-config rows). The mechanism is confirmed from the code. Related: #8975 (a different, cost-only class in the same lookup).

