# Pre-registration: MCP tools by name only (2026-12-28, before any answer)

**Why.** KaroX sends the definitions of all tools of connected MCP servers with every request. MiniMax Code (arXiv 2612.13801) measured -44 % cost at a pass rate that is not lower when
162 tools are looked up on demand. dev10 does this above 16,000 characters of definitions (`mcp_tools`, `mcp_call`, names in the description, tool list never changes).
**Probe.** scripts/mcp_probe.py: 78 tools of four made-up servers, six tasks that need them, two that do not, twice; dev9 (all inline) against dev10; Haiku 5.5 and DeepSeek V4.1 Flash
through OpenRouter. Expected cost below $0.60.
**Rule.** Keep it if on each model dev10 solves at most one task of 16 fewer and the price at list ratio (cached 0.1, output 5) is at most 0.75 of dev9. Otherwise raise the limit or drop it.

## Interim (2026-12-28): the OpenRouter key reached its own limit ($6) in the middle; every later line is "BAD error" for that reason only and is not counted
- Haiku 5.5, tasks 1 to 5, the only ones both wheels ran: dev9 5 of 5, input 605k (436k cached), output 3.1k; dev10 5 of 5, input 203k (161k cached), output 5.3k. Price ratio 0.37.
- DeepSeek: tasks 1 and 2 only, solved by both. The rest is to run on the free GLM lane (FreeInference) under the same rule.
