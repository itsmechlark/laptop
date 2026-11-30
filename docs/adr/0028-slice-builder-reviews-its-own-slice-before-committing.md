---
name: slice-builder-reviews-its-own-slice-before-committing
description: Why a ninth subagent, slice-builder, builds one agreed slice end to end so independent slices can run in parallel, and why it is the one agent that dispatches others — its own simplify, review, and bug-hunt — before it commits.
metadata:
  status: accepted
  topic: agents
---

# slice-builder reviews its own slice before committing

**Context:** `feature-dev` builds one slice per pass in the main thread. An
epic's slice list often holds several slices that wait on nothing unshipped and
touch disjoint files, and those wait in line for no reason. Building them in
parallel needs an agent per slice. Earlier the same day,
[ADR 0027](0027-feature-dev-dispatches-simplifier-and-runs-lore.md) deferred a
saved workflow for this, partly because nothing yet showed one slice per pass
was the bottleneck. Parallel slice building was then requested directly, and
an agent dispatched through `fan-out` works on every client, where a workflow
works on Claude Code alone.

[ADR 0024](0024-subagents-wrap-skills-for-fresh-context-work.md) rejected an
orchestrator subagent running the whole pipeline, because the pipeline needs a
person at several points. Most of those points come before the build. An
`accepted` slice list means `slice`'s questions are answered, the cut is
agreed, and the status flip has happened. What remains after that is either
returnable — escalations, a criterion that looks wrong, a browser pass — or
the caller's: pushing, opening a PR, ticking criteria once the slice lands.

`implementer` is the wrong fit. It builds one task from a `draft-plan` plan,
and a slice built cold from a plan costs a `spec-writer` and a `cold-reader`
pass per slice before anything is built. It also commits before any review, so
the findings land as later commits, or not at all if nobody dispatches the
reviewers.

The documentation, checked on 2026-11-30, settles whether an agent can
dispatch others. [Claude Code](https://code.claude.com/docs/en/sub-agents) lets a
subagent spawn its own, three layers below the main conversation by default,
when its `tools` list includes `Agent` or it sets no `tools` at all.
[Cursor](https://cursor.com/docs/context/subagents) allows one level of
nesting: a subagent the main agent launched can launch its own, but those
cannot launch more. [Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents)
does not document nesting.

**Decision:** Add `slice-builder`, the ninth agent. It builds one slice from an
`accepted` list, inside a worktree the caller prepared, by `feature-dev`'s
Phases 2, 4, and 5. It commits once, only after review:

1. It checks the slice may be built — list `accepted`, every `Depends on:`
   slice landed with its criteria ticked, no `Shares files with:` sibling in
   the same batch — and takes a baseline.
2. It explores the code itself and builds every criterion test-first.
3. It dispatches `simplifier`, waits, then dispatches `reviewer` and
   `bug-hunter` together over the uncommitted work. A dispatched agent does
   not start in the worktree, so each brief pins the scope to it with
   `git -C <worktree>`.
4. It fixes every finding by Phase 5's rules. When a Defect fix changed code,
   it runs `reviewer` and `bug-hunter` again over the whole diff, at most twice.
   A blocking finding left after that, or a Spec finding that says a criterion
   is wrong, holds the commit. An escalation that no edit resolves, such as a
   Needs discussion verdict, goes into the commit body and the return instead,
   so the user decides on an unpushed branch.
5. It runs `lore`'s gates and commits, when the brief allows. It never pushes.

It is the only agent allowed to dispatch others, and only those three. ADR
0024's dispatch table gains its row here: `simplifier`, `reviewer`, and
`bug-hunter`, dispatched by `slice-builder`; `slice-builder`, dispatched by
the main session through `fan-out`. ADR 0024's other rules hold:
it never interviews, returns what only the user can decide, and commits only
when its brief says so. The agents it dispatches all keep "don't dispatch
agents", so nesting stops one level below it: main session, `slice-builder`,
then its reviewers. That fits Claude Code's default depth and Cursor's limit.

Where it cannot dispatch, as Codex may not, it follows `simplify-code`,
`code-review`, and `find-bugs` itself and says that the review ran in the
context that wrote the code.

It stays on `model: inherit`
([ADR 0025](0025-per-agent-models-are-claude-only.md)), because it writes
production code. Its reviewers run on their own definitions' models.

**Consequences:** One slice costs at least four agents: the builder,
`simplifier`, `reviewer`, and `bug-hunter`, plus two more for each re-review
round. Three slices in parallel are twelve or more, all counting toward
`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` (20 by default). Whether an agent a
workflow starts may nest its own agents is not documented, so `fan-out` from
the main session is the route the documentation supports; under a workflow the
agent may fall back to reviewing in its own context. No nested dispatch has
been run yet, so where a nested agent's shell starts is inferred; pinning every
brief to the worktree is what keeps that from mattering.

Each slice's branch is cut from the freshly fetched default branch and ships as
its own pull request. That departs from `fan-out`'s usual integration, which
merges every agent's branch into the caller's, so `fan-out`, its
`WORKTREES.md`, and `slice` say so. The agent reads the slice list at the
caller's path rather than its worktree's copy, because the ticks that mark a
dependency landed may not be on the default branch yet.

A subagent's working directory resets between shell calls, so the agent's
bare-git commit can find itself outside the worktree. It checks the location
just before committing and, on a mismatch, leaves the work uncommitted for the
caller, as `implementer` and `fan-out`'s prompts already do.

On Claude Code it sets no `tools`, so it gets every subagent tool, `Agent`
included. Inside a subagent definition, `Agent(name, …)` cannot narrow which
agents it may start; Claude Code ignores the list there. Only its body limits it
to the three it names. On Cursor and Codex, as ADR 0024 records, the body and
the parent's sandbox are all there is.

The caller still owns what comes after: pushing, PRs, and, once each slice
lands, flipping the list's status and ticking criteria. `slice` and `fan-out`
name the agent as the way to build independent slices in parallel, and
`feature-dev`'s Phase 7 points waiting slices at it. `feature-dev` remains the
path for a slice that still needs shaping or that stacks on an unmerged one.

`check-payload`'s agent checks apply unchanged: the agent writes, so it sets
no `readonly`, and each skill it preloads is named by path in its body.
Neither `feature-dev`, which is flagged, nor the skills its reviewers use are
preloaded, because the body reads them by path where it needs them.

**Rejected:**

- **Review by the caller after the agent commits.** The findings would land as
  follow-up commits, or not at all when the caller moves on. Reviewing before
  the commit is the same rule `feature-dev` follows.
- **Review in the agent's own context everywhere.** The context that wrote the
  code is its weakest reviewer, which is why `feature-dev` Phase 5 sends the
  Defects axis to a fresh agent whatever the diff's size. It stays only as the
  fallback where dispatch is impossible.
- **Widening `implementer`.** Its contract is one planned task whose design is
  settled. A slice still needs exploring, and a description covering both
  would blur which one the client picks.
- **Building a slice that depends on an unmerged one.** That is a stack, and
  stacking is sequential; `feature-dev` with `gh-stack` handles it.
- **Unlimited review rounds.** Two rounds that each still turn up a blocking
  finding mean the slice or its criteria need a person, not a third pass.

**Evidence:** `agents/slice-builder.md`, the roster and integration step in
`skills/fan-out/SKILL.md`, "Handing a slice off" in `skills/slice/SKILL.md`,
and Phase 7 in `skills/feature-dev/references/PHASES.md`.
