# Isolating and merging fan-out agents

## When isolation is required

**Two or more agents that write files each need their own worktree, even when
the files they touch differ.** Concurrent edits in one checkout interleave: one
agent's uncommitted change becomes another's mystery diff, and a test run sees a
tree neither agent produced.

Agents that only **read** files can share a checkout. But "read-only" describes
the source, not the tree: an agent that *runs* the test suite, a build, a
formatter, or a generator writes to `tmp/`, `log/`, and coverage output, binds
ports, and touches the dev database. Two of those collide with no source edit
between them, and the symptoms look like real failures. Give them worktrees too,
or let only one of them run anything.

`git-worktree` owns every worktree operation — placement, branch naming, linking
git-ignored local config, installing dependencies, and cleanup. Follow it. What
follows is only the part it doesn't cover: running several worktrees at once for
one fan-out, and merging the results back.

**Don't reach for the Agent tool's `isolation: "worktree"` option.** It branches
from the default branch rather than your current one, links no local config or
dependencies, and names both the directory and the branch `agent-<id>`, which
no reviewer can read and `git-commit`'s convention rejects. Renaming the branch
afterward leaves the directory and the missing config behind. In Claude Code a
`PreToolUse` hook denies the option outright, and `implementer` and
`slice-builder` stop rather than build in a worktree it made.

## Before dispatch: one prepared worktree per agent

Create each one per `git-worktree`, whose *Choosing the base* section picks the
start-point. For a fan-out that answer is always **your current branch**, and
the reason is this skill's: if you're already on `feat-xyz`, an agent branching
from the default branch will bring unrelated divergence back with its merge.

**Settle your own checkout before cutting anything from it**, in this order. Each
step goes wrong without an error:

1. **Look for uncommitted work where you are now**, with `git status --short`. A
   branch carries only commits, so the agents get the code without those edits,
   and a new worktree starts clean, so the next step would hide them from you
   too. When a task depends on them, ask the user to have them committed first,
   or do that task yourself. When none does, tell each agent which files differ
   from what it will see.
2. **If you are on the default branch, get off it.** The merge would land the
   agents' work there. Create an integration branch in its own worktree per
   `git-worktree`, and work from that. Skip this when every agent is a
   `slice-builder`, since you merge none of their branches.
3. **Now write down where you are**: the absolute path from
   `git rev-parse --show-toplevel`, and the branch. The merge happens there, and
   creating the agents' worktrees can leave your session somewhere else. A
   branch you will merge into is never the default one; if that is what you
   wrote down, go back to step 2.

Name each branch for its domain, to `git-commit`'s convention —
`fix-abort-timing`, `feat-csv-export` — so an agent's commit step doesn't stop
on the name, and the agent named after it says what it is working on.

**Slices built by `slice-builder` are the exception.** Each ships as its own
pull request, so cut its worktree from the freshly fetched default branch
rather than your current one, and name the branch for the slice to the same
convention — `<ticket-key>-feat-<slice-slug>` when the slice has a ticket,
`feat-<what-the-slice-delivers>` when it doesn't, never the slice's number.
Leave those branches unmerged afterward: the merge below doesn't apply to them.

```sh
base_branch="$(git branch --show-current)"

git worktree add <repo>.worktrees/fix-abort-timing -b fix-abort-timing "$base_branch"
git worktree add <repo>.worktrees/feat-csv-export -b feat-csv-export "$base_branch"
```

Under a sandbox that keeps `.git/worktrees` read-only, `git worktree add` fails
even as a bare command. Create the branches first, then let the harness's own
worktree mechanism check each one out. In Claude Code that is `EnterWorktree`,
whose `WorktreeCreate` hook finds the existing branch:

```sh
git branch --show-current                       # note it: <base-branch>
git branch fix-abort-timing <base-branch>
git branch feat-csv-export <base-branch>
# then, per agent: EnterWorktree with name = its branch
#                  install deps (git-worktree step 4; the hook did step 3)
#                  ExitWorktree with action = "keep"
```

**Exit between worktrees.** Claude Code refuses `EnterWorktree` with `name`
while the session is already inside one, so each creation needs an
`ExitWorktree` with `keep` before the next. The same goes for a worktree of your
own that you entered this way: exit it first. The last exit can then leave you
in the main checkout rather than where you started, so return with
`cd <your-recorded-path>` in its own call. See "git in a worktree" in
`~/.agents/references/SANDBOX.md`.

**Then finish the setup — link the git-ignored local config and install the
dependencies — in every worktree, before any agent is dispatched.** A fresh
worktree holds only tracked files, so an agent sent into one hits a missing
`node_modules`, an absent `.env`, or unlinked local agent config, and burns its
turns diagnosing your setup instead of its task. Never put the setup in the
prompt: agents installing dependencies concurrently is another collision, and
each one pays for a step you could do once per worktree. When one worktree's
install fails, dispatch none of the agents. Hand the user the install command
as `git-worktree`'s step 4 describes and wait for it. Never send an agent into
a shared checkout instead: the fan-out exists because the agents must not share
a tree.

That setup is also the honest price of an editing fan-out: N worktrees means N
dependency installs. When it dominates the work itself, the fan-out isn't
earning its keep — do the domains serially in one worktree.

**Leave the base commit alone while the agents are out.** Rebasing, amending, or
force-pushing the branch they forked from leaves their branches pointing at a
commit that no longer exists, and every merge below turns into a conflict you
can't attribute.

## In the prompt: enter the worktree, check the branch, then commit

An editing agent needs three instructions beyond its task. Give the **absolute**
path — an agent has no idea where you created its worktree, and a relative path
resolves against a directory it isn't in. Name its branch too: a worktree the
`WorktreeCreate` hook reused while it sat on another branch leaves the agent on
a name nobody chose, and the agent can only fix what it was told.
`implementer` and `slice-builder` check both as their first step: they hand
back a rename for a branch that doesn't match a correctly named directory, and
stop when the directory itself isn't named for the branch.

```
Work only in the worktree at <absolute-worktree-path>. Your working directory
can reset between shell calls, so start every command with
`cd <absolute-worktree-path> &&` and give file tools absolute paths.
Its branch must be <branch-name>; its dependencies and local config are
already installed — don't reinstall them.

Then: [task description with full context]

Run the tests covering your change, then commit on this branch before you
finish. Run every git write through the worktree —
`cd <absolute-worktree-path> && git add <paths>`, then
`cd <absolute-worktree-path> && git commit -F <abs-path>` — never bare. If one
fails on a lock file, make no further git write and return the commit
instead: the paths to stage and a message file under $TMPDIR.
If `git branch --show-current` isn't <branch-name>, don't rename it: build on
and return `git branch -m <current> <branch-name>` for me to run.
Do not push, open a pull request, merge, or switch branches.
When done, return: [expected output]
```

The wrapped form is there because a subagent's working directory resets
between shell calls — in Claude Code, back to the directory you dispatched it
from — so a bare git write runs in your checkout: `git commit` lands the
agent's work on your branch, and `git branch -m` renames *your* branch. In a
worktree your session created, the wrapped write works; elsewhere a sandbox
can keep the worktree's git state read-only, and the agent hands the commit
back. A rename always comes back to you: it also writes `.git/config`, which
stays read-only to a wrapped command. The full set of constraints every
fan-out prompt carries is in [PROMPTS.md](PROMPTS.md).

**Make the git writes an agent handed back before merging anything.** `cd` into
its worktree in its own call — your session keeps it — then run them bare in
the order returned: the rename first, then `git add` and `git commit -F` with
its message file, per `git-commit`. Do the same for work an agent left
uncommitted without saying so; `git -C <worktree-path> status` shows it. Either
is otherwise left in a worktree nobody merges.

## After they return: merge and verify

Each agent committed on its own branch. Merge those into the branch you recorded
before dispatch. `cd` to the path you recorded in its own call, since making a
handed-back commit moved you into an agent's worktree, and check that
`git branch --show-current` prints that branch before the first merge. If it
prints anything else, the default branch above all, stop and find out why.

```sh
git log ..fix-abort-timing --oneline
git diff ...fix-abort-timing --stat

git merge fix-abort-timing
git merge feat-csv-export
```

A clean merge is the evidence that the partition held. **A conflict means it
didn't** — resolve it by hand, understanding what each agent was trying to do,
rather than accepting either side wholesale.

Expect conflicts in the files no domain owns, even when the source files were
cleanly split: `Gemfile.lock` and other lockfiles, `db/schema.rb`, migration
timestamps, locale files, generated clients, barrel exports. Two agents each
adding a dependency conflict every time. Prevent it in the constraints — one
designated owner per shared file, or nobody, and you make the change yourself
after merging. Regenerate rather than hand-merge whatever is generated: run
`bundle install`, the migration, or the codegen once on the merged tree.

Then verify the combined tree: full suite (or what `tdd`'s
[SUITE-SCOPE.md](../../tdd/references/SUITE-SCOPE.md) says to run when it is too
slow or needs CI), linter, type-checks, then `code-review` over the whole diff
and its findings closed, as steps 3 to 5 of `fan-out`'s *Integrate and verify*
say. Individually green slices say nothing about their union.

## Cleanup

Remove worktrees and branches per `git-worktree`, after the merge has landed.
**A worktree can't be removed while your shell is inside it**, so `cd` back to
the main checkout first. Try a bare `git worktree remove <abs-path>`; if a
sandbox refuses it with `Operation not permitted`, hand the user the commands.
In Claude Code, `ExitWorktree` can't remove them either, since each was exited
with `keep`. Delete the merged branches yourself with `git branch -d`.
