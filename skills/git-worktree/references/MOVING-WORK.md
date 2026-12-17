# Moving work out of the main checkout

Work begun in the main checkout — uncommitted edits on the default branch, or a branch carrying this task's commits — moves into the worktree. Leaving it behind strands it, and staying to keep it gives up the isolation. The stash list is shared by every worktree of a repository, which is what makes the move lossless.

The order below keeps the user's checkout untouched until the worktree is certain to exist, or says how to put it back when it can't be created.

## Decide what moves

Run `git status --short` in the main checkout and sort each path: this task's, or the user's other work. Ask when you can't tell. Only this task's paths move. If none of them is listed, there is nothing to stash: skip every stash step below and move only the branch.

Never run `git stash push` with an empty path list. Git reads no pathspec as the whole tree, and the user's other work would go with it.

## Uncommitted edits on the default branch

The worktree gets a new branch, so the main checkout never needs to switch. Create the worktree first:

1. Create it with a new branch, following the skill's step 2. Cut it from the default branch. Where the local default holds this task's unpushed commits, cut it from that local HEAD instead (in Claude Code, `git branch <branch> <default>` first, then `EnterWorktree` with `name` set to it), and tell the user their local default still carries those commits.
2. Back in the main checkout, stash this task's paths: `git stash push --include-untracked -m "<branch>" -- <paths>`.
3. Pop it in the worktree, as [In the worktree](#in-the-worktree) describes.

If step 1 fails, nothing has changed yet. Hand the user the creation command as step 2 of the skill says.

## A branch the user cut in the main checkout

Git checks out a branch in only one worktree at a time, so the main checkout must leave the branch before the worktree can take it:

1. Stash this task's uncommitted paths, if any: `git stash push --include-untracked -m "<branch>" -- <paths>`.
2. `git switch <default>`. If it refuses because the user's other edits would be overwritten, pop the stash back (`git stash pop --index`) and ask the user.
3. Create the worktree on the existing branch, following the skill's step 2. In Claude Code that is `EnterWorktree` with `name` set to the branch, since a hook denies `git worktree add`.
4. Pop the stash in the worktree, as below.

If step 3 fails, put the checkout back before reporting: `git switch <branch>`, then `git stash pop --index` when step 1 stashed anything. Then hand the user the creation command and say their checkout is as they left it.

## In the worktree

Work from inside the worktree. In Claude Code, `cd` to it in its own call and run each git write bare: in a worktree this session didn't create, a wrapped write (`cd <wt> && git …`, `git -C <wt> …`) fails on the index lock. Codex escalates such a write through an approval prompt instead, and Cursor runs it unsandboxed.

1. Run `git stash list` and find the entry whose message is the branch name. If none carries it, pop nothing: the stash belongs to someone else.
2. Pop that entry by its index with staging intact: `git stash pop --index 'stash@{<n>}'`. If `--index` refuses, run the same pop without it; staged edits then come back unstaged.
3. A pop conflict keeps the stash. Resolve it, then `git stash drop 'stash@{<n>}'`.
4. Confirm `git status --short` lists the paths here, and that `git -C <main-checkout> status --short` no longer does.

Then tell the user what moved, the stash message you used, and which branch their main checkout is on now.
