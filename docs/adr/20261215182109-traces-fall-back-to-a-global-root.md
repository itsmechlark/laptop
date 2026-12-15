---
name: traces-fall-back-to-a-global-root
description: Why a trace is a dated file under docs/traces/ or ~/.agents/traces/, superseded on a re-run rather than overwritten.
metadata:
  status: accepted
  topic: artifact-frontmatter
---

# Traces fall back to a global root

Extends [ADR 0014](0014-fall-back-to-a-global-home-when-the-repo-has-not-opted-in.md)
with a tenth root, the way
[ADR 0016](0016-handoffs-are-a-dated-artifact.md) added the ninth.

**Context:** The `trace` skill, adapted from thoughtbot/the-process, runs one
scenario against an app in development and records what it did. Upstream writes
the result to `docs/traces/<slug>.md`, creating the directory when it is
missing, and overwrites the file on a re-run. Creating the directory is exactly
what ADR 0014 stopped every other skill from doing. The first draft here avoided
that by returning the trace as the reply when the repository had no
`docs/traces/`, which kept the rule but lost the record: a trace in a chat
transcript cannot be compared with the next run, and the comparison is often the
most useful thing a trace produces.

**Decision:** A trace is a durable artifact under ADR 0014's rule, unchanged.
It goes to `docs/traces/` where the repository has one, else to
`~/.agents/traces/` carrying `metadata.repo`, and the skill never creates the
repository directory. `mac` provisions the root as a real directory
([ADR 0008](0008-provision-agent-state-as-real-directories.md)) and all three
clients grant it write.

The file is `<YYYYMMDDHHMMSS>-<slug>.md` and opens with
[ADR 0013](0013-one-frontmatter-shape-for-authored-artifacts.md)'s three-key
block. `name` is the scenario slug, stable across re-runs, and `metadata` holds
`status` (`current` or `superseded`), `topic`, `commit`, `supersedes`, and
`repo` in the global root. `topic` is the spec or slice topic the scenario
belongs to when there is one, so a trace joins the chain from PRD to lore note
instead of sitting beside it.

A re-run supersedes the earlier trace rather than overwriting it, as handoffs
and lore notes do: the predecessor's `status` flips, the successor names it, and
nothing else about the earlier file changes. The reply says what changed between
the two runs.

**Consequences:** Two runs of the same scenario on different commits can be
compared from files, without rerunning the old commit.

A trace now outlives the session that wrote it, so whatever it captured does too.
Outbound bodies and headers are redacted before anything is written, and a trace
in `~/.agents/traces/` can later be moved into a repository and committed.

Nothing prunes the root. Traces are read by scenario, and a chain stays short per
scenario, so supersession is enough, as it is for handoffs.

**Rejected:** Upstream's overwrite-in-place. It is simpler and always answers
"what does this scenario do now" in one path, but it erases the earlier run, and a
flat global root shared across projects cannot hold one fixed path per scenario
without a repository prefix no other root uses.

Also rejected: keeping the reply-only fallback. It needs no new root and no
change to any client's policy, but it makes a repository's history of traces
depend on whether someone created a directory, and the runs in between are the
ones that get lost.

**Evidence:** `skills/trace/SKILL.md`, `skills/trace/templates/TRACE.md`, `mac`,
`.claude/settings.json`, `.codex/config.toml.template`, `.cursor/cli-config.json`
