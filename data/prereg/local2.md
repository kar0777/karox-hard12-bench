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
