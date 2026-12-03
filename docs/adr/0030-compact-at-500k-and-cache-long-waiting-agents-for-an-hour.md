---
name: compact-at-500k-and-cache-long-waiting-agents-for-an-hour
description: Why Claude Code auto-compacts at 500k tokens instead of the model's full window, and why only slice-builder and dependency-auditor keep their prompt cache for an hour.
metadata:
  status: accepted
  topic: claude
---

# Compact at 500k and cache long-waiting agents for an hour

**Context:** Every current Claude model has a native 1M-token window, and with
no `autoCompactWindow` set, Claude Code's `auto` window resolves to the model's
full window unless the server sends a tuned default. A long session therefore
re-sends up to a million tokens on every turn. As read from Claude Code
2.1.331's model catalog, Opus 5.5 costs $4 per million input tokens, $0.20
per million cache reads, $5 per million 5-minute cache writes, $8 per million
1-hour cache writes, and $20 per million output tokens; Sonnet 5.5 is half.
A turn at 800k of context spends about $0.16 on cache reads alone, while one
compaction costs roughly $0.30–0.60: the summary is billed as output, plus the
files re-read afterwards. Balancing the two puts the token-only optimum at
150k–300k, depending on how fast a session grows.

Commit `0aa886c` pinned `promptCacheTtl` to `1h` and `subagentPromptCacheTtl`
to `5m`. A pinned `subagentPromptCacheTtl` outranks an agent's own
`experimental.cacheTtl`, so no agent could opt into a longer cache.

**Decision:** `.claude/settings.json` sets `autoCompactWindow` to `500000`.
Subagents inherit the window, so no agent sets its own. The value sits above
the token-only optimum on purpose: every compaction loses detail, and
path-scoped rules do not survive it, so this first step only cuts the long
tail between 500k and 1M. Lowering it toward 300k is the next step if sessions
past 500k turn out to be common and compactions do not visibly lose context.

`promptCacheTtl` stays `1h`. The 1-hour write premium is paid only on each
turn's new tokens, while one expiry on a large context writes all of it again,
and the main session often idles past five minutes.

`subagentPromptCacheTtl` is removed. Unset, Claude Code still gives subagents
a 5-minute cache (unless `ENABLE_PROMPT_CACHING_1H` is set), so every agent
that does not opt in behaves as before. Two agents opt in with
`experimental.cacheTtl: 1h`, because they routinely sit idle past five
minutes between requests:

- `slice-builder` waits on full test suites and on the simplifier, reviewer,
  and bug-hunter it dispatches.
- `dependency-auditor` runs the repository's full gates, taken from its
  `AGENTS.md` or CI, which in a Rails or Ember application often run longer
  than five minutes.

The 1-hour premium adds 0.75× the input price to every token an agent writes
over its run, while one expiry writes its whole context again at 1.25×. An
agent writes roughly its final context once over a run, so the longer cache
pays off once the chance of an expiry passes about 60%. The other agents
stay at five minutes: `implementer` and `simplifier` run only the tests and
linters for the files they touch, `reviewer` runs the suite only when asked,
and `bug-hunter`, `cold-reader`, `explainer`, `review-responder`, and
`spec-writer` mostly read.

**Consequences:** Sessions shorter than 500k tokens are unaffected. Longer
ones compact earlier and pay less per turn after it. `/autocompact` in a
session shows the window in effect and can still override it per model, which
`modelSettings` then records.

Neither value fails loudly when it is wrong. An invalid `autoCompactWindow` is
dropped and the model's default window applies, with no warning; the settings
file still loads. `experimental.cacheTtl` accepts any string, and a rename of
the experimental field would leave both agents on five minutes. So
`check-payload` now fails when `autoCompactWindow` is neither `"auto"` nor a
whole number of at least 100,000, and when an agent's `experimental.cacheTtl`
is not `5m` or `1h`; the agent fixture grows to sixteen detections.
`gen-codex-agents` drops the field; `gen-cursor-agents` copies it into
Cursor's rendered agents, where it is an unknown key.

With no `subagentPromptCacheTtl` pinning them, setting
`ENABLE_PROMPT_CACHING_1H` in the environment would move every other subagent
to a 1-hour cache, and setting `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL` would
outrank both agents' own value.

The Keepalive plugin (`keepalive@agent-router-tools`) also sets
`CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL`, but only for a conversation switched
with its TTL button. For every other subagent request it restores the
variable to the user's own value, unset here, so the agents' `cacheTtl`
applies. A button choice on one of these agents outranks it for that session.

Codex is not changed. Compaction and cache lifetime are per-client tuning
under [ADR 0002](0002-one-policy-three-clients.md), and Codex prices and
caches differently.

**Rejected:**

- **A percentage override.** Claude Code reads its auto-compact percentage
  environment variable as a test override, forked sessions ignore it, and a
  percentage of a 1M window is the wrong unit. `autoCompactWindow` is the supported setting, in tokens, with a
  floor of 100,000.
- **Turning auto-compact off.** With 1M windows a session would run until the
  API rejects the prompt as too long.
- **A 1-hour cache for every subagent.** Most agents send requests seconds
  apart, so the 60% higher write price would buy no cache hits.
- **`omitClaudeMd` on subagents.** The two instruction files are about 7k
  tokens, roughly a cent per Sonnet spawn, and the reviewer's Standards axis
  depends on them.

**Evidence:** `autoCompactWindow` and the removed `subagentPromptCacheTtl` in
`.claude/settings.json`, the `experimental` blocks in
`agents/slice-builder.md` and `agents/dependency-auditor.md`, and the two value
checks in `scripts/check-payload`. Setting semantics were read from the Claude
Code 2.1.331 binary's settings and agent-frontmatter schemas on 2026-12-03.
Running `claude -p /autocompact` against a copy of the settings under
`CLAUDE_CONFIG_DIR` reported "500k tokens (from settings)", and with an invalid
value fell back to the model default without an error.
