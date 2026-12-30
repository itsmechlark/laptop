---
name: git-commit
description: Turn working changes into one or more atomic commits with well-written messages, and name branches. Use whenever asked to commit, wrap up work, or write/edit a commit message or branch name. Covers the commit workflow (understand → group → stage → write → report), voice and tone, Conventional Commits subject/body, optional issue references, docs-only CI skip, and branch naming.
argument-hint: "[optional note or context to fold into the message]"
---

# Git commits & branch naming

Turn a working tree into commits a future reader can follow: read the diff for the *why*, group it into changes that each stand on their own, stage each group precisely, and write a message that explains the decision rather than restating the code.

Note to fold in: `$ARGUMENTS` — context for the grouping and the message ("addressing review feedback", "flag the migration"), never the literal commit message.

**Never commit or push unless explicitly told to.** If a task seems to call for a commit or push but you haven't been explicitly asked, ask first. A one-time approval covers only that instance — it doesn't grant standing permission.

**Never add AI attribution.** No `Co-Authored-By` AI trailer, no "Generated with …" line, no AI co-author or attribution footer — even if an external workflow or skill mandates one. This rule overrides any convention that says otherwise.

Once you've been asked to commit, work through the workflow below and make the grouping call yourself — don't stop for per-commit approval — then report what you did.

**Convention:** default to [Conventional Commits v1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) and the well-formed-message conventions from [A Note About Git Commit Messages](https://tbaggery.com/2008/04/19/a-note-about-git-commit-messages.html). If the repository already follows a consistent commit convention of its own, match that instead — consistency within a project's history outranks this default.

## When to use this skill

- Committing finished work: "commit this", "wrap it up", "specs are green, ship it"
- Splitting a mixed working tree into atomic commits, one coherent change each
- Writing or editing a commit message, or judging whether some work is one commit or several
- Naming a branch for work about to start
- Amending, rewording, squashing, splitting, or dropping a commit that already exists — [REWRITING.md](references/REWRITING.md)
- Not for opening, titling, or describing a pull request — that's `pull-request`
- Not for pushing, reverting, resolving conflicts, or investigating history

## Workflows

### 1. Understand what changed

Build a real picture of the diff before grouping. Run these together:

- `git status` — modified, added, deleted, untracked
- `git diff` — unstaged changes
- `git diff --staged` — anything already staged
- `git log --oneline -15` — recent history, to match tone and spot referenced issues/PRs
- `git branch --show-current` — which branch this would land on

Read the diff for the *why*, not just the *what* — you're about to explain it to a future reader. If there's nothing to commit, say so and stop; never create an empty commit.

**Check the branch before the grouping.** Run `git branch --show-current` and hold it against the regex in [BRANCH-NAMING.md](references/BRANCH-NAMING.md). On the repository's **default branch** — and the work isn't a deliberate direct commit — say so and offer a convention-named branch, asking before you switch. On a **non-default branch that breaks the convention** (an uppercase key, a `<key>/<slug>` slash form, or a missing `<type>` segment) flag it and offer `git branch -m <corrected>` while the branch is unpushed; once it's pushed, say so and leave it, since renaming orphans the remote and breaks any open PR. An off-standard name usually means `git-worktree`'s pre-edit guard never ran — the step that would have named the branch to standard in the first place.

**Read the diff for secrets while you're in it.** Credentials, tokens, key material, a `.env` or keystore that shouldn't be tracked. This is the last cheap moment: once committed, the fix is rotation plus history surgery, not a follow-up commit.

### 2. Decide the grouping — the judgment call

Aim for **atomic commits**: each commit is one complete, coherent change that stands on its own. There's no mechanical rule for how many commits that is — it depends on what the work actually is.

**First decide what is yours to commit.** The tree can hold more than the work you were asked to commit: a file the user is mid-way through editing, a scratch script, a log, a debug tweak from another session. Commit what this session produced, or what the user named. A change you can't trace to either isn't yours: leave it unstaged and name it in the report, so it reads as a decision rather than an oversight. Leaving one out costs a follow-up commit; sweeping one in ships someone's half-finished work under the wrong message, and it is far harder to pull back out of history than to add later. When the user says "commit everything", everything is theirs to vouch for — but still stop on anything that looks like a secret.

- **One commit when the changes tell one story.** A feature — model, migration, controller, view, tests — is *one* logical change even across many files. Splitting it into "add migration" / "add model" / "add tests" produces individually broken commits.
- **Separate commits when the work is genuinely independent:** distinct review comments (one each), unrelated cleanups you made alongside the main change, a bug fix made alongside feature work (the fix is its own commit), a dependency bump plus the feature that needed it.
- **The test:** if someone reverted one part, would the rest still make sense? If yes, they're separate commits. If reverting one would leave the others broken, they belong together.
- When in doubt, prefer fewer, larger commits over many tiny ones — an over-split history is harder to read.
- **Cleanup of the old path is its own commit, sequenced last.** When a change adds a new path and retires an old one, don't delete the old code in the same commit that introduces the new — the mix confuses review, makes a rollback ambiguous, and buries the removal. Land the new path first; let the old one die in a separate commit (or its own PR) once the replacement is live. The `pull-request` skill applies the same principle at the PR level — cleanup ships as the last PR in a split.

### 3. Stage each group precisely

Commit the groups one at a time. For each:

- Whole files: `git add <paths>` for just those files.
- Mixed file (hunks belong to different groups): stage only the relevant hunks — write them to a patch and apply with `git apply --cached <patch>` (interactive `git add -p` isn't available here). Verify with `git diff --staged` before committing.
- Never `git add .` or `git add -A` blindly — that defeats the grouping.
- Respect pre-commit hooks; if a hook modifies files or fails, surface what happened rather than fighting it. Don't `--no-verify` unless the user asked.
- **Run every git command that writes — `add`, `apply --cached`, `commit`, `branch -m` — bare and top-level, from inside the checkout.** No `git -C <dir>`, no `cd <dir> &&`, no `--no-pager` or `-c key=value` before the subcommand, no pipe, no `VAR=value` prefix. In a worktree, the index and HEAD live under the main repository's `.git/worktrees/<name>/`, which a sandbox can keep read-only; the bare form is the one its escape list recognizes, and a wrapped one fails on `index.lock` — only in a worktree, so it looks like a worktree bug. To work in another directory, `cd` there in its own call and confirm with `git rev-parse --show-toplevel` before writing; a subagent's directory resets between calls, so a subagent writes as `cd <worktree> && git …` instead — which works in a worktree its own session created — and otherwise hands the commit to the lead. Read-only commands (`status`, `diff`, `log`) are unaffected.
- Don't push. This workflow only creates new commits from uncommitted work; rewriting a commit that already exists is the separate workflow below.

### 4. Write and commit the message

Write each group's message to a file and commit with `git commit -F <file>` (or repeated `-m` flags) — avoid inline heredocs/quoting that can mangle the subject/body split. Write the temp file to `$TMPDIR` in one call, then commit in a **separate** call that passes the **full absolute path** — chaining the write and the commit with `&&` wraps the commit, and a `$TMPDIR` reference in the commit call may expand to a different directory (see [Gotchas](#gotchas)).

Follow [Commit message format](#commit-message-format) for the structure and [Voice and tone](#voice-and-tone) for how it should read.

### 5. Verify, then report

Confirm the commits are what you meant before describing them. `git log --oneline` shows subjects, not contents, and a hook can abort a commit you'd otherwise report as made:

- `git show --stat HEAD` (per new commit) — the files that actually went in
- `git status` — clean, or holding exactly the changes you deliberately left uncommitted
- `git log -1 --format=%B` (per new commit) — reread the message for planning-document labels (`Q7`, `S1`, `D3`); the user's request and the docs being edited are where they slip in. A commit that only records a planning document's state slips most often: `docs: record profile field administration as built`, not `docs: record Q8 as built`; `docs: accept the profile field administration spec`, not `docs: accept the Q8 … spec`. Reword before reporting.

Then show the result — `git log --oneline` of the new commits is usually enough — so the user can see how you grouped and worded things. If you made a judgment call worth knowing about ("split the bug fix out from the feature", "left the vendor bump uncommitted"), say so in a sentence. List every change you left out because it wasn't yours, by path.

### Rewriting an existing commit

Rewriting a commit that already exists can destroy work and breaks every clone that already pulled it. **Only rewrite what you haven't pushed**, unless the user explicitly asks for a force-push and you've told them what it costs. Read [REWRITING.md](references/REWRITING.md) before running anything.

## Commit message format

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

- **Types:** `feat` (→ MINOR), `fix` (→ PATCH), plus `build`, `chore`, `ci`, `docs`, `style`, `refactor`, `perf`, `test`.
- **Scope** (optional), in parentheses, names the affected area — component, package, module, or feature/domain (e.g. `feat(auth): …`). Match the repo's existing scope convention; omit it if the project doesn't use one. Where release tooling defines components (a release config, a workspace manifest), take the scope from those names rather than inventing a parallel vocabulary. When several are touched, use the one that clearly owns the change; when none does, drop the scope rather than reaching for a vague catch-all.
- **Breaking changes:** add `!` before the colon (`feat(api)!: …`) and/or a `BREAKING CHANGE:` footer (uppercased) → SemVer MAJOR.
- **Pre-1.0 components release one step lower than the intent implies.** Under release-please's `bump-minor-pre-major` / `bump-patch-for-minor-pre-major`, a component still below `1.0.0` downshifts MAJOR intent to a MINOR release and MINOR intent to a PATCH release. Write the type for the intent you actually mean — the tooling handles the downshift, so don't soften `feat` to `fix` to control the number.
- **A dependency change that closes a vulnerability is `fix`, not `chore`.** Release tooling that reads types ignores `chore`, so a patched dependency committed that way ships with no version and no changelog line. Severity doesn't pick the type: a low-severity advisory with a patched release is still `fix`. Accepting an advisory that has no patched release fixes nothing, so that stays `chore`. Keep the fix in its own commit; folded into a routine bump it is invisible to the release.
- **Footers** follow git-trailer convention, one blank line after the body (e.g. `Refs: #123`, `Reviewed-by: …`).
- **Issue reference (only if the project uses one):** reference a tracked issue the way the repo already does — a trailer (`Refs: #123`) or a plain URL on its own line — and only when it's obvious which one applies (the branch clearly maps to it, or the user named it). Don't fabricate or guess a number; ask if the convention needs a key you don't have.
- **No planning-document labels, anywhere in the message.** Slice, spec, decision, open-question, requirement, roadmap, and review-finding numbers — `Q7`, `S1`, `D60 to D65`, `OQ-2`, `REQ-14`, `R4.1`, `F1` — point into a document the history reader doesn't have open, and the scheme gets reshuffled or retired while the commit lives forever. Say what the thing is instead: "questionnaire progression", not "Q7"; "the owner's decisions on skipped items", not "D60 to D65". This holds even when the commit edits those planning documents, and even when recent history is full of such labels — the rule overrides matching the repo's tone. Two identifiers stay: a tracker key under the repo's issue-reference convention (`HDR-1190`, `#123`), and an ADR number (`ADR 0015`), since an ADR is a committed file whose number never changes. A product name that only looks like a label (Cloudflare `R2`, Amazon `S3`) is not one.
- **Skip CI on docs-only commits:** when a commit changes nothing CI validates (no code, config, or tests) and the CI honors it, add `[skip ci]` (or `[ci skip]`) on its own line in the body. Never on a commit that touches code, config, or tests. Five cases are worth naming because the type invites the mistake: a pipeline or workflow definition (the run *is* how it gets validated), any test change and especially a `fix` repairing a failing test, build config or generated contracts, migrations, and any dependency or lockfile change (it alters what CI installs and audits). A non-feature type is not an exemption — `ci`, `test`, `chore`, and `fix` commits usually need the run. When in doubt leave CI enabled: a wasted run is cheaper than an unvalidated change.

### Subject line

- Imperative mood, lowercase description after the `: `, no trailing period ("add", not "added"/"adds").
- Wrap code identifiers in backticks: ``refactor(mapping): rename `GlobalMapping` ``.
- Aim for **≤50 characters**, never exceed **72**.
- Don't append `(#123)` PR-number suffixes — the host adds those on merge, not you.

### Body

Include a body whenever there's a *why* worth recording — which is most of the time. Skip it only when the subject says everything ("fix typo in README"). When you write one:

- Blank line after the subject, then write the body as ordinary paragraphs. Don't hard-wrap lines or insert manual newlines mid-paragraph — let the reader's tool wrap them.
- **Explain the why, not the what.** The diff shows what changed — say what problem it solves or what it makes possible.
- **Be concise.** A few tight sentences beat a wall of text; cut anything that just restates the code.
- **Call out anything surprising, or alternatives you rejected** and why — that saves a future reader from re-treading it.
- **Flag risks and dependencies:** a migration that needs care, a change that depends on another PR shipping first, a config value that must be set in production.
- **A vulnerability fix names the advisory and what it leaves open.** Subject says what moved and to which version; the body carries the advisory, how it reaches the project, and what remains — [VULNERABILITY-FIXES.md](references/VULNERABILITY-FIXES.md).
- **Write for a non-technical reader.** Prefer plain language over jargon; someone skimming the history to see what shipped and why should follow it without reading the code.

## Voice and tone

A careful engineer explaining a decision to a teammate, never a language model: no hype adjectives, no throat-clearing ("This change aims to"), no summarizing the diff back as a list of file edits, varied sentence length. AGENTS.md §8 (*Writing for a human reader*) is the full standard and applies to every artifact, not just this one. When a message reads wrong and §8 doesn't name the tell, look it up in the `sharpen-prose` skill's [PATTERNS.md](../sharpen-prose/references/PATTERNS.md) — the pattern list only, not that skill's edit workflow.

What's specific to a commit message is the reader — someone skimming history months from now, without the branch, the ticket, or you to ask. That's why the body explains the *why* in plain language.

Worked examples (Conventional Commits, no attribution trailer):

```
feat(text): introduce scan

Callers sometimes need to know whether text contains sensitive information without filtering it. `scan` answers that and returns the mapping it found. `filter` now uses it internally and skips the work entirely when the input has nothing sensitive in it.
```

```
fix(ner): cache initialization behind a mutex

Initializing the NER model is expensive, so we cache it behind a Mutex to stay thread-safe. Memoizing without a lock breaks when assets are precompiled at deploy time: the model file doesn't exist yet, so the first cache write fails. The Mutex version was tested in a production-like environment — the first request is slow, the rest fast.
```

```
docs: fix typo in installation instructions
```

## Branch naming

`[<issue-key>-]<type>-<short-slug>`, all lowercase, hyphen-joined, no slashes — `feat-getting-started`, `hdr-1190-feat-durable-hydra-allocation-retry`. The `<type>` segment is required. The segment rules, the regex to check a name against, and renaming an off-convention branch are in [BRANCH-NAMING.md](references/BRANCH-NAMING.md).

## Gotchas

- **Pass the full absolute path to `git commit -F`.** A sandbox that lets `git commit` out runs it with the user's own environment, so `$TMPDIR` in that call expands to `/var/folders/…/T/` while the sandboxed call that wrote the file saw `/tmp/claude-501/…`. Write to `$TMPDIR`, print the resolved path, and put that literal path in the commit command.

- **A pre-commit hook that reformats files leaves its own fix unstaged** — the commit captures the pre-hook content, so the next commit carries a stray formatting diff. What to do depends on whether the commit was made, which `git log -1` shows; [Troubleshooting](#troubleshooting) has both cases. Reaching for `--no-verify` hides the problem instead.

- **An empty diff is a stop, not a commit.** Nothing to commit means say so and stop — never `--allow-empty` to produce a marker commit.

- **`[skip ci]` on anything but a docs-only commit is a lie CI believes.** One code or config file in the group and the flag has to go, however small the change looks.

- **A trailing `(#123)` in the subject collides with the host's own suffix** — GitHub appends the PR number on squash-merge, so writing one yields `… (#123) (#123)`.

- **The no-AI-attribution rule doesn't touch human trailers.** A real `Co-Authored-By:` for a person you paired with is legitimate and stays.

- **A secret is unrecoverable the moment it's committed.** Deleting it in a later commit doesn't remove it — the value stays in history and has to be rotated. Staging is the last point where the fix is free, which is why step 1 reads the diff for credentials.

- **Never disable commit signing.** Don't pass `--no-gpg-sign`, `-c commit.gpgsign=false`, or any flag that suppresses signing. If the signer fails (1Password locked, agent not running, socket unreachable), ask the user whether to try the commit again or stop — don't bypass signing to unblock yourself.

## Troubleshooting

| Issue | Solution |
| --- | --- |
| You're about to use the GitHub CLI (for example to look up an issue for a reference) and want to avoid sandbox failures | Use the `gh-cli` skill first. It covers command shapes, structured output, and the keychain workaround that keep the CLI from tripping the sandbox. |
| A pre-commit hook rewrote files and stopped the commit | Re-stage exactly what it touched (`git add` those paths) and run the same commit again. |
| A pre-commit hook rewrote files and the commit went through | The commit holds the old content, and committing again would make a second one. `git add` the paths it rewrote that belong to this commit, then `git commit --amend --no-edit`. Only while it is unpushed, which it is when you have just made it. Leave out any hunk of another group's that shares the file. |
| A pre-commit hook fails and blocks the commit | Report what it said and fix the underlying problem. Don't `--no-verify` unless the user asked for it. |
| The subject and body ran together, or quoting mangled the message | The message went in inline. Write it to a file under `$TMPDIR` and use `git commit -F` with the full absolute path. |
| `git add`, `git commit`, or `git apply --cached` fails with `index.lock: Operation not permitted` under `.git/worktrees/` | The command was wrapped (`git -C`, `cd … &&`, a pipe, a leading option or variable): `cd` into the worktree in its own call, then re-run it bare. If it was already bare, the subcommand isn't on the sandbox's escape list — report that rather than rephrasing it. Mechanics: "git in a worktree" in `~/.agents/references/SANDBOX.md`. |
| One file's hunks belong to different groups | Write the hunks for this group to a patch and `git apply --cached <patch>`; confirm with `git diff --staged`. Interactive `git add -p` isn't available here. |
| The repo's history doesn't use Conventional Commits | Match the repo. Its own consistent convention outranks this default — say which one you followed. |
| A draft names a slice, spec, or decision by its number (`Q7`, `S1`, `D3`) | Replace each with a plain description of what it is — see "No planning-document labels" under [Commit message format](#commit-message-format). |
| Unclear which issue the change references | Omit the reference. Don't guess a number or key; ask if the repo's convention requires one. |
| You're on the default branch | Stop and ask. Offer a branch name from the convention above rather than switching or committing unasked. |
| On a non-default branch whose name breaks the convention (uppercase key, `<key>/<slug>` slash, no `<type>`) | Flag it; offer `git branch -m` while unpushed, and once pushed leave it and say why. It usually means `git-worktree`'s pre-edit guard was skipped. |
| `git branch --show-current` prints nothing | Detached HEAD — the commit becomes unreachable as soon as anything else is checked out. An empty result is not "no branch to worry about". Stop and ask. |
| The diff contains a credential, token, or key | Don't commit it. Say what you found and where; the fix is removing it from the working tree, not committing and cleaning up after. |
| Commit signing fails (1Password locked, agent not running, socket unreachable) | Don't disable signing. Ask the user: retry the commit (after they unlock 1Password or start the agent), or stop. Never pass `--no-gpg-sign` or `-c commit.gpgsign=false`. |
| Asked to amend, reword, squash, or drop a commit | That's the rewriting workflow — [REWRITING.md](references/REWRITING.md). Check what's already pushed before touching anything. |

## References

- [BRANCH-NAMING.md](references/BRANCH-NAMING.md) — the branch-name convention: segment rules, the regex, and renaming an off-convention branch. Read it when naming a branch or when step 1 finds one that looks wrong.
- [REWRITING.md](references/REWRITING.md) — rewriting commits that already exist: the pushed/unpushed safe-set check, the undo point, the non-interactive equivalent of every `rebase -i` operation, and the rebase failure modes. Read it when the ask is about an existing commit; the workflow above covers everything else.
- [VULNERABILITY-FIXES.md](references/VULNERABILITY-FIXES.md) — the message body for a dependency change that closes a security advisory: advisory ID and severity, how it reaches the project, what changed, what stays open, and how reachability was checked. Read it when writing that commit.

## Attribution

- [Build Wide, Ship Narrow (Adapt)](https://adapt.com/blog/build-wide-ship-narrow)
- [Conventional Commits v1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
- Tim Pope, [A Note About Git Commit Messages](https://tbaggery.com/2008/04/19/a-note-about-git-commit-messages.html) — the imperative subject, the 50/72 targets, and the blank-line split
- [thoughtbot/the-process](https://github.com/thoughtbot/the-process/tree/main/skills/commit) - commit, MIT
