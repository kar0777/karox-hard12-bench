# local1: which coding agent gets the most out of a small model on an ordinary computer

Written 2027-01-01 before the first real trial (only `hello-world`, which is not among the
twenty, was used to see that every agent starts).

**Question.** Seven agents, the same model `qwen3.5:4b` from the same Ollama, no graphics
card (GitHub runner, 4 vCPU, 16 GB). How many exercises does each solve, in what time, with
how much memory of its own?

**Agents.** KaroX 6.0.0b13.dev1 (default settings), Claude Code 2.1.358, OpenCode 1.19.6,
Codex 0.180.0, Qwen Code 0.35.1, pi 1.12.0 (all five through the official `ollama launch`),
Aider 0.86.2 (`ollama_chat/`, the tests as its `--test-cmd`).

**Fairness.** Ollama's default window is 4,096 tokens; most of the others cannot hold their
own first request in it. The server is therefore set to 65,536, what Ollama's documentation
asks for these agents. KaroX picks its window itself (32,768). Every agent may do everything
without asking, gets the same text, a fresh git folder and a cold model. The order rotates.

**Tasks.** 20 exercises of Exercism's Python track (commit 2fe4797), difficulty up to 4, one
solution file, drawn with seed 20261231. Solved = the original tests pass afterwards.
Limit 1,800 s for each trial.

**Counting.** Solved out of 20 (main number); mean and median seconds, a trial over the limit
counts as 1,800; peak memory (PSS) of the agent's processes. KaroX against each other agent:
exact two-sided sign test on the tasks only one of them solved. "Better" only with p < 0.05;
otherwise "level". One attempt for each task: no re-runs of lost trials. A trial is repeated
only when the machine or a download failed before the agent began, for all seven agents.

**What it cannot say.** Without a graphics card reading a long first request is slow, which
hurts agents with long instructions more than on a card. The exercises are small and are
probably in the model's training data. One model.

**Whatever comes out is written here, also when KaroX loses.**

## Result (2027-01-01; run 53053995620, all 140 trials valid, none repeated)

| agent | solved | over the limit | mean s | median s | peak MB (median) | only KaroX / only it | p |
|---|---:|---:|---:|---:|---:|---:|---:|
| karox | 17/20 | 4 | 784 | 514 | 35 | 0 / 0 | 1.000 |
| codex | 16/20 | 4 | 774 | 453 | 202 | 2 / 1 | 1.000 |
| opencode | 16/20 | 4 | 779 | 553 | 1308 | 2 / 1 | 1.000 |
| claude | 16/20 | 5 | 1094 | 917 | 212 | 2 / 1 | 1.000 |
| pi | 15/20 | 6 | 794 | 283 | 243 | 2 / 0 | 0.500 |
| qwen | 15/20 | 5 | 970 | 747 | 1104 | 2 / 0 | 0.500 |
| aider | 14/20 | 3 | 585 | 333 | 288 | 3 / 0 | 0.250 |

`+` solved, `L` over the limit, `0` file unchanged:

```
all-your-base                aider+ claude+ codex+ karox+ opencode+ pi+ qwen+
bob                          aider+ claude+ codex+ karox+ opencode+ pi+ qwen+
crypto-square                aider0 claude+ codex+ karox+ opencode+ pi+ qwen+
darts                        aider+ claude+ codex+ karox+ opencode+ pi+ qwen+
food-chain                   aider0 claudeL codexL karoxL opencodeL piL qwenL
hamming                      aider+ claude+ codex+ karox+ opencode+ pi+ qwen+
high-scores                  aider+ claude+ codex+ karox+ opencode+ pi+ qwen+
house                        aider0 claude+ codexL karox+ opencode+ piL qwen+
largest-series-product       aider+ claude+ codex+ karox+ opencode+ pi+ qwen+
leap                         aider+ claude+ codex+ karox+ opencode+ pi+ qwen+
markdown                     aiderL claude+ codexL karoxL opencode+ piL qwenL
phone-number                 aider0 claudeL codex+ karoxL opencodeL piL qwenL
queen-attack                 aider+ claude+ codex+ karox+ opencode0 pi+ qwen+
raindrops                    aider+ claude+ codex+ karox+ opencode+ pi+ qwen+
rna-transcription            aider+ claude+ codex+ karox+ opencode+ pi+ qwen+
secret-handshake             aider+ claude+ codex+ karox+ opencode+ pi+ qwenL
square-root                  aider+ claude+ codex+ karox+ opencode+ pi+ qwen+
tournament                   aider+ claudeL codexL karox+ opencodeL pi+ qwenL
two-fer                      aider+ claude+ codex+ karox+ opencode+ pi+ qwen+
word-count                   aider0 claudeL codex+ karox+ opencode+ piL qwen+
```

**By the rule above: level.** KaroX solved the most (17), but no difference between it and any
other agent is larger than chance allows (p = 0.25 to 1.0).

- pi is the fastest in the typical trial: median 283 s against 514 s. In the mean all are close
  (pi 794, KaroX 784, Codex 774, OpenCode 779 s), because pi went over the limit six times.
- Aider has the lowest mean (585 s) and solved the fewest (14).
- KaroX needs the least memory of its own: 35 MB against 202 to 1,308 MB.
- A trial over the limit whose file passes the tests counts as solved, for every agent
  (Claude Code 1, OpenCode 1, pi 1, Aider 2, KaroX 1).
- Three exercises (food-chain, markdown, phone-number) KaroX did not solve, all three over the limit.

**What was wrong with this run for KaroX.** In 11 of 20 trials it worked with a window of 16,384
instead of 32,768: Ollama 0.40.26 reports the memory of Intel processors with AMX as a graphics
card, and KaroX made the window smaller for nothing. That is a fault of KaroX, so the run stands
as it is. Repaired afterwards; `local3.md` measures the repaired version.
