# robust: b10 against the next version (b11.dev15) in situations of daily work, no model asked, $0 (written 2026-12-29 before the first run)

`robust/robust.py` runs the installed `karox` with a scripted model that keeps the documented rules of the real APIs, on Linux, Windows and macOS. dev15 = all local fixes WITHOUT the short checking text (that one is not proven, see lean1.md).
**What it can show.** That named faults of b10 are gone and nothing that worked is broken. The situations were chosen after the faults were found, so the count of failures of b10 is no estimate of how often a user meets one,
and nothing here says that the model solves more tasks.
**Rule.** The four controls pass in both. No situation that b10 passes fails in dev15. A failure of dev15 is looked into, not explained away. A mistake of the script is repaired for both arms and both run again.

**First run (52614234805), script repaired for both arms:** the conversations of `control_compaction`, `claude_compaction` and `empty_checkpoint` were too small, so nothing was ever shortened (that control had passed without testing anything);
`half_emoji` and `broken_picture` did not produce the situation they name (Claude's wire format; the next conversation). They now also check that the situation came up.
**Second run (52615823638).** dev15 passed everything, b10 failed 14 situations on Linux and 16 on Windows. The script's Claude now reports cached tokens (without them KaroX rightly prunes first). `big_log_grep` had answered "No matches found." in BOTH versions:
without ripgrep files over 4 MB were left out in silence; repaired in dev16, and the scenario now looks at the answer. Added: `x_*`, everyday situations in which no fault was known when they were written. These are the fairer comparison of the two.
**Result (run 52623658561, 66 situations, b10 against b11.dev19 = the same without the checking text).** Failed situations, b10 / dev19: Linux 16 / 0, Windows 20 / 0, macOS 16 / 0; containers without git (alpine 3.12, slim 3.13 and 3.14, root and uid 4321) 15-16 / 1.
The one left is `/undo` after a turn when git is not installed: files stay as they are, and KaroX says so; b10 fails it too. Rule kept, checked on all 18 files: nothing that b10 passes fails in dev19.
A traceback in three b10 jobs is this script's (no `pkill` in slim images). Most situations were picked from known faults: the counts are no estimate of daily work, and say nothing about solving more tasks.
**Sign-in from claude.ai (`robust/connect/`, `connect.yml`).** The official MCP client, behind a look-alike of Tailscale with a dead site on port 443: b10 "Registration failed: 502", dev19 signs in and runs a command, the other site keeps its route.
**Change of version (`robust/upgrade.py`, run 52630140178, Linux and Windows).** dev19 goes on with conversations of b10 (openai-chat with thinking, Haiku, Sonnet, chat). b10 fails on a dev19 conversation of a provider that wants its thinking back, and equally on its OWN: the known fault, not the format.
