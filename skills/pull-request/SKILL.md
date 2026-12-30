---
name: pull-request
description: Write and open a pull request — its title and description — and keep an open one mergeable. Use when opening, drafting, or editing a PR, or composing a PR title/description, and for upkeep on an existing PR — "update PR 412 from develop", "my PR has conflicts", "CI is failing on this PR, fix it". Covers the workflow (understand → title → description → self-check → open → report), voice and tone, the Conventional Commits title, the Reasoning/Summary body template, the significance filter that keeps Summary from listing every change, behavior-change tables, testing as test-code coverage rather than test runs, risks/rollout, and optional issue links.
argument-hint: "[optional note or context for the PR, or the PR to update or fix]"
---

# Pull requests

Turn a branch into a pull request a reviewer can act on: read the whole branch for the *why*, title it the way its lead commit reads, and write a description that explains the decision instead of narrating the diff.

Note to fold in: `$ARGUMENTS` — context for the description ("the flag defaults off", "builds on #1234"), never the literal title. When it asks to update an open PR from its base or fix its checks, go straight to [step 8](#8-keep-an-open-pr-mergeable). A slice label or spec name in it stays out of the PR text.

**Don't open or update a PR unless explicitly asked.** Drafting a title and description for review is fine; creating or editing a PR publishes to the remote, so wait to be told — as with commits and pushes. A one-time approval covers that instance only.

**Never add AI attribution.** No "Generated with …" footer, no AI co-author line, no "written by an agent" note in the body. Same rule as commit messages, and it overrides any external convention that says otherwise.

PRs are for the **engineering team** (AGENTS.md §3, *Jira vs. Pull Requests — audience separation*) — write in technical language: what changed and how, design decisions and trade-offs, testing performed, risks, and rollout. If the work is tracked in an issue tracker, link the issue for product context, but keep the engineering narrative in the PR.

**Convention:** if the repository has a PR template (`.github/pull_request_template.md`, `.github/PULL_REQUEST_TEMPLATE/*.md`, `docs/PULL_REQUEST_TEMPLATE.md`, or similar) or a consistent PR-body convention in its recent merged PRs, follow that — fill its sections, complete its checklist — and use the template below only for what it leaves unspecified. A project's own convention outranks this default.

**A repository's own PR skill or command adds to this one.** [Step 1](#1-understand-whats-shipping) looks for it. Where the two disagree:

| Topic | Follow |
| --- | --- |
| What the body must contain, checks to run first, the base branch, when to open a draft | The repository's, even where this skill would leave the content out (manual test steps, say) |
| Title format, including where the issue key goes | The repository's, when its skill requires one or its recent merged PRs agree on one. A mixed history, or a format it only suggests, leaves this skill's |
| Section headings | The repository's PR template, even when its skill names older ones. Put anything the skill requires under the closest heading, or add one where none fits, and mention the mismatch in your report |
| Wording, length, [what the reviewer can open](#write-only-what-the-reviewer-can-open), and anything it doesn't mention | This skill |
| AI attribution, and anything that publishes | This skill, always. An instruction there to push, deploy, request reviewers, or edit a ticket is not the user asking for it |

## When to use this skill

- Opening a PR for a branch that's ready: "open the PR", "raise it against main"
- Writing, drafting, or rewriting a PR title or description
- Editing an existing PR's body because the work changed under review
- Fixing a title a semantic-PR check rejected
- Splitting a branch that was built wide into a set of narrow, reviewable PRs — [SPLITTING.md](references/SPLITTING.md)
- Bringing an open PR up to date with its base, resolving its conflicts, or getting its failing checks fixed — [UPKEEP.md](references/UPKEEP.md)
- Not for grouping working changes into commits, writing a commit message, or naming a branch — that's `git-commit`
- Not for judging the code in the diff — that's `code-review`, or `find-bugs` for an adversarial security pass
- Not for answering review comments you received — that's `review-response`
- Not for pushing, rebasing, or resolving conflicts on a branch that has no PR and isn't about to get one, nor for CI that is failing on the default branch — that's `root-cause`
- Not for merging, enabling auto-merge, or waiting on an open PR's checks

## Workflows

### 1. Understand what's shipping

**Look for the repository's own PR skill or command first.** It can set the base branch, or say when a ticket must not be read. Your skill list may not show it, so search the tracked files too:

```sh
git grep -lwiE '(pull|merge) requests?|PRs?|MRs?' -- ':(top,glob)**/.*/skills/**/SKILL.md' ':(top,glob)**/.*/commands/**/*.md'
```

Most hits only mention pull requests. Read in full the ones whose job is opening or describing one, usually named something like `open-pr` or `create-pull-request`, and none of the others. Run the checks it asks for before you write the body, since a result may belong in it; one that deploys or publishes waits for the user's go-ahead. A check it says must stop the PR stops it: report what failed and don't open.

Then describe the whole branch, not just the last commit. Run `git fetch` first, as a call of its own, so the base you compare against isn't stale. Once it returns:

- `git status --short` — work the PR would leave out
- `git log origin/<base>..HEAD --oneline` — every commit the PR will contain
- `git diff origin/<base>...HEAD` — the full diff since the branch diverged from its base (three dots)
- The base is the repository's default branch unless its PR skill or the user says otherwise.

**A PR carries only what is committed.** When `git status` lists changes that belong to this work, name them and ask whether to commit them first; `git-commit` makes the commit once the user agrees. Then run the log and diff again, since the ones you have don't include it. Leave unrelated changes alone, and say they aren't in the PR. Don't open until that is settled: a PR missing half its change looks complete to everyone but its author.

Read the commits and diff for the *why*. A description explains a set of changes to a reviewer — you can't write it from the last commit alone. Check for a PR template while you're there, and read the linked issue if the branch or the user names one: the problem statement usually lives there, not in the code.

**Check for collisions before you open, when the branch is one of a set.** A slice cut as independent can still edit the same files as a sibling that's already open or freshly merged — independent *value* is not disjoint *files*. Compare what this branch changes against what's in flight:

- `git diff --name-only origin/<base>...HEAD` — the files this PR touches
- `gh pr list --state open --json number,headRefName,title` — then `gh pr view <n> --json files` for the siblings that plausibly overlap, not every open PR. A repo's open list is mostly unrelated work and dependency bumps; the ones worth a call are the other slices of this set, which the slice list or the branch-name prefix already names.

Overlap with an **unmerged** sibling is a merge conflict in waiting, even when neither PR depends on the other's behavior. Surface the choice rather than opening blind: **stack** this PR on the sibling's branch (`--base <sibling-branch>`, [SPLITTING.md](references/SPLITTING.md)), **serialize** — open as a draft, state the merge order in Risks & rollout, and merge the base in once the sibling lands — or go back to `slice` and **re-cut** so one slice owns the shared file. Overlap with an **already-merged** sibling that isn't in your base means the branch is stale: update it before opening, by rebasing if it was never pushed and by merging the base in if it was ([UPKEEP.md](references/UPKEEP.md#2-update-from-the-base)).

### 2. Write the title

Conventional Commits, same as a commit subject: `<type>[optional scope]: <description>`. The `git-commit` skill has the full convention — types, scope, breaking-change marker, and voice — and the PR title mirrors the commit subject. An automated PR's title is not exempt: squash-merge makes the PR title the commit subject, so a bot-authored title that carries the wrong type (a chore type on a vulnerability fix, for instance) is retitled before merge.

When the project tracks work in an issue tracker, append the key in square brackets — `<type>[optional scope]: <description> [ISSUE-KEY]` (e.g. `fix(onboarding): validate overlap instead of auto-setting end date [ABC-1234]`). Aim for ≤50 and never exceed the 72-character cap, measuring the `<type>[optional scope]: <description>` portion (a trailing `[ISSUE-KEY]` is exempt) so a PR and its lead commit correlate at a glance.

The title carries no roadmap, slice, or spec number: `feat(questionnaire): tell the member where they are`, not `feat(questionnaire): Q7 progression` or `docs: record R4.1 Q7 as merged`. Squash-merge makes it a commit subject, which `git-commit` already keeps free of them. The issue key in brackets is not such a number and stays.

### 3. Write the description

Follow [Description format](#description-format) for the structure and [Voice and tone](#voice-and-tone) for how it should read. Write it to a file under `$TMPDIR` and note the **full absolute path** — you'll pass that path to the host CLI in step 6. Using the resolved path rather than the `$TMPDIR` variable keeps the body out of shell quoting and sidesteps `$TMPDIR` resolving differently across shell invocations.

### 4. Self-check

Read [the drafting-skill pass](../sharpen-prose/SKILL.md#the-drafting-skill-pass) and apply it to the body file, for a new PR and a rewritten body alike. Then read the result once before showing or posting it:

- Title is Conventional Commits, ≤50 characters (72 hard cap), with the issue key if the project uses one.
- Every Summary bullet passes the filter — behavior, contract, or non-obvious decision — and the rest are cut.
- Testing describes test code and verification CI can't show, not a green suite.
- No section reads as a task log ("then I also…", "addressed feedback").
- The repo's own template sections and checkboxes are filled, and everything its own PR skill requires is there.
- No unmerged sibling PR edits the same files — or if one does, the merge order is in Risks & rollout and the PR is opened as a draft.
- Every criterion checked and every spec marked `done` is backed by the diff, not by the PR being finished.
- Every reference in the title and body points at something the reviewer can open — no roadmap, slice, or spec labels, no local paths, no "as discussed" ([Write only what the reviewer can open](#write-only-what-the-reviewer-can-open)).
- Nothing fabricated: no invented issue link, reviewer, label, screenshot, test you didn't write, or rationale nobody recorded.
- The whole body reads in under a minute.

### 5. Record what shipped on the spec and slice

When the branch implements a spec or a slice, settle their records before opening. Edit one kept in this repository, so the PR carries it. For one under `~/.agents/`, only list the pending edits in the report, since they take effect at once and the work hasn't merged. Skip the step when it implements neither.

- **Spec:** check each of its Acceptance Criteria the diff verifiably satisfies, and `metadata.status` goes from `accepted` to `done` once the diff delivers everything the spec asks for.
- **Slice:** check each acceptance criterion the diff verifiably satisfies. When every criterion is checked the slice is done at the merge. The list's own status waits for whoever records that merge.

Finding the files, what counts as met or verified, and where each edit lands: [SPEC-AND-SLICE.md](references/SPEC-AND-SLICE.md). These records are the author's bookkeeping: the PR text doesn't report them, so no slice id and no spec status.

### 6. Open or update the PR

Only after you've been asked to. Then:

- Run `git status --short` again. A spec or slice file step 5 edited inside the repository isn't in the PR until it's committed, so ask about that commit before pushing.
- Make sure you're on a feature branch, not the default branch, and push it (`git push -u origin <branch>`).
- Open against the base from step 1.
- Pass the body from a file to avoid shell-mangling — `gh pr create --title "…" --body-file <file> --base <base>` (or whatever host CLI the project uses).
- Open as a **draft** (`--draft`) when the work isn't ready for review — CI unverified, a dependency unmerged, or the user called it a draft.
- **Set no reviewers, labels, assignees, milestone, or project** unless the user named them. `--reviewer` puts a request in someone's inbox, which is the same publish action as opening the PR; CODEOWNERS already routes review on repos that use it.

**Updating an existing PR:** `gh pr edit <number> --body-file <file>` (and `--title`), same rules and same file-based body. The description always describes the branch as it will land, not the journey it took: when review changes the work, rewrite the affected bullets in place. Never append "Update:" or "Addressed review feedback" paragraphs — a body that accumulates its own review changelog is exactly the bloat the Summary budget exists to prevent.

### 7. Report what you did

Share the PR URL. Name any spec or slice you marked, or left alone and why ("spec still `accepted` — the retry path isn't in this PR", "slice S2 done, list still open", "edit to `docs/specs/…` is uncommitted"). If you made a judgment call worth knowing about ("opened as a draft — CI still running", "based on `develop`, not `main`", "dropped three Summary bullets the diff already covers"), say so in a sentence.

### 8. Keep an open PR mergeable

Two jobs, whenever they come up in the PR's life: **update it from its base**, and **fix its failing checks**. Follow [UPKEEP.md](references/UPKEEP.md) for both.

- **Asked for either one, start there.** Steps 1 to 7 don't run first.
- **Editing an existing PR, look before you finish.** Read its merge state and checks once. If it conflicts with its base or a check has failed, say which in the report and offer to fix it. Being a few commits behind isn't worth an offer.
- **Just opened one, don't.** Its checks have only started. Say they're running, and that you can fix what fails when they finish.
- **Never start either job unasked.** Both change the branch and end in a push.

## Description format

```markdown
## Reasoning

Why this change exists: the problem it solves, the risk/impact of the status quo, the chosen approach, and any rollout/gating considerations. Product context plus engineering rationale.

## Summary

- <Behavior change — why it matters>
- <Non-obvious decision — what it rules out>

## Testing

- <Test added or changed, and what it covers>

## Risks & rollout

Failure modes, feature-flag/gating, and migration or rollback steps.
```

**Testing and Risks & rollout are situational.** Include Testing whenever test code changed or something needed manual verification, and Risks & rollout for risky or behavior-changing PRs. Omit a section that would add nothing — an empty heading is worse than no heading.

**Link the issue if there is one.** When the project uses an issue tracker, add a link to the tracked issue the way the repo already does (typically a Markdown link at the end of the body). Omit it if the project doesn't track issues, and never invent one.

**When a spec or ticket already argues the problem, link it and move on — if the reviewer can open it.** A tracker issue or a spec committed to the repository qualifies: Reasoning is a sentence of context plus the link, because re-arguing the problem statement here forks it, and the fork is what goes stale. A spec that lives only under `~/.agents/` does not qualify, so state the part of it the reviewer needs in your own words. Either way Reasoning still carries what the spec can't: the approach you chose in the code and why, which the spec deliberately left open.

### Write only what the reviewer can open

The reviewer has the diff, the repository, the linked tracker issue, and other PRs by number. They don't have the spec, slice list, or plan you worked from when those live under `~/.agents/` or in a session, nor the conversation, a scratch branch, or any local path. A pointer to something they can't open is noise at best and reads as a gap in the PR at worst.

Keep out of the title and body:

- **Roadmap, slice, and spec labels** — "S1 of HDR-1246", "slice 2 of 5", "R4.1", "per the spec", or any item number from a PRD, spec, or plan (`P2`, `D3`, `Q1`, `U4`, `C1`, `T5`). They stay out even when the PR edits those documents: the diff shows them there, and the description says in words what moved. A product name that only looks like one (Cloudflare `R2`, Amazon `S3`) is not a label. A spec committed to the repository may be linked by path, but describe what it covers rather than calling it by its label ("the questionnaire progression spec", not "the S7 spec").
- **Siblings named by label** — "the earlier S1 branch", "the next slice". Link a sibling PR as `#1234` or by URL. For work with no PR yet, say what it will do ("prefill in the client is a follow-up") without ranking it in a list the reviewer never saw.
- **Local or unpublished references** — paths under `~/.agents/`, `$TMPDIR`, an unpushed branch, a file only in your working tree.
- **Conversation references** — "as discussed", "per the earlier approach".

State the substance instead: "S1 of HDR-1246" becomes what this PR delivers and what it deliberately leaves out. The issue key stays when the project tracks work there; the "S1 of" in front of it goes.

### Summary — the changes that matter, not all of them

Bullets, not prose. Each is `<what changed> — <why it matters>`, present tense: "Rejects…", "Moves…", "Drops…".

A change earns a bullet only when the diff alone would leave a reviewer guessing. Three kinds qualify:

- **Observable behavior** — what now works, fails, or responds differently for a user or a caller.
- **A contract** — API shape, serializer payload, DB schema, public interface, flag, or config that a consumer depends on.
- **A non-obvious decision** — why this approach and not the one a reviewer would expect. Name the alternative you rejected. When you tried it and it failed, say how ("a unique index rejected the backfill's duplicate rows"): the dead end answers the reviewer's first suggestion before they make it.

**Never invent the why.** A plausible rationale that is wrong is worse than none, because the reviewer approves on it. Take the reason from the session that wrote the code, the commit messages, the linked issue, or the author — and when none of them records it, ask, or leave the decision unexplained rather than reconstructing a reason from the code. A reason inferred from the code always agrees with the code.

Everything else is carried by the diff and stays out: file-by-file narration, renames and mechanical refactors, test and fixture edits (those belong in Testing), formatting, generated files, dependency bumps made in service of the above, and process notes ("added a changeset", "addressed review feedback"). The exception is a PR whose purpose is a dependency or security fix: there the bump is the change, so the Summary carries the advisory (ID, severity, how it reaches the project) and what the fix leaves open, following the vulnerability-fix body in the `git-commit` skill's [VULNERABILITY-FIXES.md](../git-commit/references/VULNERABILITY-FIXES.md).

**Budget: 2–4 bullets, 7 at the absolute most.** When there are more candidates than budget, rank by blast radius — observable behavior, then contracts, then decisions — and cut from the bottom. Cut bullets don't move somewhere else; the diff already has them. If a PR can't fit under 7 bullets without hiding something a reviewer needs, that's the PR being too big rather than the budget being wrong — say so, and offer to split it.

**The Summary is not a code walkthrough.** The code is the source of truth. Don't narrate it method by method and don't list the changed files back.

Too verbose — narrating the diff:

> - Adds a `no_overlapping_periods` custom validator to `app/models/onboarding_period.rb`, invoked via `validate :no_overlapping_periods`, which loads siblings with `where(shop_id: shop_id).where.not(id: id)` and compares with `Range#overlaps?`.
> - Removes the `before_validation :set_end_date` callback that assigned `end_date = next_period.start_date - 1.day`.
> - Renames `OnboardingPeriod#range` to `#active_range` and updates the four call sites.
> - Adds model spec coverage for the validator and updates the factory to stop setting `end_date`.
> - Bumps RuboCop to 1.68 and fixes the resulting offenses.

Better:

> - Overlapping onboarding periods are now rejected with a validation error instead of being silently reconciled — the old callback rewrote `end_date` behind the user's back, which is how shops ended up with periods they never entered.
> - Overlap is checked against siblings of the same shop only, so multi-shop accounts can still hold identical date ranges.

The rename, the factory change, and the RuboCop bump don't appear. The diff carries them.

**Behavior changes go in a table.** When behavior changes across more than one condition, a table beats bullets — put it directly under them:

| Condition | Before | After |
| --- | --- | --- |
| New period overlaps an existing one | `end_date` silently rewritten | Rejected with a validation error |
| No overlap | Saved as entered | Unchanged |

**Show UI changes.** For visible UI change, attach a before/after screenshot or a short recording — one image settles what a paragraph argues about. Only include what you actually captured, and upload it with the PR ([Gotchas](#gotchas)).

### Testing — test code, not test runs

What test code was added or changed, and what it pins down. Reviewers read this to judge coverage, not to learn that the suite is green.

Include:

- new tests or cases, and the behavior each one covers
- existing tests that changed, and why the assertion moved — an assertion changing *is* a behavior change, so justify it here
- verification CI can't reproduce, with its outcome: a UI flow exercised in the app, a migration run against a prod-like dataset, a manual repro of the original bug
- a required check you couldn't run in this environment, and why — that's the one fact about a test run worth writing down
- a performance claim — a speedup, a fixed regression — as one before→after number with its run count, range, and what limits it. Vet the number against `root-cause`'s measuring checklist (`~/.agents/skills/root-cause/references/MEASURING.md`) before it goes in; a number that fails it is reported as inconclusive, not rounded into a claim

Do not include:

- that the tests pass, or how many ran (CI reports this)
- the commands you ran
- a coverage claim you didn't verify

Running the suite, lint, and type-checks before opening is still required (AGENTS.md §4, *Definition of Done*). This section covers what a reviewer can't get from CI, not the fact that you did your job.

### Risks & rollout

Failure modes, the flag gating the change and its default, migration and rollback steps. State cross-PR dependencies plainly here too — a PR that must land after another, whether because it builds on that PR's behavior or because the two edit the same files and would otherwise conflict, or one that needs a config value set in production before it's enabled. For a vulnerability fix, name every advisory left open and say whether the audit gate still fails after the change.

## Voice and tone

An engineer briefing a teammate, not a language model: no hype adjectives, no throat-clearing ("This PR aims to"), no narrating the diff back, varied sentence length, and body prose as ordinary paragraphs with no hard-wrapped lines. AGENTS.md §8 (*Writing for a human reader*) is the full standard and applies to every artifact, not just this one. The pass in [step 4](#4-self-check) is what holds the body to it.

What's specific to a PR body is the reader's position: they have the diff and don't have your reasoning. Write the half they can't get from the code.

## Gotchas

- **Three dots against a freshly fetched base.** `git diff main..HEAD` compares two tips, so a stale local base drags other people's commits into your diff and a moved base hides some of yours. `git fetch`, then `git diff origin/<base>...HEAD`.

- **`Closes #123` is a side effect, not a decoration.** Closing keywords in the body close that issue when the PR merges — use them only when the PR genuinely resolves it, and a plain link otherwise. In the same way, `@name` notifies a person and a bare `#123` links whatever issue holds that number.

- **Editing a PR body notifies nobody.** GitHub raises no event for a description edit, so a reviewer who read the old one never learns it changed. When review reshapes the work, rewrite the body *and* say so in a thread reply (`review-response` covers the reply).

- **A screenshot is uploaded with the PR, not before it.** Add `--attach '<absolute path>#<alt text>'` to the approved `gh pr create` or `gh pr edit`, once per file. A Markdown image in the body that names the same path is pointed at the upload; otherwise it lands at the end. `gh-cli`'s [ATTACHMENTS.md](../gh-cli/references/ATTACHMENTS.md) has the limits. Uploads don't work on GitHub Enterprise Server or without write access: there, say where the file is and ask the user to attach it. Never write a body that points at an image nobody uploaded.

- **`--fill` throws the template away.** It builds the body out of commit messages, which is neither the repo's template nor anything the significance filter touched. Always write the body yourself and pass `--body-file`.

- **Pass the full absolute path to `--body-file`** — `$TMPDIR` resolves differently across shell invocations (the file lives at `/tmp/claude-501/` but the variable may expand to `/var/folders/…/T/`), so a `$TMPDIR` reference in the `gh` command won't find the file. Write to `$TMPDIR`, then use the resolved path in `gh pr create --body-file` and `gh pr edit --body-file`.

- **Run `git push` and `gh` as bare, top-level commands.** A sandbox that lets these network commands through recognizes them by their leading words (`git push …`, `gh …`), so wrapping one — `cd <dir> && git push`, `git -C <dir> push`, `git -c credential.helper=… push`, or piping its output — can break that match and silently drop the command *back inside* the sandbox, where its credentials (`~/.config/gh`, keys under `~/.ssh`) are unreadable. The failure then reads as an auth error (`403`, `could not read Username`) or `operation not permitted`, never as a sandbox message — so it looks like a permission problem when it isn't. To push from a worktree, set the directory in its own step (`cd <worktree>` alone, then a bare `git push`), and never fix an auth failure by injecting a credential helper inline — that wrapper is what caused it.

- **`gh pr edit --body-file` replaces the whole body**, it never appends. If you mean to keep part of what's there, read the current body first (`gh pr view --json body`).

- **`gh pr create` from a fork targets the upstream's default branch**, not your own repository's. Pass `--repo` and `--base` explicitly when the remote is a fork.

- **A draft is the quiet state, and readiness is the notification.** Opening a draft requests no review; marking it ready (`gh pr ready <number>`) pings every CODEOWNERS reviewer. Don't flip it to tick a checklist — that's the same publish action as opening one.

- **Your working vocabulary isn't the reviewer's.** Slice ids and plan task numbers slip into prose because you've been reading them all session. Before posting, scan the body for `slice`, item numbers (`S1`, `D3`, `P2`, `T4`, and the rest of that shape), `spec`, `plan`, `~/`, "earlier", and "later" (judgment applies: "specific" is fine), and replace each real hit with what it stands for.

- **Marking a spec or criterion done is a claim about the diff.** Check a criterion only when a test or a verification you can name shows it, and mark the spec `done` only when every story and decision in it is delivered. A partial PR leaves both open; an overstated `done` is how a list later hides work nobody did.

- **The 72-character cap measures the Conventional Commits portion.** A trailing `[ISSUE-KEY]` is exempt, so don't compress a clear description to make room for the key.

- **A body that won't fit the bullet budget is a PR that's too big.** Widening the budget hides the problem; say the PR should be split and show the split ([SPLITTING.md](references/SPLITTING.md)). The diff says the same thing earlier: much past ~300 lines of production code — the same budget `feature-dev` carries per slice — and the split is worth proposing before you write the body at all.

## Troubleshooting

| Issue | Solution |
| --- | --- |
| You're about to use the GitHub CLI and want to avoid sandbox failures | Use the `gh-cli` skill first. It covers command shapes, structured output, and the keychain workaround that keep the CLI from tripping the sandbox. |
| `gh` is missing or `gh auth status` fails | Say what's missing and hand over the title plus the body file so the user can open it themselves. Don't silently fall back to a browser flow. |
| A PR already exists for this branch | `gh pr view --json number,url,body` — edit that one rather than opening a second. |
| `gh pr create` reports no upstream, or offers to push | Push first: `git push -u origin <branch>`. Pushing is a publish step, so it needs the same explicit go-ahead. |
| `git push` or `gh` fails with `operation not permitted` on a credential file | It ran inside the sandbox because it was wrapped (`git -c …`, `git -C …`, `cd … &&`, a pipe). Re-run it as a bare top-level command so the sandbox lets it reach `~/.config/gh` / `~/.ssh`. |
| `git push` returns `403` / "Write access to repository not granted" | Check who's authenticated and whether they can push: `gh auth status`. A wrapped push can 403 by falling back to the wrong stored credential, so rule that out by pushing bare first. If the account genuinely lacks write, push to your fork and open with `--repo`/`--head` — don't mask it with an inline credential helper. |
| You're asked to open a PR from the default branch | Stop. There's nothing to open from it — the work needs a branch first (`git-commit` has the naming convention), and moving it is the user's call. |
| The repo has several templates under `.github/PULL_REQUEST_TEMPLATE/` | Pick the one matching the kind of change and say which you used. If none fits, use the format here and say that. |
| The diff contains commits you didn't write | Stale base. `git fetch`, then three-dot against `origin/<base>`. |
| The branch carries two unrelated changes | It's two PRs. Show the proposed split before opening anything — [SPLITTING.md](references/SPLITTING.md). |
| The PRs already exist because `gh stack submit` opened them | Their titles and bodies are auto-generated — treat them as unwritten. Run each through steps 1–4 against its own diff and replace the text with `gh pr edit`, bottom of the stack first ([SPLITTING.md](references/SPLITTING.md)). |
| A required check couldn't run in this environment | Name it and why in Testing. Never let the body imply a green run you didn't get. |
| Review changed the work after the PR was opened | Rewrite the affected bullets in place, drop the ones that no longer apply, and tell the reviewer in a reply — body edits raise no notification. |

## References

- [SPLITTING.md](references/SPLITTING.md) — turning one wide branch into a set of narrow PRs: deciding the set, cutting each off the default branch, when to stack and how to keep a stack landable, and sequencing cleanup last. Read it when the work in hand is more than one PR; the workflow above covers a single PR.
- [SPEC-AND-SLICE.md](references/SPEC-AND-SLICE.md) — locating the spec and slice list a branch implements, when a spec is met and a criterion verified, and where the status edit lands. Read it when step 5 applies.
- [UPKEEP.md](references/UPKEEP.md) — updating an open PR from its base, resolving the conflicts, deciding whether a failing check is this PR's fault, and fixing it. Read it when step 8 applies.

## Attribution

- [Build Wide, Ship Narrow (Adapt)](https://adapt.com/blog/build-wide-ship-narrow)
- [thoughtbot/the-process](https://github.com/thoughtbot/the-process/tree/main/skills/diff-explainer) - diff-explainer, MIT
