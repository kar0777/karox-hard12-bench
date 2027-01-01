# local2: the same agents with Ollama just as it is installed

Written 2027-01-01, before local1 had a result and before any trial of local2.

**Question.** Someone installs Ollama, downloads a model and starts a coding agent through
Ollama's own `ollama launch`. No setting is changed. What works?

Below 24 GB of graphics memory Ollama then gives the model a window of 4,096 tokens. Its
documentation tells users of coding agents to raise it to 64k; many do not know that. local1
is the comparison with that advice followed, local2 without it. Both are published together.

Everything else is as in local1.md (model, agents, versions, limit, counting), except: the
first ten of the twenty exercises, and KaroX 6.0.0b13.dev2 (differs from dev1 only in the
chat). KaroX asks Ollama for its window itself; that is the difference under test, so this is
no comparison of how well the agents work on equal terms, and must not be quoted as one.

**Changed before the first trial (2027-01-01, 03:30).** KaroX 6.0.0b13.dev9 instead of dev2.
While local1 ran, its logs showed faults of dev1 that are repaired in dev9: `write` refused an
unread stub, a mistyped path led nowhere, and the window was halved on Intel machines with AMX,
whose memory Ollama 0.40.26 reports as a graphics card. 16 of the 20 tasks of local1 had been
looked at by then, and its KaroX logs were used for the repairs. So KaroX's times here are not
comparable with its times in local1, and the ten tasks are not unseen for it.

## Result (2027-01-01; run 53075360492, all 70 trials valid, none repeated)

| agent | solved | over the limit | mean s | median s | peak MB (median) | only KaroX / only it | p |
|---|---:|---:|---:|---:|---:|---:|---:|
| karox | 10/10 | 1 | 605 | 331 | 35 | 0 / 0 | 1.000 |
| aider | 6/10 | 0 | 287 | 284 | 289 | 4 / 0 | 0.125 |
| claude | 0/10 | 0 | 4 | 4 | 29 | 10 / 0 | 0.002 |
| qwen | 0/10 | 0 | 5 | 5 | 320 | 10 / 0 | 0.002 |
| codex | 0/10 | 0 | 10 | 10 | 193 | 10 / 0 | 0.002 |
| pi | 0/10 | 0 | 42 | 33 | 245 | 10 / 0 | 0.002 |

KaroX solved all ten, Aider six (p = 0.125, so no proven difference), the other five none
(p = 0.002 each). KaroX worked with 32,768 tokens in every trial, Aider with 8,634 to 12,839 (it
asks for what the message needs), the five others with Ollama's 4,096.

Why the five changed no file:
- Claude Code, Codex, OpenCode, Qwen Code: the first request is longer than the window; Ollama
  refuses it ("the prompt is longer than the context length currently available") and the agent
  ends with that error after 3 to 100 s.
- pi: its first request fits (1,585 tokens), but with this window it asks the model for an
  answer of 1 token, gets it and ends without a word and with exit code 0. Seen in a recording
  of its requests through `local/tap.py`, started with `ollama launch pi` as in the run.

Checked as well, Ollama 0.40.26, window 4,096: a conversation of fourteen turns that grows
beyond the window is not refused. Its beginning is left out without a word (`/v1/chat/completions`
and `/api/chat`; the model no longer knew what the first message said).

**This is no comparison on equal terms,** see above: with the window set to 65,536 by hand the
same agents are level (local1.md). It says what happens when nobody sets it.
