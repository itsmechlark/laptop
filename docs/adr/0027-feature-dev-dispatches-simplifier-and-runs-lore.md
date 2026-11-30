---
name: feature-dev-dispatches-simplifier-and-runs-lore
description: Why feature-dev opens its review phase with the simplifier subagent and its commit phase with lore's gates, and why no orchestrator agent was added for the full skill cycle instead.
metadata:
  status: accepted
  topic: skill-graph
---

# feature-dev dispatches the simplifier and runs lore

**Context:** A review on 2026-11-30 asked whether a new agent could run the
whole cycle of `slice`, `draft-spec`, `feature-dev`, and `lore`. The answer
[ADR 0024](0024-subagents-wrap-skills-for-fresh-context-work.md) gave still
holds. `brainstorming`, `draft-prd`, `grilling`, and `triage` are interviews.
`slice` is Socratic and ends in a cut the user agrees. `feature-dev` needs the
user to confirm the slice, approve a status flip, and settle escalations. A
subagent has no question tool, so an orchestrator agent would either guess at
those points or keep returning to the caller. The stages a fresh context helps
already have an agent.

The review did find two gaps in the orchestrator that does exist:

- **Nothing dispatched `simplifier`.**
  [ADR 0026](0026-simplifier-edits-the-callers-tree.md) added it so a cleanup
  pass could come from outside the context that wrote the code, and recorded
  that no skill dispatched it yet. `feature-dev` Phase 5 ran `simplify-code` in
  the context that had just written the slice, which is the bias the agent
  exists to avoid.
- **`feature-dev` never ran `lore`.** Phase 7 named "the rot `lore` guards
  against" but never applied the gate, so what a build taught about the
  codebase died with the context.
  [ADR 0012](0012-close-the-feedback-loop-with-backward-edges.md) routes
  lessons from review and standup into durable records. The build itself had
  no such edge.

**Decision:** Two body-only changes to `feature-dev`, with no new agent:

- **Phase 5 opens with `simplifier`,** before `code-review`. The caller briefs
  it with the repository path, the untracked files, and the test command, and
  leaves out the reasoning behind the code. It waits for the agent to return
  before touching the tree or dispatching `reviewer` and `bug-hunter`, then
  re-runs the suite instead of trusting the agent's report. Its "Bugs found"
  become Defects findings. Its "Left alone" items are worked like any other
  non-blocking finding. A host without the agent follows `simplify-code` in
  place.
- **Phase 6 opens with `lore`,** before `git-commit`. Lore's deletion test
  decides, and "nothing to record" is the expected answer. A note in the
  repository's `lore/` reaches `git-commit` with the rest of the tree; one in
  `~/.agents/lore/` needs no commit. Phase 7 reports the note's path or the
  reason there is none.

**Consequences:** Every `feature-dev` run gains one serial agent round trip
before review, small slices included. `simplifier` stays on `model: inherit`
([ADR 0025](0025-per-agent-models-are-claude-only.md)), so it's not cheap. The
cost is accepted for the reason Phase 5 already sends the Defects axis to a
fresh agent whatever the diff's size: the context that wrote the code reads
its own intent into it.

`reviewer` and `bug-hunter` can no longer start until `simplifier` returns.
Only the body enforces that wait. On Cursor and Codex, as ADR 0026 records,
nothing else stops the agent either.

ADR 0026's "No skill dispatches it yet" no longer holds, and ADR 0024's
dispatch table gains a row: `simplifier`, dispatched by `feature-dev`
Phase 5. Neither ADR is edited.

The `feature-dev` description is unchanged, so no trigger eval applies. No
client permission, sandbox, or network policy changes.

**Rejected:**

- **An orchestrator subagent for the full cycle.** It was rejected in
  ADR 0024, for the reasons in Context above.
- **A `lore` subagent.** A note records what the session learned, and a fresh
  context has none of that. The brief would have to contain the note.
- **`simplifier` beside the review agents.** It edits the tree they read, so
  they would review code that is still changing.
- **`simplifier` after the review.** Either the reviewers judge code that is
  about to change, or the simplified code goes to the commit unreviewed.
- **`lore` in Phase 7, after the commit.** A note filed in the repository would
  be left uncommitted, breaking Phase 6's clean-tree exit.
- **A saved Workflow that drives an epic's slice list.** It would build every
  `Depends on: none` slice unattended. Deferred rather than rejected: it is
  Claude-only, with no Codex or Cursor equivalent, costs many agents per run,
  and nothing yet shows one slice per pass is the bottleneck.
- **A router skill chaining `draft-prd` through `lore`.** Each skill's handoff
  section already names the next one. A router would duplicate those edges and
  need its own trigger eval.

**Evidence:** Phases 5, 6, and 7 in
`skills/feature-dev/references/PHASES.md`, and the phase checklist in
`skills/feature-dev/SKILL.md`.
