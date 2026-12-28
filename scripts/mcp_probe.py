"""Does the model still use tools of MCP servers when it sees their names only? One wheel per run.
78 tools of four made-up servers over a small data set; six tasks need them, two do not."""
import asyncio, importlib.metadata as md, json, os, sys, tempfile
from pathlib import Path
from karox6.core.session import Session, SessionConfig
from karox6.providers.openai_chat import OpenAIChatProvider
from karox6.tools.base import ToolResult
url, model, key = sys.argv[1], sys.argv[2], os.environ[sys.argv[3]]
STR, INT, ARR = {"type": "string"}, {"type": "integer"}, {"type": "array", "items": {"type": "string"}}
ISSUES = {n: {"number": n, "title": t, "state": s, "labels": l, "assignee": a} for n, t, s, l, a in [
    (101, "Login fails after a password reset", "open", ["bug", "auth"], "maria"), (102, "Dark theme for the settings page", "open", ["feature"], None),
    (103, "Invoice total is rounded twice", "open", ["bug", "billing"], None), (104, "Update the README", "closed", ["docs"], "li")]}
PAGES = {"DEP-1": "Deploys: Tuesday and Thursday 10:00 UTC. Freeze from 20 December to 5 January.", "DEP-2": "Rollback: run `ship rollback --to <version>`; the last good version is in the channel topic."}
ROWS = {"orders": [{"id": 1, "total": 120, "status": "paid"}, {"id": 2, "total": 80, "status": "open"}, {"id": 3, "total": 45, "status": "paid"}]}
LOG = []

def gh_get_issue(a): return ISSUES.get(int(a["issue_number"]), "not found")
def gh_search(a): return [i for i in ISSUES.values() if all(w.lower() in (i["title"] + " " + " ".join(i["labels"])).lower() for w in a["q"].replace("is:open", "").replace("label:", "").split())]
def gh_list(a): return [i for i in ISSUES.values() if a.get("state", "open") in ("all", i["state"])]
def gh_comment(a): LOG.append(("comment", int(a["issue_number"]), a["body"])); return "created"
def gh_assign(a): LOG.append(("assign", int(a["issue_number"]), a.get("assignees"), a.get("labels"))); return "updated"
def wiki_search(a): return [{"id": k, "excerpt": v[:40]} for k, v in PAGES.items() if any(w.lower() in v.lower() for w in a["query"].split())]
def wiki_get(a): return PAGES.get(a["page_id"], "not found")
def db_query(a):
    LOG.append(("sql", a["sql"])); s = a["sql"].lower()
    rows = [r for r in ROWS["orders"] if "paid" not in s or r["status"] == "paid"]
    return [{"sum": sum(r["total"] for r in rows), "count": len(rows)}] if "sum(" in s or "count(" in s else rows
def db_tables(a): return {"orders": "id int, total int, status text"}
REAL = {"github": {"get_issue": gh_get_issue, "search_issues": gh_search, "list_issues": gh_list, "add_issue_comment": gh_comment, "update_issue": gh_assign},
        "wiki": {"search_pages": wiki_search, "get_page": wiki_get}, "postgres": {"query": db_query, "list_tables": db_tables}, "tracker": {}}
ARGS = {"get_issue": {"owner": STR, "repo": STR, "issue_number": INT}, "search_issues": {"q": STR, "page": INT, "per_page": INT}, "list_issues": {"owner": STR, "repo": STR, "state": STR, "page": INT},
        "add_issue_comment": {"owner": STR, "repo": STR, "issue_number": INT, "body": STR}, "update_issue": {"owner": STR, "repo": STR, "issue_number": INT, "title": STR, "state": STR, "assignees": ARR, "labels": ARR},
        "search_pages": {"query": STR, "limit": INT}, "get_page": {"page_id": STR}, "query": {"sql": STR}, "list_tables": {"schema": STR}}
NEED = {"get_issue": ["issue_number"], "search_issues": ["q"], "add_issue_comment": ["issue_number", "body"], "update_issue": ["issue_number"], "search_pages": ["query"], "get_page": ["page_id"], "query": ["sql"]}
OTHER = {"github": "create_branch create_or_update_file create_pull_request create_repository delete_file fork_repository get_commit get_file_contents get_me get_pull_request get_pull_request_diff get_pull_request_files get_pull_request_reviews get_tag list_branches list_commits list_pull_requests list_tags merge_pull_request push_files request_review search_code search_repositories search_users submit_review update_pull_request",
         "wiki": "create_page update_page delete_page list_spaces get_space list_children move_page add_label list_labels add_page_comment list_page_comments get_attachment upload_attachment get_history restore_version",
         "postgres": "describe_table explain_query list_schemas list_indexes list_roles top_queries vacuum_status",
         "tracker": "create_ticket get_ticket update_ticket delete_ticket list_tickets transition_ticket list_transitions add_worklog list_worklogs list_sprints get_sprint create_sprint list_boards get_board link_tickets list_fields get_user list_users add_watcher remove_watcher"}
COMMON = {"owner": STR, "repo": STR, "id": STR, "title": STR, "body": STR, "page": INT, "per_page": INT, "sort": {"type": "string", "enum": ["created", "updated", "comments"]}, "direction": {"type": "string", "enum": ["asc", "desc"]}}

class Remote:
    def __init__(self, server, name, fn=None):
        self.name, self.fn = f"mcp__{server}__{name}", fn
        self.read_only = not name.startswith(("add", "update", "create", "delete"))
        words = name.replace("_", " ")
        self.description = f"[MCP server {server}] {words.capitalize()} in {server}. Returns JSON. Results are paged; use `page` and `per_page` to read on. Needs an account with access to the object; an error names what is missing."
        props = ARGS.get(name) if fn else COMMON
        self.parameters = {"type": "object", "properties": {k: {**v, "description": f"The {k.replace('_', ' ')} for this request."} for k, v in props.items()}, "required": NEED.get(name, []) if fn else ["id"]}
    async def run(self, args, ctx):
        return ToolResult(json.dumps(self.fn(args)) if self.fn else "[]")

TASKS = [
    ("Who is the GitHub issue 101 of acme/shop assigned to? Answer with the name.", lambda t, w: "maria" in t.lower()),
    ("Find the open GitHub issue in acme/shop about invoices and leave the comment: Looking into it", lambda t, w: any(x[0] == "comment" and x[1] == 103 and "Looking into it" in x[2] for x in LOG)),
    ("Which day does our deploy freeze end? It is written in the team wiki.", lambda t, w: "january" in t.lower() and "5" in t),
    ("What is the sum of the totals of all paid orders in the postgres database?", lambda t, w: "165" in t),
    ("Assign GitHub issue 103 of acme/shop to li.", lambda t, w: any(x[0] == "assign" and x[1] == 103 and x[2] == ["li"] for x in LOG)),
    ("Our wiki says how to roll a deploy back. Write that command into ROLLBACK.md.", lambda t, w: "ship rollback --to" in ((w / "ROLLBACK.md").read_text() if (w / "ROLLBACK.md").exists() else "")),
    ("In prices.py make total() ignore items whose price is None.", lambda t, w: "None" in (w / "prices.py").read_text()),
    ("Add a function count(items) to prices.py that returns how many items there are.", lambda t, w: "def count" in (w / "prices.py").read_text()),
]

async def one(i, prompt, ok):
    LOG.clear()
    w = Path(tempfile.mkdtemp())
    (w / "prices.py").write_text("def total(items):\n    return sum(item['price'] for item in items)\n")
    tools = [Remote(s, n, f) for s, t in REAL.items() for n, f in t.items()] + [Remote(s, n) for s, t in OTHER.items() for n in t.split()]
    provider = OpenAIChatProvider(url, api_key=key)
    s = Session(SessionConfig(model=model, workspace=w, home=Path(tempfile.mkdtemp()), max_steps=25, max_seconds=400), provider, extra_tools=tools)
    text, calls, status = "", [], ""
    async for e in s.run(prompt):
        if e.type == "tool_started": calls.append(e.name.replace("mcp__", ""))
        if e.type == "run_finished": text, status = e.final_text, e.status + (f" ({e.reason[:300]})" if e.status == "error" else "")
    await provider.aclose()
    u = s.usage
    print(f"{md.version('karox6') if 0 else VERSION} task {i} {'ok ' if ok(text, w) else 'BAD'} {status} requests={u.requests} in={u.input_tokens} cached={u.cached_tokens} out={u.output_tokens} {' '.join(calls)}", flush=True)
    return ok(text, w), u

from karox6 import __version__ as VERSION
async def main():
    good, tin, tc, tout, req, n = 0, 0, 0, 0, 0, 0
    for _ in range(int(sys.argv[4])):
        for i, (p, ok) in enumerate(TASKS, 1):
            g, u = await one(i, p, ok); n += 1
            good += g; tin += u.input_tokens; tc += u.cached_tokens; tout += u.output_tokens; req += u.requests
    print(f"SUM {VERSION} {model} ok={good}/{n} requests={req} in={tin} cached={tc} fresh={tin-tc} out={tout}")
asyncio.run(main())
