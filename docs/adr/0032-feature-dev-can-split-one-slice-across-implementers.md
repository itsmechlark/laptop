---
name: feature-dev-can-split-one-slice-across-implementers
description: Why feature-dev may build one slice as parallel implementer parts split by layer, why the parts come back uncommitted, and why re-slicing is checked first.
metadata:
  status: accepted
  topic: skill-graph
---

# feature-dev can split one slice across implementers

**Context:** On 2026-12-03 a `feature-dev` run split one slice into two
`implementer` agents: one for the backend and one for the iOS app. The main
session kept the docs, the gates, review, and the commit. Nothing in the
payload described that move. `feature-dev` said it "builds the slice itself, in
this session". `fan-out` splits independent problems, and `slice-builder`
([ADR 0028](0028-slice-builder-reviews-its-own-slice-before-committing.md))
builds separate slices in parallel. Neither covers one slice whose parts share
a contract. The run improvised two weak points. The agents got no written
contract, so a backend and a client could each pass their own tests against
different payload shapes. It also never said which shared files belonged to
which agent.

**Decision:** `feature-dev` gains an optional split build, proposed in Phase 3
and run in Phase 4:

- **Phase 3 proposes it, and the user agrees.** It qualifies only when
  re-slicing was ruled out, the parts are separate layers each verifiable on
  its own, the contract between them can be written down, and no source file
  belongs to two parts. The decision goes into the plan the user approves at
  `ExitPlanMode`.
- **Each part gets a `draft-plan`-shaped brief.** Every brief carries the same
  contract in its Interfaces section, names the files the part must not touch,
  and has the criteria pasted in. Each part runs in a `git-worktree` worktree
  cut from the slice branch, with one `implementer` per part dispatched
  together, as `fan-out` describes.
- **The main session keeps the cross-layer "ships when" test**, written red
  while the agents run, plus the shared files and everything from Phase 5 on.
- **Parts come back uncommitted**, one patch per part. First, every path a part
  changed is checked against its brief's file list. `git apply` stays silent
  when a part edits an already-staged file in different hunks, so the list is
  the partition check. Then the patch is written to `$TMPDIR` and applied with a
  bare `git apply --3way`. Phase 5 then reviews one working tree with
  `git diff HEAD`, and Phase 6 makes one atomic commit, exactly as for a slice
  built in-session.
- **A shared file a part's tests need belongs to that part.** Its worktree
  never sees the main session's uncommitted files.
- **When no test can span the parts**, as with a backend and a native app, each
  brief carries a contract test for its side of the boundary. A manual pass is
  offered across both, and the gap is named in the hand-back.

**Consequences:** Phases 5 and 6 are unchanged; a split slice is reviewed and
committed as one diff, and the ~300-line budget counts every part together.
A split costs one `implementer` per part plus worktree setup and cleanup. That
is why it is opt-in and the in-session build stays the default.

The part branches are scratch, never pushed. Because they were applied as
patches rather than merged, deleting them needs `git branch -D`. `git-worktree`
keeps that for when the user says to drop a branch, so the hand-back lists them
and the user decides. Where a sandbox refuses `git worktree remove`, the user
runs the worktree removal too.

In a worktree this session didn't create, the sandbox can refuse `git apply`'s
index write. The step then hands the user the command; `excludedCommands` is
not widened for it.

ADR 0024's dispatch table gains a row: `implementer`, dispatched by
`feature-dev` Phase 4 for a split build. ADR 0024 is not edited.

The `feature-dev` description is unchanged, so no trigger eval applies. No
client permission, sandbox, or network policy changes.

**Rejected:**

- **Splitting without a gate.** A slice that needs parallel builders to fit is
  usually two slices. Checking re-slicing first sends those to `slice` and
  `slice-builder`, where each part ships and is reviewed on its own.
- **Merging part branches with `git merge`.** It records the parts as separate
  commits, which breaks Phase 6's one atomic commit and lets a bisect land on
  a backend without its client.
- **Applying parts with `git cherry-pick --no-commit`.** Applying a part commit
  by commit breaks on a conflict: `--continue` refuses the dirty tree, and the
  part's later commits are silently left out. A single three-way patch per part
  either lands whole with conflict markers, or is refused whole.
- **Leaving the split to `fan-out` alone.** It does not know a slice's
  "ships when" test, its uncommitted Phase 3 writes, or that review has to run
  once over the combined tree. Those belong to `feature-dev`.
- **A `slice-builder` per part.** Each would review and commit its half on its
  own, which is the separate-PR model for independent slices and duplicates
  Phase 5 for each part.

**Evidence:** Phases 3 and 4 and *Splitting the build across agents* in
`skills/feature-dev/references/PHASES.md`; the phase checklist and gotchas in
`skills/feature-dev/SKILL.md`; the pointer under *Essential complexity* in
`skills/feature-dev/references/LEANNESS.md`.
