---
name: feature-dev
description: Take one feature slice from idea to reviewed, committed code in a single guided pass — scope it to the smallest shippable slice, build it test-first, review and fix the diff, then land it as one atomic commit. Use when asked to build, implement, or ship a feature end to end with the full discipline chain rather than by hand. Agnostic to language, framework, and repo. Not for reviewing a change that already exists, dependency upgrades, or open-ended design questions where the approach is still unsettled.
argument-hint: "[feature to build, or a slice list path and slice ID]"
disable-model-invocation: true
---

# Feature development

Take one feature slice from a rough idea to reviewed, committed code, threading four disciplines in sequence: slicing defines the work, TDD builds it, review hardens it, a clean commit lands it.

Feature to build: `$ARGUMENTS`. If nothing came with the invocation, ask what they're building — the problem it solves, who it's for, what "done" looks like — before starting Phase 0.

**The sequence is the value.** Each phase earns the next: don't slice until you understand the feature, don't build until the slice is sharp, don't call it done until the diff is reviewed and the project's checks pass, don't commit until it's green. Watering a phase down to reach the code sooner is the exact failure this workflow exists to prevent.

**One slice per pass.** This refines and builds exactly one slice. An epic — several independently shippable pieces — gets named in Phase 1 and narrowed to the single slice to build now.

## When to use this skill

- Building a feature end to end: define it, implement it test-first, review it, commit it
- A slice already scoped but not started, that should be built with the full discipline chain rather than freehand — including the next slice of an accepted slice list or a spec filed under one, which is built as agreed rather than sliced again
- A design that has been agreed and now needs building
- Not for reviewing a change that already exists — a PR, someone else's diff, a branch you didn't write — that's `code-review`
- Not for deciding *what* to build while the approach is still open — that's `brainstorming`, whose architectural path hands the approved design back here
- Not for breaking a whole epic down — that's `slice` on its own; come back with one slice
- Not for writing a plan someone *else* executes — that's `draft-plan`. This skill builds the slice itself, in this session, which is exactly the case where a plan document is ceremony. The one exception is a slice split across layers: its parts get `draft-plan`-shaped briefs for `implementer` agents, while this session keeps the "ships when" test, the shared files, review, and the commit
- Not for work already filed on an issue tracker — `triage` is the entry point for those
- Not for dependency upgrades, mechanical refactors, or a one-line fix: eight phases cost more than the work

`brainstorming` and `triage` are both user-invoke-only, so the Skill tool refuses them — route to either by reading and following the target's `SKILL.md`.

## Workflows

### The run

Track the phases in the client's task list (`TaskCreate` and `TaskUpdate` on Claude Code, loaded through `ToolSearch` when deferred), so the user can see where they are and an interrupted run is resumable. Where the session offers no task tool, keep this checklist current in your replies instead. Read each phase's detail when you reach it, not all upfront. PHASES.md is long and a plain read returns all of it, so print one section: `sed -n '/^## Phase 4:/,/^## /p' <this skill's directory>/references/PHASES.md`, with the phase's own number.

- [ ] **0. Isolate and baseline** — read and check an existing slice when there is one, run `git-worktree`'s pre-edit guard, size the test suite, and get a known-green baseline to measure against, with what can't run yet owed at the start of Phase 4 — [PHASES.md](references/PHASES.md#phase-0-isolate-and-baseline)
- [ ] **1. Frame the work** — understand the feature, and rule on one slice vs. an epic, unless the slice came from an existing list — [PHASES.md](references/PHASES.md#phase-1-frame-the-work)
- [ ] **2. Explore the codebase** — where this lands, what to reuse, how this repo tests — [PHASES.md](references/PHASES.md#phase-2-explore-the-codebase)
- [ ] **3. Shape the slice** — one job story with a "ships when" and verifiable acceptance criteria, plus a slice list file when there is more than one slice; a slice from an existing list keeps its agreed criteria and skips `slice`; then `codebase-design`'s preparatory pass, and the test list: every criterion and every spec decision that binds the slice, each with the test level its source names — [PHASES.md](references/PHASES.md#phase-3-shape-the-slice)
- [ ] **4. Build it test-first** — any agreed preparatory move first, committed alone, then strict red-green-refactor, driven by that test list, here or, for a split Phase 3 agreed, one `implementer` per layer — then the slice's new strings into every locale — [PHASES.md](references/PHASES.md#phase-4-build-it-test-first)
- [ ] **5. Review and fix the diff** — a fresh-context simplify pass, then findings, then the fixes, then the full Definition of Done — [PHASES.md](references/PHASES.md#phase-5-review-and-fix-the-diff)
- [ ] **6. Commit the slice** — `lore`'s gate for what the commit won't hold, then one atomic commit whose message carries the "ships when" — [PHASES.md](references/PHASES.md#phase-6-commit-the-slice)
- [ ] **7. Hand it back** — what shipped, what's covered, what's still waiting — [PHASES.md](references/PHASES.md#phase-7-hand-it-back)

**Plan through Phases 1–3, build from 4.** After Phase 0 (it creates a worktree, which plan mode would block), call `EnterPlanMode` and stay in it until the slice is shaped. Before Phase 4, write the sharpened slice to the plan file plan mode names and call `ExitPlanMode`, which submits that file for approval. **When the session is already in plan mode, stay in it.** Do Phase 0's reading and its three checks on an existing slice, then Phases 1–3. Make the rest of Phase 0 the plan's first step: the worktree, the install, and the baseline run right after `ExitPlanMode`, before Phase 3's writes and any code. Don't leave plan mode early to make the worktree, and don't build in the main checkout because the worktree was skipped. Enter plan mode however clear or small the slice looks: `EnterPlanMode`'s own description advises skipping it for a clear task, and this skill overrides that. On Claude Code either tool can arrive deferred; when one is missing from your tool list, load both with `ToolSearch` (`select:EnterPlanMode,ExitPlanMode`) rather than skipping plan mode. Plan mode is read-only, which fits framing and exploration, and on Claude with the `opusplan` model it runs the design phases on Opus and the build on Sonnet. On a concrete session model it changes permissions only. Clients without a plan mode skip this and run the phases as written. Because plan mode is read-only, the files Phase 3 owes — a slice list when the work holds more than one slice, criteria added to an existing list or spec, a re-cut of one, a `draft`→`accepted` status flip — go into the plan and get written right after `ExitPlanMode`, before the first test.

Phases 3, 4, 5, and 6 each run a co-shipped skill — `slice`, `tdd`, `code-review`, `git-commit` — through the Skill tool. Phase 3 skips `slice` when the slice comes from an existing list, since that list is `slice`'s output already, and closes with `codebase-design`'s preparatory pass. Phase 4 adds `translate-locales` when the app is localized and the slice added user-facing strings. Phase 5 opens with the `simplifier` agent, and Phase 6 with `lore`. Run them in sequence and keep the handoffs clean; each is rigorous on its own and your job is not to water it down. If one can't be invoked, follow its `SKILL.md` rather than skipping the phase.

### Keeping the diff lean

A small slice does not guarantee a small diff. Slicing controls *what* ships; nothing in it stops the implementation bloating with speculative abstractions, options nothing uses yet, or defensive branches no test demanded. Carry a **production-code budget of ~300 lines** from Phase 3 onward as a design constraint, and measure against it before review: [LEANNESS.md](references/LEANNESS.md).

## Gotchas

- **A green suite is not Done.** TDD proves the criteria are met; it says nothing about lint, format, type-checks, or whether the feature works on a real screen. Run all of them before the commit and report what you ran (AGENTS.md §4, *Definition of Done*) — "tests pass" claimed as done, with RuboCop or `tsc` unrun, is the most common way this workflow ships a red branch. A UI slice owes the *offer* of a browser pass — a passing component test and a working screen are two different claims, and only the user can waive the difference.

- **A new feature that changes existing behavior ships default-off.** Gate it behind a flag and keep the flag-off path behavior-preserving; keep any migration backward-compatible, expanding before it contracts (AGENTS.md §5, *Safe rollout, feature flags & migrations*). This is a Phase 3 acceptance criterion, not a Phase 6 afterthought — retrofitting a flag after the tests are written rewrites both.

- **A loaded skill is not a finished phase.** The Skill tool hands back instructions; the phase is the work those instructions describe. Phase 5 is the one that slips: `code-review` loads, one `git diff` runs, `find-bugs` loads, and the run moves on without a report from either. The review is done when `code-review`'s Output block — files covered, three axes, Coverage, Verdict — is in the conversation, with any `find-bugs` findings folded into its Defects section. The slice is still uncommitted at this point, so review the working tree; a base-ref diff with nothing committed is empty.

- **The acceptance criteria are not the whole spec.** A spec's decisions and Testing Decisions carry behavior no criterion repeats: a race between two valid writes, a cross-tenant refusal, a stale revision, a sequence whose steps must happen in order. A build driven only by the criteria leaves those untested, and the gap shows up after the fact, when someone maps evidence to decisions and finds steps tested one at a time with no test running the whole sequence. Phase 3's test list holds a line for every decision that binds the slice. Phase 5's trace reads each test, not its name, against the line it claims.

- **A non-blocking verdict is not a finished review.** `code-review`'s verdict is a merge gate: Medium and Low Defects, judgment-call Standards findings, and nits don't hold one up, so they arrive under an Approve or a Needs discussion. Phase 5 asks a different question — what to fix while the slice is uncommitted and cheapest to change — so it fixes every Medium and Low Defect, fixes the other findings worth fixing, and names the reason for each one it leaves. Shipping a known Medium because "it's non-blocking" turns the gate into a ceiling.

- **A Critical or High is never yours to wave through.** The context that wrote the code is the one most ready to believe a finding is false, unlikely, or a follow-up. Fix it, have a fresh agent confirm it isn't real, or ask the user, and don't commit until one of those has happened: [FINDINGS.md](references/FINDINGS.md).

- **Never commit before the review's fixes are green.** Phase 5 edits code outside the red-green-refactor loop, so its fixes are the least-tested lines in the diff. Make Phase 5's closing run after the last of them, and if a fix changed behavior no test covers, add that test — failing first.

- **The budget is a design constraint, not a gate you discover at the end.** Noticing a 900-line diff at the Phase 4 checkpoint means the last two hours went into code you're now deleting. Carry it from Phase 3.

- **Establish the baseline before writing anything.** An install handed to the user defers it to the start of Phase 4, never past the first test. Phase 5 cannot tell a regression from the status quo on a suite that was already red, and neither can Phase 4 — `tdd` records why under *Establish the baseline*.

- **"Run the suite" is a decision on a large one.** A suite that takes half an hour, or that only CI can run, gets a baseline from CI plus the packages this slice touches, and one closing run after the last edit, not one per phase. Phase 0 sizes it and writes the scope down (`tdd`'s [SUITE-SCOPE.md](../tdd/references/SUITE-SCOPE.md)). Passing the affected packages is never reported as the suite passing.

- **Don't pre-answer `slice`'s questions.** It is Socratic by design: it leads the user to define the work. Arriving from Phase 2 makes this harder rather than easier — you now know things the user hasn't been told, and the pull is to skip the questions and present a finished slice. Use what you learned to make the questions *specific*, not to answer them; unexamined acceptance criteria become tests that assert your assumptions instead of the user's needs.

- **Don't re-slice a slice that is already in an agreed list.** Building S3 of a list means S3's job story and criteria are already agreed. Running `slice` again re-opens settled decisions and leaves two versions of the criteria to drift apart. Phase 0 reads the entry and checks its status and dependencies; Phase 3 raises only what Phase 2 shows it missed. A real misfit goes through `slice`'s re-slicing path on the remainder, never a fresh list.

- **A slice list agreed in plan mode has not been written.** `slice`'s capture step writes a file, and plan mode blocks the write, so the list survives only in the conversation unless Phase 3 puts the path and content into the plan and the write happens right after `ExitPlanMode`. Phase 4 doesn't start until that file exists.

- **A subagent's map is not a substitute for reading the files.** Explorers return the 5–10 files worth reading; the detail has to land in *your* context before you can follow the conventions they found.

- **Don't skip Phase 2 because the change looks small.** In a mature codebase the right slice and the right tests both depend on where similar features live. Skipping it produces code that fights the grain and passes anyway.

- **A split build is still one slice.** Splitting across agents is for one slice whose layers can each be checked alone, such as a backend and its client. It is not a way to build two slices at once: if a part would ship value by itself, it is its own slice. Build it with `slice-builder` when it waits on nothing, or stack it on the slice it depends on. Without a contract written into every brief, each part builds to its own guess and both suites still pass. Bring the parts in uncommitted, so review and the commit cover the whole slice once.

- **One slice per pass, even when the next one is obvious.** Building two defeats the point: the diff stops being reviewable, and the commit stops telling one story.

- **This workflow stops at the commit.** It does not push and does not open a PR. Leave the branch ready and let the user decide — `pull-request` covers the title and description when they do.

## Troubleshooting

| Problem | Resolution |
| --- | --- |
| Work for this feature is already in the main checkout, uncommitted or on a branch cut there | Move it into the slice's worktree as `git-worktree`'s [MOVING-WORK.md](../git-worktree/references/MOVING-WORK.md) describes, then build there. Never continue in the main checkout to keep it. |
| The suite is red before you start | Fix or quarantine the failure first, or state explicitly which failures pre-date the slice. Never build on an unknown baseline. |
| `slice` surfaces more than one slice in Phase 3 | Expected — interrogating the criteria exposed scope Phase 1's size call missed. Let it finish the breakdown and write the list to a slice list file (after `ExitPlanMode`, if in plan mode), then build the first slice in its sequence and defer the rest to Phase 7. Don't force it back to one story. |
| The slice keeps growing during Phase 4 | It was an epic. Stop, return to the Phase 1/3 decision, ship the smaller piece, and defer the rest — see [LEANNESS.md](references/LEANNESS.md). |
| No seam exists to write the first failing test against | The design, not the test, is the problem, and Phase 3's preparatory pass missed it. Run that pass again on what Phase 4 has learned, put the move to the user, and make it the way Phase 4's preparatory step does: on a green suite, so set aside the test you were writing, and as its own commit, before resuming. |
| The review finds a defect that invalidates an acceptance criterion | The slice was wrong, not just the code. Go back to Phase 3, re-sharpen the criterion, and drive the correction test-first. |
| Unrelated changes are in the working tree at Phase 6 | Don't pre-split them yourself. Hand `git-commit` the full tree and the "ships when"; it makes the atomic-commit call. |
| Phases 1–3 ran on the build model instead of Opus | Plan mode never started, or the session model is fixed. Check that `EnterPlanMode` was actually called (loaded through `ToolSearch` if it was deferred), and that `/model` hasn't replaced `opusplan` with a concrete model for this session. |
| The run was interrupted | Resume from the phase checklist, re-reading only that phase's section. Re-establish the baseline first if the tree changed hands. |

## References

Read each when you reach it, not all upfront.

- [PHASES.md](references/PHASES.md) — every phase in full: its goal, the skill it hands off to, and the exit condition the next phase depends on, plus how a split build dispatches and brings back its parts
- [FINDINGS.md](references/FINDINGS.md) — what happens to each review finding: fixing Critical and High, the few reasons to leave one and who decides, the recheck, and what holds the commit
- [LEANNESS.md](references/LEANNESS.md) — the ~300-line production budget, how to measure the diff against it, the lean-implementation rules, and the three-way call when it runs over

## Attribution

- [thoughtbot/rails-consultant](https://github.com/thoughtbot/rails-consultant) - feature-dev, MIT
- [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-simplifier) - code-simplifier, Apache-2.0
- [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/feature-dev) - feature-dev, Apache-2.0
- [thoughtbot/rails-consultant](https://github.com/thoughtbot/rails-consultant/tree/main/skills/ship) - ship, MIT
