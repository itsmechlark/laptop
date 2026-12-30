---
name: git-worktree
description: Create, place, set up, and remove git worktrees with a consistent layout. Use before starting code edits to ensure work happens in an isolated worktree — and when setting up, creating, adding, entering, or cleaning up a git worktree for any repo. Covers detecting whether you are already in a worktree, the sibling-folder location and branch-based naming, symlinking git-ignored .env files, skills, and local agent config (e.g. .claude/settings.local.json) — including per-package ones in a monorepo — recording the linked paths in the repo's instructions, auto-installing dependencies for the worktree's stack, working inside an isolated session, and the absolute-path requirement.
---

# Git worktrees

Create a worktree in a dedicated sibling folder, wire up its local config and dependencies, work in it by absolute path, and remove it when the work is done.

## When to use this skill

- **Before making code edits** — check if you're already in a worktree; if not, create one so edits land on an isolated branch, not the main checkout
- Setting up or creating a worktree to develop a branch in isolation
- Deciding where a worktree should live and what to name it
- Getting a fresh worktree ready to run — its git-ignored config (`.env` files, skills, local agent config, at any depth in a monorepo) and installed dependencies
- Working inside a worktree — especially a session that refuses some shell commands
- Cleaning up a worktree and its stale entries when finished

Not for switching branches inside a single checkout — that's a plain `git switch`, no worktree needed.

## Placement and naming

Keep worktrees in a dedicated sibling folder next to the repository, never inside the checkout: `<repo-path>.worktrees/<worktree-name>` — e.g. for a repo at `/path/to/repo`, place a worktree at `/path/to/repo.worktrees/feat-getting-started`. Name the worktree after its branch, following the branch-naming convention from the `git-commit` skill. Neither name carries a roadmap, slice, or spec number: a worktree for a slice is `feat-questionnaire-progression`, not `feat-s7-questionnaire-progression` or `feat-r4-1-s7`. Name it for what the slice delivers, the way its spec is named; the slice ID stays in the slice list and the agent's brief. Always use an **absolute** path (never `~`-prefixed — it won't match `git worktree list`).

## Workflows

### Pre-edit guard

Before starting code edits, check whether you're already isolated **for this task**. Run the detection from step 1 of [Set up a worktree](#set-up-a-worktree), plus a divergence probe. A session inside `EnterWorktree` can refuse the variables and `$(…)` below ([Gotchas](#gotchas)), and starting a second task there is exactly when this guard matters. There, run each `git rev-parse` command alone, then put the default branch's name in by hand: `git rev-list --count origin/develop..HEAD`. A refused probe has told you nothing, so never take it as "proceed":

```sh
git_dir="$(git rev-parse --path-format=absolute --git-dir)"
git_common="$(git rev-parse --path-format=absolute --git-common-dir)"
superproject="$(git rev-parse --show-superproject-working-tree 2>/dev/null)"
default="$(git rev-parse --abbrev-ref origin/HEAD 2>/dev/null)"   # e.g. origin/develop
ahead="${default:+$(git rev-list --count "$default"..HEAD)}"      # what this branch already carries
```

**An empty `ahead` is not zero.** It means `origin/HEAD` is unset locally — a local-only repo, a fresh clone, a remote not named `origin` — so set it and probe again. `git remote set-head origin -a` asks the remote, which a sandbox can block for a private repository; the bare `git ls-remote --symref origin HEAD` gets the same answer through the escape list, and `git remote set-head origin <branch>` then records it without touching the network. Don't write the count as `$(git rev-list --count "$default"..HEAD)` unguarded: with `$default` empty that reads as `HEAD..HEAD` and returns a confident `0`, which sends the guard down the "proceed" path in exactly the case it exists to catch.

- **In a worktree, continuing the work its branch carries** (git-dir ≠ git-common-dir, superproject empty) → proceed with edits.
- **In a worktree on a generated name** — `agent-<id>`, which the Agent tool's `isolation: "worktree"` passes to the `WorktreeCreate` hook — → the worktree skipped this skill: its directory carries the generated name too, and its branch was cut from `origin/HEAD` rather than a base you chose. A Claude Code hook now denies that option, `check-payload` keeps it out of shipped agent definitions, and an agent you dispatch gets a worktree you prepared here, so this is a leftover. With nothing of this task's in it yet, set up a worktree named for the branch instead. With work already there, rename the branch to the `git-commit` convention before the first commit with a bare `git branch -m <name>` (its `references/BRANCH-NAMING.md` says why bare), run step 3, and tell the user the directory keeps the generated name until they run `git worktree move`. The name comes from the task: the branch your brief names, else its ticket key and type.
- **In a worktree already carrying another unit's work — unmerged commits (`ahead` > 0), uncommitted changes, or both — and this is a *different* unit of work** → stop. Being in *a* worktree is not the same as being isolated for *this* task: commit here and the new work lands on the previous unit's branch, where the two can no longer be reviewed, rebased, or reverted apart. Resolve the start-point per [Choosing the base](#choosing-the-base), then create the branch or worktree it points to.
- **On the default branch in the main checkout** → create a worktree first, following [Set up a worktree](#set-up-a-worktree), then work there. Name the branch after the task (ask the user if the intent isn't clear enough to pick a name). Uncommitted edits there that belong to this task move into the worktree with you ([MOVING-WORK.md](references/MOVING-WORK.md)); they are never a reason to build in the main checkout.
- **On a non-default branch in the main checkout** → the user has already switched branches, so for ad-hoc edits a worktree is optional — proceed unless the user prefers isolation. A workflow that requires the work itself to be isolated, such as `feature-dev`, counts as that preference: when the branch carries this task's work, committed or not, move it into a worktree rather than continue there. So does a branch you cut in the main checkout yourself.

**`ahead` > 0 is a trigger to ask, not a verdict.** Git sees commits, not intent — it cannot tell the next slice of an epic from the next commit of the one already in flight. You know which you're starting; the probe only stops you defaulting silently onto the previous unit's branch.

### Choosing the base

The start-point decides what the new branch already contains. The default branch is the right answer only when the new work depends on nothing still in flight — so whenever the branch you're leaving carries unmerged commits or uncommitted work, choose deliberately rather than letting it default.

| The branch you're leaving | The new work | Base on | What to create |
| --- | --- | --- | --- |
| Merged, or carries nothing | Anything | The default branch | A new worktree |
| Unmerged, and the new work **depends** on it | Builds on those commits | That branch | **Its own new branch**, stacked on that one — here in this worktree, not a second one; from the main checkout, a new worktree with that branch as `<start-point>` |
| Unmerged, and the new work is **independent** | Unrelated | The default branch | A new worktree |
| Unmerged, and parallel agents must not diverge from you | One arm of a fan-out | Your current branch | A worktree per agent — `fan-out` covers the dispatch |

**Every row creates a branch. None of them is "keep committing where you are."** The stacked row is the one that gets misread: staying put refers to the *directory*, never the branch. Continuing to commit on the predecessor's branch is not stacking — it is precisely the mixed branch the guard just stopped you from making, and it is why the guard fired.

```sh
# the stacked row — cut the branch where you stand. Rows 1 and 3 create a worktree instead (step 2).
git switch -c <issue-key>-<type>-<slug>    # from the current HEAD, carrying any uncommitted work
gh stack add <issue-key>-<type>-<slug>     # instead, when gh-stack manages the stack
```

**Uncommitted work is settled before the base is.** The table reads committed state, so when the guard fired on a dirty tree, first ask whose work it is. If it belongs to the unit you're leaving, `git switch -c` is the move inside a worktree — the working tree comes with you, which is the lossless way to rescue work begun on the wrong branch. Creating a worktree does not carry it on its own: the new one is a clean checkout, and the changes stay stranded in the old directory. In the main checkout, `git switch -c` leaves the work where it started, so carry it into a worktree instead, by way of the stash list every worktree shares. [MOVING-WORK.md](references/MOVING-WORK.md) has the commands and checks; read it before moving anything.

**A stack is not a thing to spread across worktrees.** The layers share one worktree and `gh-stack` moves between them with `checkout`, `up`, and `down`. A worktree created from inside a stack starts a branch that knows nothing about the layers below it — that is the default biting.

**Record nothing new.** For a stack, `gh stack view --json` reports each branch's `base`; otherwise `git merge-base <base> HEAD` recovers it. A separate ledger of base branches only drifts from both.

### Set up a worktree

1. **Detect existing isolation first** — don't nest a worktree inside a worktree:
   ```sh
   git rev-parse --path-format=absolute --git-dir          # …/.git/worktrees/<name> in a worktree
   git rev-parse --path-format=absolute --git-common-dir   # …/.git for the main checkout
   git rev-parse --show-superproject-working-tree          # non-empty ⇒ you're in a submodule
   ```
   You're in a linked worktree when git-dir ≠ git-common-dir **and** the superproject probe is empty — then skip to step 3, but only when that worktree is for *this* work. If its branch already carries another unit's, being in a worktree doesn't make you isolated: go back to the [pre-edit guard](#pre-edit-guard) and settle the base first. A submodule's dirs can differ too, so the probe is the guard: if it's non-empty, treat this as a normal checkout. Otherwise continue to step 2.

2. **Create the worktree** by absolute path, in the sibling folder:
   - Existing branch: `git worktree add <repo>.worktrees/<name> <branch>`
   - New branch: `git worktree add -b <branch> <repo>.worktrees/<name> <start-point>`

   **Name `<start-point>` explicitly whenever the branch you're leaving has unmerged commits.** [Choosing the base](#choosing-the-base) settles which branch it is — and whether this work belongs in a worktree at all. Omitted, it falls back to the current branch, and that default is right only when nothing in flight matters.

   A native worktree tool works too, and under a sandbox that keeps `.git/worktrees` read-only it is the only way to create one — see "git in a worktree" in `~/.agents/references/SANDBOX.md`. In Claude Code, `EnterWorktree` with `name` set to the branch creates it through the `WorktreeCreate` hook at `$HOME/Codespace/<repo>.worktrees/<name>` — checking out the branch if it exists, else cutting it from `origin/HEAD` — links step 3's git-ignored local config, and enters an isolated session. The same call reuses an existing worktree when `name` matches its folder name under `<repo>.worktrees/` (the branch with `/` turned into `-`), relinking local config without touching real files. `path` also enters an existing sibling worktree, but only from outside a worktree session. Called from inside one it fails with "is not under …/.claude/worktrees" for any worktree outside the repository's own `.claude/worktrees/`, and `name` is refused there too. To move between worktrees, `ExitWorktree` with `keep` first, or `cd <worktree-abs-path>` in its own call.

   **Run a bare `git fetch` first.** The hook cuts a new branch from the local `origin/HEAD` ref and does not fetch, so a stale clone bases new work on whatever the remote looked like at the last fetch.

   The hook takes no start-point argument, but it checks out an existing branch as-is. When [Choosing the base](#choosing-the-base) needs a start-point other than `origin/HEAD`, create the branch first and then let the hook check it out:
   ```sh
   git branch --no-track <branch> <start-point>   # writes only a ref — works sandboxed; tracking would write .git/config
   # then: EnterWorktree with name = <branch>     # hook finds the branch and checks it out
   ```
   Mind its command vetting under [Gotchas](#gotchas).

   **A worktree you can't create is handed to the user, not skipped.** When both routes fail, give the user the exact `git worktree add` line from above to run in their own terminal, then continue from step 3 once it exists. The main checkout is the user's call here too, as in step 4. Work already begun in the main checkout comes with you: see [MOVING-WORK.md](references/MOVING-WORK.md).

3. **Link git-ignored local config** so the agent behaves as it does in the main checkout. A fresh worktree has only tracked files, so everything machine-local is missing: `.env` files, `.claude/settings.local.json`, the glossary overlay, and git-ignored skills. Symlink each from the main checkout by absolute target — but only when it's git-ignored, so the link never shadows a tracked file or dirties `git status`.

   Don't hardcode root paths. Ask git for the ignored entries, so a monorepo's nested `.gitignore` files (`apps/web/.env.local`, `packages/api/.claude/settings.local.json`), `.git/info/exclude`, and the global excludes file all count, then keep the ones whose name marks them as local config. Run this from a normal shell (it targets the worktree explicitly, so cwd doesn't matter); inside an isolated session, run the `ls-files` line alone and issue one `ln -sfn` per path it lists — the loop won't pass command vetting:
   ```sh
   wt=<worktree-abs-path>
   main="$(dirname "$(git -C "$wt" rev-parse --path-format=absolute --git-common-dir)")"
   link() {   # repo-relative paths; a directory keeps its trailing slash
     for item in "$@"; do
       rel="${item%/}"
       case "$rel" in ""|/*|..|../*|*/..|*/../*) continue ;; esac   # stay inside the repo
       [ -e "$main/$rel" ] || [ -L "$main/$rel" ] || continue
       [ -e "$wt/$rel" ] && [ ! -L "$wt/$rel" ] && continue         # never clobber a real path
       git -C "$wt" check-ignore -q "$item" || continue             # ignored on this branch too
       mkdir -p "$wt/$(dirname "$rel")" && ln -sfn "$main/$rel" "$wt/$rel"
     done
   }
   git -C "$main" ls-files --others --ignored --exclude-standard --directory |
   while IFS= read -r entry; do
     case "/${entry%/}" in
       */.env|*/.env.*) ;;                                                          # env files, any package
       */.claude/settings.local.json) ;;
       */GLOSSARY.local.md|*/GLOSSARY-MAP.local.md) ;;                              # glossary overlay
       */CONTEXT.local.md|*/CONTEXT-MAP.local.md) ;;                                # same, older name
       */skills|*/skills/*) ;;                                                      # ignored skills and overlay links
       */.claude|*/.agents|*/.cursor|*/.codex) ;;                                   # agent dir ignored wholesale
       *) continue ;;                                                               # node_modules, _build, caches
     esac
     link "$entry"
   done
   ```
   `--directory` collapses a wholly-ignored directory to one entry, so git never walks `node_modules` and an ignored `.claude/skills/` links as one directory. The allowlist keeps dependency and build directories out on purpose — a linked `node_modules` would break the worktree's own install in step 4.

   **Keep the trailing slash when you check a directory.** The worktree doesn't have the directory yet, and git reads a nonexistent path as a file, so a dir-only pattern like `.claude/skills/` matches `.claude/skills/` and not `.claude/skills`. Passing `"$item"`, not `"$rel"`, to `check-ignore` is what makes the gate pass for a directory.

   A symlink shares one source of truth, so linking is the default for `.env` files too. **Copy** instead when the worktree needs to diverge (e.g. an `.env` with its own port or database).

   `GLOSSARY.local.md` and `GLOSSARY-MAP.local.md` are the git-ignored glossary overlay `domain-modeling` maintains (`CONTEXT.local.md` and `CONTEXT-MAP.local.md` in a repo whose glossary predates that name); a repo with several contexts keeps one per context directory, and the discovery finds each. The `check-ignore` gate means an overlay nobody has excluded yet is silently skipped — if it didn't link, the exclude entry is missing rather than the file.

   **Also link what the repo's instructions list.** If the worktree's `AGENTS.md` (or `CLAUDE.md`) has a `## Worktree setup` section, feed its bullets through the same `link` function, which skips the name allowlist but keeps the existence check, the `check-ignore` gate, and the stay-inside-the-repo guard. That is how a repo shares a local file the name patterns can't recognize. Read the tracked copy in the worktree, since that is the one that ships:
   ```sh
   sed -n '/^## Worktree setup/,/^## /s/^- `\(.*\)`$/\1/p' "$wt/AGENTS.md" |
   while IFS= read -r entry; do link "$entry"; done
   ```

4. **Install dependencies** — `cd` into the worktree (a native tool already entered it), then run the install for its stack; see [Project setup](#project-setup). Prefer the repo's own bootstrap script (`bin/setup`, `bin/bootstrap`) when one exists. **An install that fails, or that you expect to fail, leaves you in the worktree.** Run it there rather than predicting the outcome. A failure is a setup gap to close, never a reason to work in the main checkout instead. Read `~/.agents/references/SANDBOX.md` for the failure first, since how an install leaves the sandbox differs by client. In Claude Code, pnpm and npm installs leave it only as a bare command, so `cd` in its own call and run the install alone; `cd <wt> && pnpm install` stays sandboxed. In Codex, approve the escalation prompt. Cursor runs it unsandboxed. If it still fails, keep the worktree, do the work that needs no dependencies (reading, exploring, planning), and give the user the exact command for their own terminal, `cd <worktree-abs-path> && <install>`. In Claude Code, prefixing it with `!` runs it in this session. Building in the main checkout is the user's call, asked as a question; never announce it as something you already did.

5. **Offer to record the linked paths** so the next session starts with them in context instead of rediscovering them. Compare what you linked against the repo's `## Worktree setup` section; when the set differs (new paths, or listed paths no longer in the main checkout), show the proposed section and ask before writing. Say nothing when nothing changed.
   - Edit `AGENTS.md` when present — never a `CLAUDE.md` that symlinks to it — else `CLAUDE.md`, else the instruction file the repo already uses. Don't create one unasked.
   - The section is one lead line ("Git-ignored paths a new worktree links from the main checkout:") and one bullet per path, sorted, each path repo-relative and wrapped in backticks (a directory keeps its trailing slash) — the read side in step 3 parses exactly that shape.
   - Paths only. A `.env` entry names the file, never a value.
   - Make the edit in the worktree, so it ships with the branch, and tell the user it is a tracked change.

### Clean up when done

Run from the main checkout — you can't remove a worktree your shell is sitting inside:
```sh
git worktree remove <path>     # add --force only to discard uncommitted changes
git worktree prune             # clear stale entries
git branch -d <branch>         # once merged; -D only when the user says to drop it
```
Removal deletes the symlinks and leaves their targets in the main checkout untouched. A *copied* `.env` goes with the worktree.

In Claude Code, `remove` and `prune` are hook-assisted: a `PreToolUse` hook intercepts the bare command, runs it outside the sandbox where `.git/worktrees` is writable, and returns the result. The command must be bare (no pipe, no `-C`, no prefix) and `remove` requires an absolute path. A non-bare form or a relative path bypasses the hook and fails on `.git/worktrees`; hand the user the command with `! git worktree remove <abs-path>`. `git worktree move` has no hook; hand the user that command too. `git branch -d` works sandboxed. Never `rm` the directory to force it — that leaves a stale `.git/worktrees` entry and can take uncommitted work with it.

## Project setup

Detect the stack by its manifest and run the matching install. Run it **inside the worktree** so asdf resolves versions from the worktree's own `.tool-versions` — never hardcode a runtime version.

| Manifest | Install |
| --- | --- |
| `Gemfile` | `bundle install` |
| `mix.exs` | `mix deps.get` |
| `package.json` + `pnpm-lock.yaml` | `pnpm install` |
| `package.json` + `yarn.lock` | `yarn install` |
| `package.json` + `package-lock.json` | `npm install` |
| `pyproject.toml` | `poetry install` |
| `requirements.txt` | `pip install -r requirements.txt` |
| `Cargo.toml` | `cargo build` |
| `go.mod` | `go mod download` |

## Gotchas

- **Already isolated is not isolated *for this task*.** A worktree still carrying a finished-but-unmerged unit of work is the wrong place to start the next one, and `git worktree add -b` defaults its start-point to `HEAD` — so the next branch silently inherits the last one. The [pre-edit guard](#pre-edit-guard) catches it; [Choosing the base](#choosing-the-base) says where to go instead.
- **Never create a worktree inside the repository checkout** or in a nonstandard hidden location — a nested worktree gets swept into the parent repo's `git status` and tree-walking tooling and can be committed by accident. The sibling `.worktrees/` folder avoids that. (Entering an *existing* worktree with `cd` is fine.)
- **Always pass an absolute path, never a `~`-prefixed one.** A `~` path doesn't match `git worktree list` and doesn't expand when quoted; use `$HOME/…` or a full `/Users/…` path.
- **Only symlink files that are git-ignored** — run `git check-ignore -q` against the *worktree* first. The main checkout's ignore rules don't bind the worktree's branch: if that branch's `.gitignore` differs, a path ignored in main may be tracked or untracked-visible there, and a link would shadow the real file and dirty `git status`. Nested `.gitignore` files in a monorepo count, which is why the step-3 discovery asks git instead of listing root paths.
- **The step-3 loop needs a main checkout to link from.** It finds one as the parent of `--git-common-dir`. A bare-repo layout has none (the common dir *is* the repo), so `ls-files` fails there; skip the linking and say so rather than guessing a source.
- **An isolated session vets every Bash command and refuses what it can't prove stays inside the worktree.** Claude Code's `EnterWorktree` rejects even benign, non-git diagnostics that use `env <flag>`, subshells `( … )`, `for`/`while` loops, pipelines, or bare `$VAR` (the refusal reads "runs env with …" or "too complex to verify …", and can't be disabled in settings). When isolated, keep each command plain and atomic — or skip isolation and `cd <worktree>` in its own call, where complex shell runs normally. The step-3 loop is a normal-shell convenience for exactly this reason; isolated, run the discovery alone and link each listed path with its own `ln -sfn`.
- **Write git state in a worktree this session didn't create with a bare command only.** The worktree's index and HEAD live in the main repository's `.git/worktrees/<name>/`, which the sandbox keeps read-only for any worktree this session didn't create. Only a bare `git add`/`commit`/`switch`/… matches the escape list, so `git -C <wt> commit`, `cd <wt> && git commit`, or a `--no-pager`/`-c` option before the subcommand all fail on a `.lock` file there. `cd` in one call, then run the bare command — that needs a session that keeps its working directory between calls, which a subagent doesn't. A worktree this session *did* create is the reverse: wrapped writes work there, for the agents you dispatch too, and they are the only safe form for a subagent, since a bare one runs wherever its directory reset to. `.git/config` stays read-only either way, so a wrapped `git branch -m` renames half and fails; run renames bare from your own session. `git status`, `diff`, and `log` with `-C` are fine.

## Building wide in a scratch worktree

A worktree is a good place to build a feature wide — the whole thing, end to end, across every file in the way — without disturbing your main checkout. On that branch, commit freely: the commits are save points for you (a proven step, a rope to pull back to), not milestones for anyone else, so don't fuss over messages or hygiene. This branch's history is scratch paper; it never becomes the record. Once the feature works end to end, cut the real, reviewable pull requests fresh off the default branch — the `pull-request` skill covers how to split and write them — and throw the scratch branch away.

## Attribution

- [obra/superpowers](https://github.com/obra/superpowers/blob/main/skills/using-git-worktrees/SKILL.md) - using-git-worktrees, MIT
- [Build Wide, Ship Narrow (Adapt)](https://adapt.com/blog/build-wide-ship-narrow)
