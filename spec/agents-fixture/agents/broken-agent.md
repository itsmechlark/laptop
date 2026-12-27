---
name: not-the-filename
description: "Fixture for check-payload's self-test. Not an agent; it lives under spec/ and never ships. Quoted, so this #412 is text and not a comment."
tools:
  - Read
  - Grep
skills:
  - feature-dev
  - no-such-skill
  - tdd
model: gpt-5.6-sol
effort: extreme
mcpServers:
  - github
isolation: worktree
experimental:
  cacheTtl: 2h
---

# Agent definition fixture

Seventeen deliberate violations across this file, `withheld-agent.md`,
`granted-agent.md`, and the `nested/` directory beside them. `check-payload`
scans this directory before it scans `agents/`: if it does not find exactly
seventeen, the check itself is broken and the run fails loudly. Keep every line
as it is. They are assertions, not prose.

Twelve live in this file:

1. The name in the frontmatter does not match the filename.
2. The description is quoted, which the Codex generator would copy verbatim.
3. The tools, written as a block list, grant no Edit or Write, yet `readonly`
   is not set.
4. It preloads `feature-dev`, a flagged skill. The body names
   ~/.agents/skills/feature-dev/SKILL.md, so only the flag fires.
5. It preloads `no-such-skill`, which does not exist. The body names
   ~/.agents/skills/no-such-skill/SKILL.md, so only the absence fires.
6. It preloads `tdd`, which exists and is not flagged, but the body never names
   its path.
7. The model is a full ID from another vendor, not a Claude alias or inherit.
8. The effort is not a level Claude Code defines.
9. It sets `mcpServers`, a capability grant only Claude Code honors.
10. The body holds the TOML literal-string delimiter: '''
11. It sets `isolation`, which makes Claude Code create an `agent-<id>` worktree
    outside `git-worktree`.
12. Its `experimental.cacheTtl` is `2h`, not one of the `5m` or `1h` Claude
    Code accepts.

One line here must stay quiet. The quoted description holds a hash mark after
a space, and inside quotes that is text. If the comment check fires on it, the
count reaches eighteen and the run fails.
