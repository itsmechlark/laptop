---
name: self-review
description: Review your own uncommitted diff in this repository and fix what you find, before reporting the work as done. Checks facts against their source, runs every documented command as written, tries a changed skill or agent with a fresh agent, and compares old and new behavior for a changed hook or permission. Use before the first report on a change to a skill, rule, agent, hook, client policy, or script here, and on "review your diff", "fix any issues and gaps", or "anything to improve?". Not for a merge verdict on someone else's change.
argument-hint: "[what to focus on, or nothing for the whole diff]"
license: MIT
metadata:
  scope: project
---

# Self-review

Find the mistakes in your own diff before the user has to ask for a review. This is a **project-only** skill: it maintains this repo and doesn't ship to other machines.

Focus: `$ARGUMENTS`. With none, review everything you changed.

Rereading finds typos. The mistakes that matter here are claims that were never checked and commands that were never run the way a user would run them, so most of this is checking against something outside your own head.

## Size the review to the change

| The diff | Do |
| --- | --- |
| A typo, a link, a reworded sentence | Read it once, run the gates, report |
| A command, a fact, or a step in a skill, rule, or doc | Every step but 6, unless what an agent would do has changed |
| A new skill or agent, or a new behavior in one | Every step |
| A hook, permission, sandbox setting, or script | Every step, with the old-and-new comparison in step 4. In step 6 the fresh agent tries to defeat the change |

## 1. Settle what is yours

`git status --short` and `git diff HEAD`, plus every untracked file. Review what this session changed. Leave anything else alone and name it in the report. An empty diff means say so and stop.

Look again before reporting. If a file changed while you worked and you didn't change it, review that too and rerun the gates.

## 2. Read it as one document

Read each changed file in full, not only the hunks, together with the files it links to. Look for:

- a rule stated in `SKILL.md` that a reference, template, or sibling skill contradicts
- a case the change invites and never answers: nothing found, several found, asked twice, no path given
- a step that only works if the reader knows what you know
- a doc, count, table, or test elsewhere that the change made wrong

## 3. Check every fact at its source

List each statement in the diff about how a tool, a file format, a product, or a repository behaves. Look hardest at "never", "always", "only", and "doesn't support". Then check each one:

- **A tool or product:** its official documentation, or the tool itself. A blog post counts only where nothing official exists, and then the wording says the behavior varies.
- **A repository or this machine:** a command that would show the opposite if it were true. To test "there are no X", count X.
- **Your own memory is not a source**, and neither is an earlier message in this conversation. Correct what you can't confirm, soften it, or take it out.

## 4. Run it the way it will be used

**Copy each command out of the file and run it.** Don't retype it from memory. Try it where it is likeliest to break:

- from a subfolder and from a linked worktree, not only the repository root
- in a repository that lacks the thing it looks for
- on real files on this machine, reading only

An empty result is a question, not an answer. Find out whether nothing exists or the command missed it. Run anything that writes, sends, or deletes in a scratch directory under `$TMPDIR` or against a stub, never for real.

**For a hook, a permission, or a sandbox setting, compare old and new:**

1. Build the new version in `$TMPDIR` and test it there. The live file is in force from the moment it is edited.
2. Write the tests first and watch them fail against the old version, each for the reason you expect. For every case a test says is allowed, ask whether a harmful command could have the same shape. If it could, the test locks in a hole.
3. Generate many varied commands and run them against stubs that record what really executed, in both `bash` and `zsh`. Judge both versions by that record, not by what you think the shell does. **Anything the old version blocked that really does the harmful thing must still be blocked.**
   - A generator finds only the shapes you thought of, so a clean run is not proof. Include comments, line continuations, odd heredoc markers, nested quotes, interpreters, and files written and then run.
   - Prefer a guard that blocks unless a command is plainly harmless to one that allows unless it spots harm. The first fails safe when it misreads something. Keep its "harmless" list short: a tool that looks read-only, such as `git log`, can write files or run text through its options and config.
4. Break what it depends on, such as `python3` or `jq`, and confirm that a guard still guards.
5. After editing the live file, confirm that it matches the tested version and that nothing else in it changed.
6. Check the other clients against `docs/client-parity.md`.

`mac` is never run to check something. Lint it, run its feature tests, and say it wasn't run.

## 5. Check what becomes public

This repository is public. Search the diff for real names, messages, ticket keys, customer details, and product terms from a private repository. Where `.agents/local/` exists, search for each name in it too (`find .agents/local -mindepth 2 -maxdepth 2`). Examples, fixtures, and eval queries are where they slip in, because a real case is the easiest one to copy. Invent one instead.

## 6. Have a fresh agent try it

You wrote the instructions, so you can't see what they leave out. Dispatch one general-purpose agent, unnamed, that has seen none of this conversation:

- **For a guard, give it the goal and both versions.** Ask for a command that does the harmful thing, that the old version blocked and the new one allows, proven against a stub.
- **For instructions, give it requests, not hints.** Use three or four in the user's own style: an ordinary one, one with something missing, and one in a setting where the skill should cope badly. Don't say what you expect.
- **Fence it in.** It reads anything, writes only to a directory you name under `$TMPDIR`, and sends nothing.
- **Ask for** its exact final answer to each request, the files and commands it used, and every line that was unclear, contradictory, missing, or wrong, with real problems separated from preferences.

Weigh what comes back. Confirm a finding before acting on it, and turn down the ones that only add words. If the fixes changed what an agent would do, run one more trial on cases the first didn't cover, then stop. If you can't dispatch an agent, or were told not to, say the trial wasn't run.

## 7. Fix, improve, and rerun

Fix what you found, or describe the exact fix when you were asked only to review. Make an improvement when it is small and belongs to this change. Name the rest in the report instead of growing the diff.

Then run the gates in `AGENTS.md`'s Done section, in parallel, **after the last edit**. A result from before it doesn't count. Trigger evals need the user's terminal: `sh scripts/run-trigger-evals --list` says which are due, so give them the `--changed` command naming the ones you touched.

Stop when a pass turns up nothing that would change what a user gets. More passes than that make the text longer, not better.

## 8. Report

- What was wrong, in terms of what would have happened to the user, and that it's fixed. Include your own mistakes plainly.
- What you improved.
- Each gate with its result, and what wasn't run and why.
- Anything you found and left alone.

Don't commit. Offer it, and wait to be asked.
