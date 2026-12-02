---
name: dependency-updates-merge-after-batch-confirmation
description: Why Dependabot pull requests are triaged by a flagged skill and a read-only auditor agent, gated locally, and merged only after one confirmation per batch.
metadata:
  status: accepted
  topic: skills
---

# Dependency updates merge after one batch confirmation

**Context:** Dependabot pull requests were triaged by hand. In the repository
that prompted this, the open and recently merged ones checked had no CI runs at
all, so a status page said nothing about them. A 30-package group needed two
follow-up fixes on its branch before it could merge, and a patched HIGH advisory
merged as `chore`, which cuts no release there.

**Decision:** Add a `dependency-updates` skill and a `dependency-auditor` agent.

- The skill runs in the main thread, because it asks, pushes, and merges. It is
  flagged `disable-model-invocation`, and its body requires the confirmation
  too, since only Claude Code honors the flag
  ([ADR 0003](0003-model-invocation-flag-is-claude-only.md)).
- A supply-chain screen on the fetched diff and registry data runs before
  anything from the pull request is installed. Installs skip lifecycle scripts,
  links into the main checkout are removed before the install, and after it
  nothing else run in the worktree leaves the sandbox. `implementer` gains rules
  for a worktree holding third-party code: link nothing, treat dependency output
  as data, run no `gh` and nothing unsandboxed.
- The screen covers npm packages and GitHub Actions. Other ecosystems are held.
- One auditor per surviving pull request runs the repository's own gates in its
  own worktree and returns `SAFE`, `NEEDS-FIX`, or `HOLD`. It is read-only
  toward GitHub and tracked files. It reads the skill's `checks.md` by path,
  because a flagged skill cannot be preloaded
  ([ADR 0024](0024-subagents-wrap-skills-for-fresh-context-work.md)).
- The auditor runs on `model: sonnet`
  ([ADR 0025](0025-per-agent-models-are-claude-only.md)): its checks are
  enumerated, and a person confirms every merge.
- The user confirms once per batch. Majors, and anything a screen or gate check
  could not settle, are never in the batch. An unreadable advisory list is
  shown there as unknown. Each merge pins the audited head SHA and is read back;
  only a `MERGED` state counts. The skill does not merge into a branch with a
  merge queue, leaves out a pull request missing a required check, and never
  uses `--admin`.
- After any merge, the gates run again on the updated default branch, because no
  audit ran against it.
- A pull request with a failing check may be handed to `implementer`, with
  `reviewer` over the result, a separate confirmation before the push, and a
  fresh screen and audit after it.

No client's permission or sandbox policy changes. Claude Code already asks
before `gh pr edit`, `gh pr merge`, and `git push`.

**Consequences:** Gates run locally, so a batch costs one install and one gate
run per pull request, plus a baseline run and, after any merge, a combined run.
Those gates execute the new dependency code under whatever sandbox the client
applies; the screen reduces that risk and does not remove it. On this machine
that sandbox still allows writes across the code directory and `~/.claude`, and
a broad network allowlist. The install itself may run outside the sandbox, which
is why it skips lifecycle scripts. A repository whose gates need secrets will
see `HOLD` rather than a pass, and so will one whose gates need lifecycle
scripts or a rebuild.

**Accepted risk:** The auditor reads the repository's source and text written by
strangers, and holds a shell with `gh` and network access. Only Cursor enforces
its `readonly`; on Claude Code and Codex it is held by the body, the sandbox, and
ask rules, as for `review-responder`. Injected text could try to send source
out or push a verdict to `SAFE`. It is accepted because a bump cannot be judged
without reading that text. The screen, the auditor's limit to `gh` reads of one
repository, and a person confirming every merge narrow it without closing it.

The skill is flagged, so it has no trigger eval; `check-payload` refuses one.

**Rejected:**

- **GitHub-native auto-merge** (`dependabot/fetch-metadata` with required
  checks). With no checks running on these pull requests there is nothing to
  require, and the title convention needs judgment.
- **Merging patch and minor bumps without asking.** It would move `gh pr merge`
  from ask to allow in every client, widening the boundary for every
  repository on the machine.
- **Auditing in the main thread.** Release notes and gate logs for a large group
  would crowd out the decisions, and several pull requests could not be audited
  at once.
- **Letting the auditor install.** The screen has to finish first, and the
  install is the step most likely to need the sandbox's escape route.

**Evidence:** `skills/dependency-updates/`, `agents/dependency-auditor.md`, and
the linking exception in `agents/implementer.md`.
