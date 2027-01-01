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
**dev20 (run 52634146538; three more repairs: tool calls in a form every server takes, line endings, search).** All 18 jobs: dev20 0 failures on Linux, Windows and macOS, 1 in each container (the same `/undo` without git); b10 16 / 20 / 16 and 15-16.
**Random input ($0, fixed seeds, `robust/fuzz/`, `robust/chatfuzz.py`; runs 52634146730 and 52635769344, Linux and Windows, dev20).** 923 random conversations valid for four APIs, 12,900 edits against a reference, 9,400 streamed replies cut at random places,
127,000 rendered texts, 5,338 random trees searched against a reference, 456 random chats with `/undo`, `/redo`, `/fork`, `/resume`, `/compact` and server errors: no fault left (three were found on the way and repaired: 494065b, 8a5c600, 285922d).
Differences that stay: a lone `\r` inside a line is read differently by ripgrep and by the fallback. b10 changed line endings outside the edited place in about 2,000 of 18,780 random edits. The random files are far odder than daily ones: no estimate of how often it happens.
**dev21 (runs 52638836188 and 52639084831, 69 situations).** Three new ones about MCP servers: argument schemas as reported for public servers against the refusals reported for OpenAI and for Anthropic, and a server over HTTP that redirects and keeps its stream open.
dev21: 0 failures on Linux, Windows and macOS, 1 in containers (as before). b10 fails the three everywhere (19 / 23 / 19): with the first two every request ends in HTTP 400. The rules come from bug reports and a public survey of 21,812 tool lists, not from asking the APIs ourselves.
Real public servers were not tried: starting foreign packages was not allowed to me.

## 2026-12-30, 01:00-02:00: dev22, dev23, the interface, damaged files

- 69 situations, dev22 (run 52640467585) and dev23 (52644507098): 0 failed on Linux and Windows (macOS: dev22 0,
  dev23 still in the queue when written), 1 in containers without git (`/undo`, which says so); b10 19 / 23 / 19 and 18-19.
- `fuzz/ui.py` (run 52640519281, 480 random games per system and version): the 9 "does not take a message any more" on
  Linux were the check's own fault: an open Ctrl+R search takes the first Enter, and text that arrives at once is
  taken for a paste. With both repaired all of them pass. No fault of KaroX found, in b10 neither.
- `fuzz/sess.py` (new; local, 4000 damaged session files): loading raised or gave a history an API refuses in most cases
  (the first count, 3449, is too high: the undamaged file of the check itself broke the rule); after the repair 0.
- `fuzz/conf.py` (new; local, config files with one part of another type): hooks with a number for a list, a sign-in file that is a
  list, MCP `args` as one line (every letter became an argument). Repaired. Left: 100,000 open brackets.
- MCP sign-in: `discover()` against 14 public servers (GET of the public descriptions, nobody registered): 13 read, Hugging Face asks
  for no sign-in. Found: Figma and Supabase take no client without a secret. A whole sign-in at a public server was not tried.

## 2026-12-30, 02:00-03:30: dev24 to dev27 (repairs from six independent reviews of the code)

- Two new situations: `z_pipe_is_no_answer` (text piped into the chat must not answer a question about a dangerous command) and
  `z_browser_ends` (the browser ends with the run; Linux only). b10 fails both. The first version of `z_pipe_is_no_answer` was wrong
  (its command was not one KaroX asks about) and was replaced; its results before run 52659559056 do not count.
- dev27 (run 52662494845, 71 situations; some do not apply to every system): 0 failed on Linux, Windows and macOS, 1 in each container (`/undo` without git, as before).
  b10: 21 / 24 / 20 and 19-20. dev26 had one failure on Windows, `untracked_data`: watching 60,000 changed files had become slower. Repaired (limit 2,000).
- `fuzz/ui.py` on dev24 (run 52650424090) found a real crash: a click on a suggestion list that had just closed ended the chat. Repaired; dev25
  (52656539805) and dev26 (52658560716) without it. `fuzz/sess.py`: 8,000 damaged sessions, 0 faults. `fuzz/conf.py`: left are absurd values only.
- Time for all situations together, b10 / new: Linux 129 / 131 s, Windows 176 / 165, macOS 147 / 146: no slower.
- The same limits as above hold: most situations were written after the fault was known.
- dev28 to dev30, 04:00-04:25 (repairs from reviews seven to nine): run 52667757897 (dev29; Linux, Windows, macOS 0 failed) and 52669790358 (dev30; Linux and Windows 0 failed,
  macOS not waited for), containers 1 as before. Random input on dev29 (52667797249): no new kind of difference.

## 2026-12-31: the clean-up (dev35, dev36) against the released b11
- 71 situations (runs 52887576844, 52889049584): dev36 0 failed on Linux, Windows and macOS, 1 in each container (`/undo` without git, as b11). Random input (52889049553), chats (52889049499), connector and change of version (dev35): no difference to b11.
- `untracked_data` on Windows looked twice as slow in both runs (8.4 / 20.3 s, 9.7 / 19.3 s). It is the machine: side by side on six machines (52890179023) b11, dev31, dev33, dev34 and dev36 are equal, 8 to 20 s from machine to machine.
  One of dev36's runs took 3.4 s, not explained. Compare times only within one machine.

## 2027-01-01, b13.dev11 against b12 (run 53087076134)
71 of 71 on Linux, Windows and macOS with both. In six containers without git both fail the same
one (`z_chat_undo`, known). Random input (seed 7800000000) on a Linux machine: conversations,
edits, streams, sessions and the screen clean; the differences in `include` patterns and the seven
damaged settings files are the same with b11.
