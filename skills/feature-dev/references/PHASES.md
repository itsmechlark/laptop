# The phases

Each phase has a goal and an exit condition. Read the phase you are entering; don't read ahead. The budget referenced from Phase 3 onward is in [LEANNESS.md](LEANNESS.md).

## Phase 0: Isolate and baseline

**Goal:** a place to work that can be thrown away, and a suite whose result means something.

**When the work is a slice that already exists, read it before isolating.** The invocation may name a slice list and a slice ID, or a spec written under one, whose `part-of: slice/<list>#<id>` names the list by its frontmatter `name`. Where the invocation names only a feature, look in `docs/slices/`, and in `~/.agents/slices/` among lists whose `metadata.repo` is this repository. A list found this way is a candidate, not a decision: ask whether this work is that list's, and on a no, or no match, run the phases from scratch as written. A list given without a slice ID means its next slice: the first in its sequence with a criterion still `- [ ]` and its dependencies in. Propose that one and let the user confirm it. Read a list inside the repository as the default branch has it after a `git fetch` (`git show origin/HEAD:<path>`), since a stale checkout can predate other slices' ticks. Read the slice whole: its job story, "ships when", acceptance criteria, and `Depends on:`. Then read the spec its `Spec:` line names, matched by frontmatter `name` in `docs/specs/` or `~/.agents/specs/`; that spec carries the detail behind the slice's criteria, as Acceptance Criteria of its own. Where the list's intro names an index spec, read it too: its inherited decisions bind this slice, and its Acceptance Criteria must hold at this slice's merge, though they are ticked only when the last slice lands. Then check three things. Failing any one stops the run before a worktree exists:

- **The plan is agreed.** The list's `metadata.status` is `accepted`, or `draft` and the user confirms it now; Phase 3 then flips it. A governing spec reads `accepted` or `draft` the same way; one that is `superseded` or `done` is the wrong spec to build from.
- **It hasn't shipped.** A slice whose criteria are all ticked `- [x]` is done; ask which slice was meant. A partly ticked one is unfinished: its ticked criteria are verified behavior to keep green, and the ones still `- [ ]` are the work.
- **Its dependencies are in, or can be stacked on.** Each slice named in `Depends on:` has every criterion ticked, or the user names its unmerged branch and agrees to stack on it, since the list records no branches. A dependency that is neither gets built first.

**Invoke `git-worktree` and take its pre-edit guard's ruling** — don't decide isolation by feel. The guard reads where you actually are; on the default branch in the main checkout it rules for a worktree, which is the ordinary outcome here rather than an exception earned by a long slice or a dirty tree. `git-worktree` then handles placement, branch naming, linking git-ignored local agent config, and installing the stack's dependencies. **Work already started in the main checkout moves with the slice.** That covers uncommitted edits on the default branch, or a branch the user cut there for this feature. This workflow requires isolation, which the guard's non-default-branch row counts as preferring a worktree. Carry the work into the worktree as `git-worktree`'s [MOVING-WORK.md](../../git-worktree/references/MOVING-WORK.md) describes, and build there rather than in the directory the run started in. Edits in that tree that aren't this feature's stay where they are; ask when you can't tell. **A worktree whose install failed is still where the slice is built.** Cutting the feature branch in the main checkout because dependencies wouldn't install is the failure this phase exists to prevent. Follow `git-worktree`'s step 4, hand the user the install command, and carry on with Phases 1–3 in the worktree, since they need no dependencies. Run the baseline once the install lands, still before Phase 4. Only the user can move the build to the main checkout. **A slice stacking on a dependency's unmerged branch takes that branch as its start-point** wherever the run began. From the main checkout that is `git-worktree`'s explicit `<start-point>` (step 2), never the `origin/HEAD` default; from the dependency's own worktree it is the stacked row below.

**Building slice N of an epic is the case that catches people out.** Sitting in the previous slice's worktree, the guard does not rule "proceed" just because a worktree exists — a branch carrying finished-but-unmerged commits is the wrong place to start the next slice, and `git worktree add -b` would silently base it on that branch. Take the guard's second ruling and settle the start-point through `git-worktree`'s *Choosing the base*: merged predecessor or independent slice → a fresh worktree off the default branch; a slice that **depends** on the unmerged one → **its own new branch** stacked on the predecessor, cut here in this worktree (`git switch -c …`, or `gh stack add`). Either way you end Phase 0 on a branch that did not exist when you started. Reading "stacked, in the same worktree" as "keep committing on the predecessor's branch" is the failure this ruling exists to prevent — it puts two slices on one branch and Phase 6 can no longer commit them apart.

Then **run the test suite once, before touching anything.** Note the result:

- **Green** — you have a baseline. Every red from here on is yours.
- **Red** — say so now and settle it before Phase 4. Fix it, quarantine it, or write down exactly which failures pre-date the slice. On an unknown baseline, TDD's "watch it fail" proves nothing and Phase 5 cannot distinguish a regression from the status quo.

Run the linter and type-checker too if they're fast. Knowing the repo was already clean is what lets you claim Definition of Done honestly at Phase 5.

**On a stacked slice, the baseline is the parent branch's, not the default branch's.** You inherit whatever the layer below shipped, so measure against it — held against the default branch, the parent's own changes read as your regressions in Phase 5.

**Exit:** isolation resolved by the pre-edit guard, and a written baseline, or the install handed to the user with the baseline owed before Phase 4 — and, for an existing slice, its ID, the list's path, and the three checks passed. State the branch by name and what it was cut from — if that branch already existed when Phase 0 began, and this is not a continuation of the work it already carries, Phase 0 is not done. Phase 0 is not done either while the slice's branch or its work sits in the main checkout, whoever put it there, unless the user chose to build there when asked.

## Phase 1: Frame the work

**Goal:** understand what the user wants, and confirm it is a single slice before investing.

**A slice Phase 0 read from an existing list is already framed.** The list made the size call, so don't make it again or ask the questions below. Confirm in a sentence which slice you're building and from which file, then move to Phase 2.

If the request is unclear, ask what they're building — the problem it solves, who it's for, what "done" looks like. Keep it short: `slice` interrogates scope properly in Phase 3, so here you only need enough to explore the codebase intelligently.

If the shape of the thing isn't settled — the approach is open, or the design needs working out before anyone slices it — that is `brainstorming`, which is user-invoke-only: read and follow its `SKILL.md` rather than invoking it, and come back here when its architectural path hands over an approved design. If the work arrived as an issue-tracker item rather than a conversation, `triage` is the entry point (also user-invoke-only — read and follow its `SKILL.md`).

Then make an explicit call on size: **is this one slice, or an epic hiding several?** A slice is something a real user can touch and a stakeholder can see value in, shippable on its own.

- **One slice** → confirm your understanding in a sentence or two and move on.
- **An epic** → say so plainly, help name the pieces briefly, then ask which single slice to build now. If they want the whole epic broken down first, that is `slice`'s large-feature path on its own — point them there and stop. The pieces you didn't pick are not discarded: carry them into Phase 3, which captures them in the slice list file.

**Exit:** one named slice, confirmed by the user, and — for an epic — the other named pieces held for Phase 3's list.

## Phase 2: Explore the codebase

**Goal:** ground the slice in how this codebase actually works, so the acceptance criteria are realistic and the implementation follows existing conventions instead of inventing new ones.

This matters most in a mature codebase: the right slice and the right tests both depend on where similar features live, what the testing conventions are, and which abstractions already exist. Skipping it produces slices that ignore reality and code that fights the grain.

Match the effort to the feature. For a small, well-understood change, a few targeted reads inline are enough. For unfamiliar territory or work spanning layers, dispatch parallel explorers — `fan-out` covers the partitioning, the self-contained prompts, and the integration, and its rules apply here: read-only explorers can share one checkout, and nothing they report is true until you've checked it. Three angles worth one agent each:

- Find features similar to this one and trace their implementation end to end.
- Map the architecture and conventions for the area this slice touches — wherever it lands: data, domain logic, endpoints, UI, background work.
- Identify the testing patterns relevant to this work: the framework, how tests are structured across layers (end-to-end, integration, unit), and what factories, fixtures, and helpers exist.

For a single unfamiliar file, class, or flow, `explain` builds the mental model faster than an explorer does — it reads for comprehension rather than searching.

Give every explorer the same return contract, whatever angle it covers. `fan-out` requires one contract for the whole dispatch; this is what an exploration's should be:

- **Every claim anchored at `path:line`.** An unanchored report has to be re-searched before you can trust it, which costs more than the exploration saved.
- **A trace, not an inventory** — the entry point through the layers to wherever the work lands, naming the transformation at each hop rather than listing the files it passed through.
- **The 5–10 files most worth reading.**

Then **read those files yourself.** The explorers build the map; you need the detail in context to write code that matches it.

**Exit:** a short summary of the patterns that will shape the slice — where the code will live, what it should look like, what to reuse, and **what already exists.** That last part changes the slice: if the feature is half-built, or an adjacent one already covers part of it, Phase 3 needs to know before it starts asking questions. A slice shaped in ignorance of a half-finished implementation is a slice that will be re-cut in Phase 4.

## Phase 3: Shape the slice

**Goal:** turn the framed feature into one sharp slice with real acceptance criteria.

**A slice taken from an existing list is already shaped, so don't invoke `slice`.** Its job story and criteria were agreed when the list was accepted. Running the interview again re-opens decisions the user already made and produces a second copy of the criteria that drifts from the file. Take them verbatim as Phase 4's specification, together with the Acceptance Criteria of the slice's spec where one exists: two checklists at two altitudes, both built. What this phase still owes is a check of what the list could not know before Phase 2: the rollout and migration shape, where the slice touches existing behavior or the schema and its criteria say nothing about either; criteria specific enough to become tests; and the size budget. Those paragraphs below apply, as do the planning-artifact, status-flip, and plan-mode paragraphs. The ones about running `slice` and capturing a new list don't; the list you built from is the list.

Raise each gap with the user rather than filling it in yourself; changing a criterion is their call. An agreed addition goes where its altitude puts it: into the governing spec's Acceptance Criteria when it names a mechanism or a detail of the behavior, and into the slice's entry as a `- [ ]` criterion only when it changes what the slice delivers to someone. With no spec, it goes into the entry. Never into both: a copy in each is two lists to keep in step. An addition to an `accepted` spec is an amendment (`draft-spec`'s *Keep it current once accepted*): date it in `metadata.amended`, and Phase 6 commits it first, ahead of the slice's code. Where the repository squash-merges, tell the user it belongs in its own pull request, or the design change lands folded into this one. That is an edit, not a re-cut. The slice itself is wrong only when Phase 2 shows it can't fit: far over budget, or largely built already. Then invoke `slice` for its *Re-slicing after something shipped* alone, to re-cut the remainder in that same list rather than from a blank page. The re-cut is a write like any other below. Carry its first slice into Phase 4; when that is not the slice Phase 0 checked, run Phase 0's checks on it, and name the branch for it, first.

**Otherwise, invoke `slice`** and let it lead the conversation. Phase 1 already established this is a single slice, so it should sharpen it into one job story — its small-feature path. Feed it what you learned in Phases 1–2 so the conversation starts warm, and let it ask its own questions rather than pre-answering them.

What you need out of this phase: a job story with a clear **"ships when"** and concrete **acceptance criteria** covering the happy path, the edge cases, and the error states. Those aren't paperwork — they become the failing tests in Phase 4. Push until each criterion is specific and verifiable ("a user can X and sees Y"); a vague criterion produces a vague test that proves nothing.

Two criteria are easy to forget here and expensive to retrofit once tests exist:

- **The rollout shape.** If the slice changes behavior an existing user already depends on, it ships behind a default-off flag, and the flag-off path must be behavior-preserving. Write that as a criterion — "with the flag off, X behaves exactly as before" — so Phase 4 tests both paths (AGENTS.md §5, *Safe rollout, feature flags & migrations*).
- **The migration shape.** A schema change is additive first: add and backfill, switch reads and writes, remove the old shape later. Say which step this slice is.

**Then ask whether the code should change shape before the slice is built.** Invoke `codebase-design` and run its preparatory pass over the slice's criteria. The pass lives in its [PREPARING.md](../../codebase-design/references/PREPARING.md), and it reads code without editing any, so it fits plan mode. Phase 2's map already holds most of its recon: the site, similar features, and the test command. Fill the gaps rather than exploring again. The pass adds two things Phase 2 didn't: a naive sketch of the slice's diff, and the file lists of past features that landed in the same place. Each move it reports is a detour, so put it to the user with its report; never take one on your own judgment. An agreed move goes into the plan, and Phase 4 makes it before the first test. Zero moves is the common result and costs one line in the plan.

Close with a rough **size budget**: given what Phase 2 revealed and what the sketch shows, does this look buildable in under ~300 lines of production code? If it clearly can't, that is usually a signal the slice is still too big rather than that the budget is wrong — interrogate it now, while re-slicing is cheap. See [LEANNESS.md](LEANNESS.md).

**Then decide how Phase 4 builds it: here, or split across agents.** The default is here. Propose a [split build](#splitting-the-build-across-agents) only when all of these hold, and put the proposal to the user — it spends one agent per part:

- **Re-slicing was ruled out first.** If either part would ship value on its own, it is two slices. Cut them, let `slice-builder` take each one that waits on nothing, and stack the one that depends on the other. A split build is for one slice whose essential complexity spans layers, not for scope that outgrew the budget.
- **The parts are separate layers, each verifiable on its own** — a backend and a mobile client, a service and its worker — with their own test suites, run without the other part running.
- **The contract between them can be written down now**: the endpoint, payload, event, or type each part consumes and produces. If it can't, the design isn't settled enough to split.
- **No source file belongs to two parts.** Shared files — lockfiles, schema dumps, migrations, locale files, docs — go to exactly one part or stay with you. A shared file a part's tests need, such as the migration behind a backend's new column, goes to that part. Its worktree never sees your uncommitted work, so a part that needs a file you kept can't go green.

When the split is agreed, the plan names each part, its files, the contract, and which shared files stay with you, alongside Phase 3's other writes.

**If `slice` surfaces more than one slice, don't force it back to one story.** It takes Phase 1's size call rather than re-opening it, but pushing on the acceptance criteria can still expose scope that call missed — and then it switches to its large-feature path. Let it finish the breakdown, then carry only the first slice in its sequence into Phase 4. The rest are Phase 7's to hand back.

**More than one slice means a slice list file, every time.** That covers a breakdown `slice` produced here, and an epic whose pieces Phase 1 named. Run `slice`'s *Capture the list before it evaporates* step in full: settle the path with the user (its `docs/slices/` or `~/.agents/slices/` rule, its timestamped name), the frontmatter, the job stories verbatim, and its Release Gates, Known Gaps and Deferred sections. A Phase 1 piece that was never cut into a job story goes under Deferred, as that step defines it. Agreeing on the list in conversation does not count as capturing it.

**A planning artifact inside the repository is not part of the slice.** That covers a list filed here, and an existing list or spec this phase edited: added criteria, a re-cut, a status flip. Make the edit in this slice's worktree, never the main checkout. It stays out of the budget count ([LEANNESS.md](LEANNESS.md#measuring-before-review)) and out of Phase 5's review scope, and Phase 6 commits it separately.

**If you're building from a spec, slice list, or plan still marked `draft`, flip its `metadata.status` to `accepted`.** Confirming the slice with the user is the agreement that state records; leaving it `draft` while code lands against it is the field lying.

**Plan mode is read-only, so these writes wait for `ExitPlanMode`.** In plan mode, settle the list's path and contents, any criteria added to an existing list or spec, any re-cut of one, and the status flip, and put them in the plan you submit with the exact path and full file content. Then, right after exiting, make those writes **before Phase 4's first test**. A write left until after the build tends to get forgotten, and when it does, the list is lost along with the conversation. On a client without plan mode, write them here.

**Exit:** one job story to build now — a "ships when", verifiable criteria including rollout and migration shape, the preparatory moves the user agreed (or none), a size call, and the build mode: here, or a split the user agreed — plus, when the work holds more than one slice, the slice list written to a named path with its other slices deferred there. Built from an existing list, the job story is that list's entry, any agreed additions are queued for writing into it, and no new list exists.

## Phase 4: Build it test-first

**Goal:** implement the slice with strict, outside-in TDD, driven by the acceptance criteria.

**First, settle a baseline Phase 0 left owed.** Where the install went to the user, confirm it ran, then run the suite in the worktree and note the result as Phase 0 describes. Until that baseline is written, the first test's red proves nothing, so don't write one. A red baseline here arrives after the user approved the plan, so the fix or quarantine Phase 0 calls for is new work: put it to the user before building.

**Then check that Phase 3's writes landed.** Any slice list Phase 3 captured should exist at its named path, any criterion it added to an existing list or spec, or re-cut, should be in that file, and any artifact it flipped should read `accepted`. Make whichever write is missing before the first test.

**Then make any preparatory move Phase 3 agreed, still before the first test.** Follow `codebase-design`'s [*Hand it on*](../../codebase-design/references/PREPARING.md#hand-it-on). Work on Phase 0's green suite, one move at a time, and run the move's `Covered by:` command after each, with no assertion changed. Where it said `nothing`, write a test that pins today's behavior and see it pass before moving anything. Run the full suite, then commit the moves alone through `git-commit` as a `refactor`. The feature's diff then starts from the easy shape, and the move can be reverted on its own. Phase 3 already put that commit in the plan the user approved. A move that needed an assertion changed was the feature, not preparation: back it out and let `tdd` build it with the rest. A split build commits the moves here too, before its step 2 cuts the parts' worktrees from this branch, so every part starts from them.

**When Phase 3 agreed a split build, follow [Splitting the build across agents](#splitting-the-build-across-agents) in place of the next three paragraphs** (`tdd`, outside-in, leanness), then rejoin this phase at the locale step. The split carries leanness into each brief and measures the budget itself. Everything from Phase 5 on runs once, over the combined tree.

**Invoke `tdd`** and run its process without shortcuts. Hand it the acceptance criteria as the specification — the slice's, and its spec's where one exists: each criterion is a behavior that needs a failing test before any production code exists.

The two skills fit together: `slice` produced the observable behaviors, and TDD drives them outside-in — start with a high-level test for the "ships when" behavior, let its failure push you down through the layers, write minimal code at each. Honor the Iron Law: no production code without a failing test first. The slice is done when every criterion is covered by a test you watched fail and then pass, and the suite is green with pristine output.

Keep the implementation lean while you build, and measure the diff against the budget before moving on — both are in [LEANNESS.md](LEANNESS.md).

**In a localized app, the slice's strings ship in every locale.** User-facing text goes through the i18n layer the neighboring code uses, never as a literal. Once the slice's own tests are green, **invoke `translate-locales`** for the keys this slice added or reworded in the source locale — before the full suite, where a missing-translation spec would otherwise stay red. A key that exists only in `en` falls back, shows the raw key, or raises in every other locale, and that is a defect on a normal path, not a follow-up. Translated locale files are data and stay out of the budget ([LEANNESS.md](LEANNESS.md#the-budget)). When the repo deliberately routes translation through a TMS or a translation team instead, say so in Phase 7 rather than translating.

**Exit:** any agreed preparatory move committed alone on a green suite; every criterion covered by a test that was red before it was green, a green suite, the slice's new strings present in every shipped locale (or handed off, with a named reason), and a diff measured against the budget.

## Phase 5: Review and fix the diff

**Goal:** catch the bugs, quality issues, and convention violations TDD won't surface; fix them; then satisfy the full Definition of Done.

**Simplify first, from outside this context.** This context wrote the code and reads its first shape as the intended one, which is the bias a cleanup pass has to escape. Before the review, dispatch the `simplifier` agent this payload ships over the slice as uncommitted work. Brief it with the repository's absolute path, the untracked files from `git status --short`, and Phase 0's test command, and name any slice list or spec Phase 3 filed or edited as out of scope. Keep that `git status --short` output: it is the slice's file list, and the bounds check below compares against it. Leave out the reasoning that produced the code (`fan-out`'s *Hand over the evidence, never your conclusion*). It edits this tree in place, so wait for it to return before touching the tree or dispatching the review agents below. Those agents have to read what it left. **Then check that it stayed in bounds**, since the agent that made an edit is the worst judge of whether the edit stayed small. Run `git status --short` again and compare. A non-test file that wasn't on the slice's list held no slice work, so restore it with `git checkout -- <path>` (delete it if the pass created it) and name it in Phase 7. A test it edited is within its brief whether or not the slice touched it, but read the hunk: a changed assertion means the pass changed behavior, which a simplification must not. Only then re-run the suite, rather than trusting its Verification block. Treat its **Bugs found** as Defects findings and its **Left alone** items like the non-blocking findings below. A pass that changes nothing is a normal result. Where the host has no `simplifier`, follow `simplify-code` in place.

TDD proves the slice does what the criteria demanded. It does not prove the code is simple, secure, or idiomatic. **Invoke `code-review` over the slice as uncommitted work.** Commits are deferred to Phase 6, so on a branch Phase 0 just cut the whole slice is in the working tree and `<base>...HEAD` is empty — an empty fixed-point diff is a stop in `code-review`, not a pass. Only when the branch already carries commits of this slice (a resumed or continued run, or a preparatory move Phase 4 committed) pass the branch point as its argument — the remote-tracking form of the ref Phase 0 cut from, or the parent branch on a stack — and tell it to pull the uncommitted work in alongside. Either way, untracked new files appear in no diff; make sure `git status --short` is part of the file set. Leave out any slice list or spec Phase 3 filed or edited in the repository, tracked or not. Pass the acceptance criteria from Phase 3 as the spec.

**Loading the skill is not running it.** The Skill tool returns `code-review`'s instructions, not a review; the review is the work you do next, following them through to their Output block. Phase 5 has not reviewed anything until that block exists in the conversation: the header line naming what was read (`HEAD` plus the dirty tree) and the files covered, the Defects, Standards, and Spec sections, Coverage, and a Verdict. A `git diff` followed by moving on is the failure this paragraph exists to name.

**Run the Defects axis in a fresh agent, whatever the diff's size.** `code-review` fans out only for a large diff, but this one was written in the context now reviewing it, and that context reads its own intent into every hunk. Dispatch the `reviewer` agent this payload ships, scoped to the Defects axis, with the review scope as commands — `git status --short` and the diff — and the Phase 3 acceptance criteria; none of the reasoning that produced the code (`fan-out`'s *Hand over the evidence, never your conclusion*). Where the host has no `reviewer`, use any read-only fresh agent and paste `code-review`'s *Defects axis* section whole, so it works the same checklist rather than its own idea of one. Fold its findings into the Defects section yourself, verified like any agent's claim. Standards and Spec can stay in this context: both measure the code against documents, not against what you meant. When the slice also owes a `find-bugs` hunt (below), it is fresh-context work for the same reason — dispatch the `bug-hunter` agent over the same scope in the same response, so the two run in parallel; without one, add the hunt to the fresh agent's brief and have it report in `find-bugs`'s shape.

**`find-bugs` runs inside the review, not after it.** On your own change `code-review`'s Defects axis makes `find-bugs` the default wherever the change touches concurrency, retries, money, auth, or tenancy; this workflow adds untrusted input and file paths to that list. Run its hunt there — in the `bug-hunter` agent, or the fresh Defects agent, above — with the same scope — no argument for uncommitted work, the branch point when the review was given one — fold its findings into the Defects section and its "Could not verify" items into Coverage, and only then write the Verdict. Loading `find-bugs` does not end `code-review`'s workflow — return to it and finish the report. A slice on one of those surfaces whose report carries neither `find-bugs` findings nor its "No significant issues found." line skipped the pass.

`code-review` returns findings and a per-axis verdict; **it does not edit code.** Applying the fixes is yours, and the verdict is not the bar for them. The verdict is a merge gate: it asks whether a merge should wait, and Medium and Low Defects, judgment-call Standards findings, and nits don't hold one up. This phase asks a different question — what is worth fixing while the code is uncommitted, still in your context, and as cheap to change as it will ever be. Work every finding:

- **Blocking — fix it.** A Critical or High Defect, a firm Standards breach, a missing or wrong Spec requirement. Fix it, or state plainly why it is a false positive. A Spec finding means the code and the acceptance criteria disagree; decide which one is wrong before touching either, and changing a criterion is the user's call.
- **Medium and Low Defects — fix them.** Each is a real bug on a narrower path. That no acceptance criterion named its edge case is why the review had to find it, not a reason to leave it. Leave one only when it is a false positive or its fix reaches into code the slice merely sits beside. If the fixes push the diff past the budget, make [LEANNESS.md](LEANNESS.md#when-it-runs-over)'s three-way call; the budget is advisory, and it never outranks a known bug.
- **Everything else non-blocking — fix it when it is worth fixing, which is the default.** A judgment-call Standards finding (a divergence from a named sibling, a possible smell), a nit, scope creep nobody asked for or declined (deletion, unless the user adds it to the criteria). It is worth fixing when the fix stays inside code this slice wrote or changed and you can name what it buys: a sibling's convention matched, duplication removed, a name a reader would otherwise misread. Leave it only for a reason you can name: the fix reaches into code the slice merely sits beside; it adds a capability no criterion asked for, or pushes the diff past the budget; the sibling divergence is a deliberate improvement — say so, and why; the smell's cure would cost clarity (LEANNESS.md names that overshoot); or the finding is taste with nothing concrete behind it. "Non-blocking" describes the verdict; it is not a reason. `simplify-code` applies the readability, duplication, and convention ones against the green tests.
- **What no edit resolves — put it to the user before Phase 6.** A Long-term impact flag (a second reviewer, or an ADR), a "Missing standard" candidate, a Needs discussion verdict: each is the user's decision, not yours to absorb. Raise it, then carry it into the commit body and Phase 7's key decisions.

A finding left because its fix reaches past the slice is a follow-up: name it in Phase 7 rather than widening the diff, which is the out-of-scope churn the self-review in step 5 below removes.

Fix Defects test-first. A Defect fix changes behavior, so it starts the way Phase 4 does: a failing test that reproduces the finding — `code-review`'s probe, where it wrote one — then the fix. Then measure the diff against the budget again; a pass that fixes everything worth fixing can still grow it.

Then close out **Definition of Done** (AGENTS.md §4), because the fixes were written outside the red-green-refactor loop and are the least-tested lines in the diff:

1. Re-run the full test suite.
2. Run the project's linter, formatter, and type-checker — RuboCop, Credo, ESLint/Prettier, `tsc`, Dialyzer, whichever apply. A green suite alone is not Done.
3. **Offer a browser pass** when the slice touches a UI or user-visible behavior, and run it only if the user agrees — a round-trip through a running app is theirs to spend, so name the criteria you'd exercise and ask rather than opening a browser unasked. On a yes, drive it with whatever automation the machine has — a browser-driving CLI (such as `agent-browser`), or a browser over MCP (Chrome, Firefox, Safari) — through the happy path and the edge cases Phase 3 named, and keep a screenshot for Phase 7. On a no, or where the app can't be run here, name the criteria left resting on tests alone rather than letting a green suite imply them.
4. If a non-Defect fix turned out to change behavior — a Standards cleanup that was not a pure refactor — give it the same treatment: back it out, write the test, watch it fail, reapply.
5. Self-review the diff for debug output, secrets, and out-of-scope churn.

Summarize what changed: what the simplify pass changed, what the review fixed — blocking and non-blocking separately — anything it flagged and you deliberately left (with the named reason), and which checks you ran. If you could not run one here, say which and why rather than skipping it silently.

**Exit:** the simplify pass returned, kept inside the slice, and its result re-verified; `code-review`'s full report on screen, with its Verdict and the tree it read; every finding — blocking or not — fixed, shown to be a false positive, or left with a named reason; every escalation put to the user; every check green and named; and — for a UI slice — the browser pass run, declined, or ruled out.

## Phase 6: Commit the slice

**Goal:** land the finished, reviewed slice as a clean commit.

**Run `lore` before the commit.** A note, when the slice earns one, is part of the change, so it has to exist before `git-commit` reads the tree. Give the slice as the subject, described by what it delivers rather than by its ID or its spec's name. A list kept outside the repository means nothing to the teammates who read `lore/`, and even a list inside it keeps its IDs out of the note's filename and `name`, so a subject handed over as "S2" ends up in the slug as `-in-s2`. Let lore's deletion test decide. Most slices earn no note, and lore's one-line "nothing to record" is the expected answer, not a skipped step. What the gate looks for is what this run learned that the commit and PR won't hold. That might be a mechanism Phase 2 found in code nobody on this slice wrote, an approach Phase 3 or 4 tried and dropped, or a Phase 5 finding left alone for a reason that outlives this commit. A note in the repository's `lore/` goes to `git-commit` with the rest of the tree. One in `~/.agents/lore/` sits outside the tree and needs no commit.

**Invoke `git-commit`.** Everything in the working tree is *one coherent slice*, so expect a single atomic commit rather than a split — the logic, its schema change, the handler, the UI, and the tests all tell one story. The exception is anything genuinely independent that snuck in: an unrelated cleanup, a drive-by fix from the review, or a slice list or spec Phase 3 filed or edited inside the repository, which records the whole epic rather than this slice. Don't pre-split it yourself; `git-commit` makes that call.

Feed it the slice's "ships when" line so the message explains *why* the slice exists rather than only what changed, and pass along any risk, deliberate trade-off, or escalation Phase 5 flagged so it lands in the body.

`git-commit` stops at creating commits. It does not push and does not open a PR.

**Exit:** lore's gate answered, with a note at a named path or a stated reason there is none; the slice committed, working tree clean.

## Phase 7: Hand it back

**Goal:** close the loop and leave the user able to act.

Mark the todos complete and give a short summary:

- **Needs you** — first, one plain line naming what still waits on the user: a check that is red or was not run, a browser pass nobody ran, findings left and why, a question only they can answer. When nothing does, say "Needs you: nothing." The rest of the summary is detail behind this line.
- **What shipped** — the slice in one line the user could paste into a PR description.
- **Acceptance criteria** — confirm each is met and covered by a test.
- **Verification** — the checks you ran and their results; name anything you could not run here. For a UI slice, say where the browser pass landed: what you drove and what you saw, or that it was declined or unavailable and which criteria rest on tests alone.
- **The commit** — subject line and SHA, and the branch it's on; each preparatory commit's too, when Phase 4 made any.
- **Lore** — the note's path, or the one line saying the slice taught nothing the commit doesn't hold.
- **Key decisions** — anything notable from slicing, testing, or review, including findings deliberately left and the production-line count against the ~300 budget (restate the justification if it ran over).
- **Status** — the spec, slice list, or plan this built from moves to `done` when the slice ships. This workflow stops before the merge, so flip it once the slice lands — for an epic's shared list or index spec, only when the *last* slice does — and name the pending flip here if the merge is still open. When the slice lands, also tick its criteria `- [x]` in the slice list and add its `Landed:` line, and tick the governing spec's Acceptance Criteria in the spec; an index spec's are ticked with its last slice. Ticks carry no evidence under them; that is the pull request's. A check that needs a device, a real service, or a deployed environment stays open under the list's Release Gates rather than holding the slice back. A planning artifact left at `accepted` after its work shipped is the rot `lore` guards against.
- **Next steps** — the branch is unpushed with no PR open; say so. If this was one slice of a larger epic, name the slices still waiting and the slice list file that holds them, and that the clean path is to merge this one before cutting the next off the default branch. Where the next slice **depends** on this unmerged one, that is a stack rather than a fresh worktree — `git-worktree`'s *Choosing the base* makes the call and `gh-stack` manages the layers. Waiting slices that depend on nothing unshipped and share no files can instead be built in parallel, one `slice-builder` agent each, through `fan-out` — the route `slice`'s *Handing a slice off* describes. `pull-request` covers the title and description when the user is ready, and its SPLITTING.md covers the stack.

## Splitting the build across agents

**Goal:** build one slice whose parts are separate layers, one `implementer` per part working in parallel, and bring the results back into this slice's worktree as uncommitted work, so Phases 5 and 6 run exactly as they would for a slice built here.

Run this only for a split Phase 3 proposed and the user agreed. `fan-out` covers dispatch and isolation in general. What follows is the part specific to splitting one slice.

1. **Write one brief per part** in the task shape from `draft-plan`'s TEMPLATE.md: the goal, the acceptance criteria this part owns, the files and directories it may touch (step 6 checks its diff against them), and an Interfaces section carrying the contract from Phase 3. Every brief gets the same contract, word for word. If two briefs describe it differently, the agents will build to different contracts and both test suites will still pass. Name everything a part must not touch: the other parts' files, the shared files you kept, and the path of the "ships when" test, or give it its contract test where step 4 has none. Paste [LEANNESS.md](LEANNESS.md)'s *While you build* rules. Tell it to commit on its branch, and to report the red run of each test it wrote. Paste the criteria rather than pointing at the slice list, because Phase 3's writes are uncommitted and an agent's worktree won't contain them. The briefs are prompts, not a filed plan, so they need no cold read.
2. **Prepare one worktree per part** with `git-worktree`, following `fan-out`'s WORKTREES.md. Cut each from this slice's branch rather than the default branch, and name it for the slice branch plus the part (`<slice-branch>-backend`). You are already inside the slice's worktree. Where the sandbox forces WORKTREES.md's `EnterWorktree` route, `ExitWorktree` with `keep` before creating the first part's worktree. When the last part is set up, return with a `cd <slice-worktree-abs-path>` in its own call. Steps 4 to 6 run there.
3. **Dispatch every `implementer` in one response.** Name each agent after the last segment of its part branch (`proj-12-feat-guest-search-backend`), as `fan-out`'s *Dispatch concurrently* step describes. A bare `backend` collides with the next split's agent. Give it the brief, its worktree's absolute path, and its branch.
4. **Work only your own files while the agents run.** Start with the slice's outside-in "ships when" test, the one test that crosses the parts: write it now with `tdd` and watch it fail. Stop at red. The code that turns it green belongs to the parts. When no test in the repository can run the parts together, as with a backend and a native app, skip this test. Instead, put a contract test on each side of the boundary into that part's brief, so each side tests its half of the Interfaces section. Then the "ships when" behavior rests on those two tests plus a manual pass. Offer that pass across both parts at Phase 5's step 3, on a device or simulator where a browser can't reach the client, and name the gap in Phase 7. Then work on the shared files you kept. Never edit a file that belongs to a part, and don't draw conclusions from a part until its report arrives. Results come in as notifications, so end your turn to wait rather than polling.
5. **Read every report before bringing anything in.** Treat each Verification block as a claim to check, not proof. Each part's Questions and Deviations are yours to settle. Put a hard-to-reverse question to the user, and correct a part that strayed from the contract before you use its work. Before step 6, make any git writes a part handed back, following WORKTREES.md's *Make the git writes an agent handed back*: the rename first, then its commit. Do the same for work it left uncommitted without saying so. Otherwise step 6's range comes back empty, or names a branch that doesn't exist yet, and that part's work is silently left out.
6. **Bring each part in uncommitted**, one patch per part. Step 5 may have left you in a part's worktree, so `cd <slice-worktree-abs-path>` in its own call first. Applied from a part's worktree, the patch lands on that part's own tree and exits 0.

   First check the partition. **Every path the part changed must be on its brief's file list:**

   ```sh
   git diff --name-only <slice-branch>...<part-branch>
   ```

   A path outside the list means the partition wasn't clean. Don't count on `git apply` to catch it: a part's edit to a file that is already staged, by you or by an earlier part, applies cleanly with exit 0 when the hunks don't touch. Settle which side owns the file before going on.

   Then write the patch and apply it as two bare commands:

   ```sh
   git diff --binary <slice-branch>...<part-branch> > "$TMPDIR/<part-branch>.patch"
   git apply --3way "$TMPDIR/<part-branch>.patch"
   ```

   This stages the part's whole change, deletions included, beside your own uncommitted work. If `git apply` fails on `index.lock`, the sandbox keeps this worktree's git state read-only, which happens in a worktree this session didn't create. Hand the user the `git apply` line to run inside the worktree. Don't use `git merge`, because it commits and Phase 6 expects one atomic commit of the whole slice. Don't use `git cherry-pick --no-commit` either: when one of a part's commits conflicts, `--continue` refuses the dirty tree, and the part's later commits are silently left out.

   - **git refuses the patch** because the part would overwrite a file you changed and haven't staged, or an untracked one. Nothing from that part lands. Settle which side owns the file, then apply again.
   - **The patch applies with conflicts.** The rest of the part lands, and the conflicted files carry markers. Resolve them by hand, understanding what both sides intended, then `git add` them.
7. **Check the combined tree.** The "ships when" test you watched fail must now pass. Where step 4 had no such test, both contract tests must pass and describe the same contract. Then run every part's suite and the full suite yourself, rather than relying on the agents' reports. Rejoin Phase 4 at the locale step. The budget measures every part's lines together, because the slice is one diff. The parts' work is now staged and yours may not be, so from here on a bare `git diff` shows only half the slice. Read it with `git diff HEAD`, and give that to Phase 5's agents as the diff. When Phase 4 committed a preparatory move, use `git diff <branch point>` in both places instead, so the move is reviewed with the feature that fills it.

Once Phase 6 has committed, remove the part worktrees, following WORKTREES.md's *Cleanup*. The part branches were applied as patches, never merged, so `git branch -d` refuses them, and `git-worktree` keeps `-D` for when the user says to drop a branch. List them in Phase 7 with the `git branch -D` line and let the user decide. A branch still checked out in a worktree can't be deleted, so if the sandbox refuses `git worktree remove`, hand the user both commands together.

**Exit:** every part's report read, its questions settled, and its handed-back writes made; every part's changed paths inside its brief's list; every part applied uncommitted in this slice's worktree; the "ships when" test red before the parts landed and green after, or, where none could span the parts, a contract test on each side and the manual pass offered. Every criterion a part owned must have a test in the combined diff. That part's report must show the test's red run, and the test must pass when you run it. Every part's suite and the full suite must also be green when you run them yourself. That is what Phase 4's "red before it was green" means for criteria the parts built.
