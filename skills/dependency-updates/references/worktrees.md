# Audit worktrees

An audit worktree holds code from strangers. Prepare each one in this order.

## Create

Give the branch a worktree with step 2 of `git-worktree`'s setup, even when its
step 1 finds you already in one. Skip its linking and install steps: they put
local config beside untrusted code and run lifecycle scripts. Where the worktree
can only be made by a tool that moves your session into it, leave it, keeping
the worktree, before making the next.

## Remove links

A client hook may link local config in regardless. Before installing, list every
link that points into the main checkout:

```sh
find <worktree> -type l -lname '<main-checkout>/*'
```

Remove each with `rm <path>`: no trailing slash and never `-r`, either of which
can reach the target. Run the search again. It must print nothing; if a link
survives, the pull request is `HOLD` and nothing is installed there.

## Install

Change into the worktree in its own call, confirm
`git rev-parse --show-toplevel` prints it, then install from the lockfile with
lifecycle scripts off:

| Package manager | Command |
| --- | --- |
| pnpm | `pnpm install --frozen-lockfile --ignore-scripts` |
| npm | `npm ci --ignore-scripts` |
| Yarn | `yarn install --immutable --mode=skip-build` |
| Yarn 1 | `yarn install --frozen-lockfile --ignore-scripts` |

A sandbox may require this as a single bare command;
`~/.agents/references/SANDBOX.md` says when. An install that fails makes the
pull request `HOLD`, with the error.

Then change back to the main checkout in its own call and confirm it. Every
later `git` and `gh` call of the main thread, and every dispatch, starts there.

## After the install, everything stays sandboxed

From the first install until the worktree is removed, the lockfile install above
is the only command run in it that may leave the sandbox. A bare `gh` read
issued from the main checkout is not run in it. Everything else that
runs there, codegen and gates included, stays inside: no `rebuild`, no
`pnpm exec expo` or other command on the client's exclusion list, no approval to
escalate, and no bare git write, whose hooks can load the new packages. A gate or
codegen step that needs any of those is not run. So is a gate that starts
installing dependencies itself: stop it.

## Default-branch worktrees

Two worktrees hold the default branch: `deps-base` for the baseline before the
audits, and `deps-merged` for the gates after merging. For each, cut the branch
from the fetched default branch, give it a worktree the same way, and run the
gates once:

```sh
git branch --no-track <name> origin/<default>
```

`--no-track` keeps the command from writing `.git/config`, which a sandbox can
hold read-only. A branch or worktree of that name already there is left over:
ask before replacing it. Confirm the worktree's HEAD equals `origin/<default>`
before running a gate.
