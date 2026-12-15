---
name: feature-dev-prepares-the-code-before-the-first-test
description: Why preparatory refactoring folds into codebase-design rather than shipping as its own skill, and why feature-dev commits an agreed move alone before the slice's first test.
metadata:
  status: accepted
  topic: skill-graph
---

# feature-dev prepares the code before the first test

**Context:** thoughtbot/the-process ships `preparatory-refactor`, a skill that
sketches a feature's naive diff and names the behavior-preserving moves that
would shrink it before anyone builds it ("make the change easy, then make the
easy change"). Nothing here did that job. `codebase-design` answered placement
questions about code as it stands, and `feature-dev` reached it only from a
troubleshooting row, after Phase 4 had already failed to find a seam for its
first test. By then the slice was half-built against the hard shape.

**Decision:** The procedure becomes `codebase-design`'s
`references/PREPARING.md`, not a skill of its own. `feature-dev` runs it at the
end of Phase 3 and makes any move the user agrees to at the start of Phase 4:

- **Phase 3 runs the pass read-only**, inside plan mode, reusing Phase 2's map
  for the site, similar features, and the test command. The sketch also feeds
  the size call. Each move goes to the user with its report, and an agreed
  move goes into the plan approved at `ExitPlanMode`.
- **Phase 4 makes the moves before the first test**, on Phase 0's green suite,
  with the move's covering tests passing unchanged. They are committed alone
  as a `refactor` through `git-commit`, ahead of Phase 6's slice commit. A
  split build commits them before cutting the parts' worktrees, so every part
  starts from them.
- **A move that needs an assertion changed is the feature**, so it is backed
  out and built test-first with the rest.

**Consequences:** A `feature-dev` run can now produce two commits: the
preparatory `refactor`, then the slice. Phase 5 reviews from the branch point,
the path it already used for a resumed run, so the move is reviewed with the
feature. The ~300-line budget is measured from the preparatory commit, because
it governs the feature and the move was weighed on its own. Phase 7 reports
both SHAs.

`slice-builder` reads Phases 2, 4, and 5 but not Phase 3, so it never runs the
pass and never has a move to make. It still builds one atomic commit.

`codebase-design`'s description gains "what to refactor first so a planned
feature becomes an easy change". Its shared eval pool with `domain-modeling`
swaps one placement positive for a preparatory one, keeping 20 queries. The
eval needs a logged-in CLI, so it runs outside CI. No client permission,
sandbox, or network policy changes.

**Rejected:**

- **A standalone `preparatory-refactor` skill.** It would share
  `codebase-design`'s vocabulary, its change-history step, and its "price it,
  then decide" stance, so a third description would compete for the same
  "this code is the wrong shape" requests. Folded in, it is one more question
  the design skill answers.
- **Leaving the moves uncommitted until Phase 6.** `git-commit` would then have
  to separate refactor hunks from feature hunks in the same lines, which
  staging cannot do cleanly, and a revert of the feature would take the move
  with it.
- **Running the pass at the top of Phase 4.** It would put `slice-builder` in
  charge of detours no user approved. In Phase 3 the moves reach the user
  through the plan, where agreeing to them costs nothing.
