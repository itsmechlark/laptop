---
name: fan-out
description: Decompose a task into 2+ independent sub-problems and dispatch one agent per problem in parallel. Use when you face multiple failures across different subsystems, several unrelated investigations, or any workload that splits into pieces with no shared state. Covers prompt crafting, worktree isolation, and result integration.
argument-hint: "[description of the work to decompose]"
---

# Fan-Out

Split a task into independent sub-problems, dispatch one agent per problem concurrently, then integrate what comes back and verify it yourself.

Work to decompose: `$ARGUMENTS`. Empty means whatever workload the conversation already has on the table.

**One agent per independent problem domain.** Agents inherit nothing from your session, so each prompt has to stand alone — and nothing an agent claims is verified until you verify it.

## When to use this skill

- 2+ failures across different test files, subsystems, or services with unrelated root causes
- Several investigations that need nothing from each other
- Parallel research into alternatives, kept independent so they don't converge on one answer
- Any workload that splits into pieces with no shared state
- Not for related failures where fixing one may fix the others — investigate together, then fan out only what stays independent
- Not for exploratory debugging: if you can't name the pieces, you can't partition them. Diagnose first with `root-cause`, then fan out the causes that turn out independent
- Not for work that needs the whole system state held in one head
- Not for small work: writing the prompt, integrating the result, and verifying it is a fixed cost per agent, so a handful of five-minute fixes lands sooner done serially
- Not for a feature that hasn't been broken down yet — `slice` finds the pieces, and slices are normally *sequenced*; fan out only over the ones waiting on nothing unshipped
- Not for writing the task briefs themselves — `draft-plan` turns one agreed slice into tasks with the interfaces each one consumes and produces, which is what makes them safe to run concurrently. This skill partitions and dispatches; it does not author what it sends
- Not for handing the current conversation off to a single background agent to finish — that's `agent-handoff`; fan-out is for splitting *new* work across several

## Workflows

### 1. Partition the work

Every domain must be:

- **Self-contained** — solvable without knowing what the other agents find
- **Non-overlapping** — no two agents touch the same files, or they run in separate worktrees
- **Statable in a paragraph** — goal and constraints, with no hand-waving left in them

Two problems sharing state, a dependency, or a file belong to one agent, not two.

**Write the partition down** — domain, agent type, the agent's name (step 3), and what it owes you. That list is what you integrate against; results arrive at different times, so a domain nobody reported on is otherwise invisible.

### 2. Write self-contained prompts

An agent starts with zero context, so "fix the bug we were looking at" fails — it has never looked at anything. Each prompt carries a one-sentence goal, the context **pasted in** (error output, file paths, test names — pasted, never referenced), the scope boundaries — what not to touch, and what not to do at all — and what to return, in the same shape for every agent in the fan-out.

Template, the mandatory constraints, quality checklist, and the prompt failure modes worth recognizing: [PROMPTS.md](references/PROMPTS.md).

### 3. Dispatch concurrently

**Issue every agent call in a single response.** Calls made together run in parallel; one call per response runs them in series and buys nothing.

Choose each agent's type by role from whatever the host offers — a general-purpose agent for a problem that still needs investigating before it can be fixed, a read-only explorer for search and investigation, a review-oriented one for reading code rather than changing it. This payload ships role agents for the common cases: `implementer` and `slice-builder` build, `explainer` maps code read-only, and `reviewer` and `bug-hunter` read a diff. When the roster is unfamiliar, general-purpose is the safe default; an agent that inherits your conversation is almost never what fan-out wants, since a clean slate is the point.

**To choose between the two builders, ask whether you are handing over a whole agreed slice that has no `draft-plan` plan.** Yes: `slice-builder`, and its branch becomes that slice's pull request. Anything smaller, a standalone fix included: `implementer`, and reviewing and finishing the work stays with you.

| | `implementer` | `slice-builder` |
| --- | --- | --- |
| Send it | One task of a `draft-plan` plan, one layer of a split slice, or a fix whose cause is known | One whole slice from an `accepted` slice list, waiting on nothing unmerged |
| The design | Settled in your brief: goal, interfaces, criteria | The slice's criteria and spec; it explores the code and works out the rest |
| Review | None. You review the combined work | Always: fresh agents simplify, review, and bug-hunt it, and it fixes what they find before committing. No brief turns that off, and wanting less review is no reason to send a slice to `implementer` |
| The branch | Cut from yours, and you bring it back in. A fix that ships alone is cut from the default branch and stays its own | Cut from the default branch, and never merged with the others |
| Cost | One agent | At least four, and a longer run |

A slice that already has a `draft-plan` plan goes out as its tasks, one `implementer` each. Neither builder fits these:

- **A failure nobody can explain yet** — `root-cause`, or a general-purpose agent to investigate it
- **A design still open** — settle it with the user first
- **A slice that waits on an unmerged one, or a single slice while the user is there to answer questions** — build it in this session with `feature-dev`; read its `SKILL.md`

**Name every agent after its domain, not its role.** Several agents of one type are otherwise listed by the type alone — five rows of `slice-builder` — and nobody can tell which is stuck, which finished, or which result belongs to which domain. Where the host lets a dispatch carry a name and a short label (Claude Code's Agent tool takes `name` and `description`), set both — the name only from the main conversation, and only for an agent type that cannot dispatch agents of its own, as the last two paragraphs here explain:

- **name** — a short slug built from the domain: the agent's branch name when it has one of its own (`proj-12-feat-guest-search`), else a few words from the goal (`abort-timing`). It must differ from every agent still running, not just this fan-out's. It is the address for any follow-up message, so record it in the partition list. Claude Code accepts letters, digits, `-` and `_`, starting with a letter or digit, up to 64 characters.
- **label** — three to five words, role then domain: `Build slice: guest search`, `Fix abort timing tests`. Shorten a long slice title rather than overrun it.

With Claude Code's agent teams enabled, a named dispatch launches a teammate rather than a subagent. A teammate keeps the definition's `tools` and body but skips its `skills` preload. This payload's agents survive that, since each body names the `SKILL.md` to read when a skill isn't in context. An agent you wrote that leans on the preload alone should go out unnamed.

**An agent type that can dispatch agents of its own goes out labeled, never named, even from the main conversation.** That is any type whose tools include the Agent tool: here `slice-builder`, plus Claude Code's built-in `general-purpose`, `claude`, and `fork`, and a dispatch that gives no type, which defaults to `general-purpose`. Everything a teammate dispatches belongs to the session's lead, unnamed subagents included: a named `slice-builder`'s simplifier, reviewer, and bug-hunter reported to the main conversation, and the builder sat waiting for reports that never reached it. Unnamed, it runs as a plain subagent and their reports come back to it. Address a follow-up to it by the agent ID its dispatch returned, and record that ID in the partition list in place of a name. A Claude Code hook denies a name on each of those types; one you define with the Agent tool needs adding to it. Types that cannot dispatch — `implementer`, `reviewer`, `bug-hunter`, `explainer`, `Explore` — keep their names.

**Running inside an agent — a subagent or teammate — label only, never name.** A teammate reports to the session's lead, not to the agent that spawned it, so a named dispatch's report bypasses you and you wait for one that never comes. A Claude Code hook denies the name there. `slice-builder` labels its reviewers after its slice for the same reason.

Agents that only **read** files share one checkout safely. The moment an agent *runs* something — the test suite, a build, a formatter, a generator — it writes to the tree (`tmp/`, `log/`, coverage output), binds ports, and touches the dev database, so two of those collide with no source edit between them. Isolate them exactly like agents that **edit files**, which always need a worktree each even when the files differ: [WORKTREES.md](references/WORKTREES.md).

### 4. Integrate and verify

1. **Read every result**, against the partition list from step 1. Synthesize across them and resolve contradictions before acting on any single one.
2. **Merge the editing agents' branches** into the branch you recorded before dispatch, after confirming you are on it — see [WORKTREES.md](references/WORKTREES.md). Branches from `slice-builder` are the exception: each slice ships as its own pull request off the default branch, so leave them unmerged. Each was reviewed and verified inside its agent; check its report's Verification and Review sections instead of running steps 3 and 4 over a combined state that doesn't exist. Step 5 still applies: an open Critical or High a builder returns goes to the user before its work is committed or pushed.
3. **Verify the combined state**, not each agent's slice: the full test suite, linter, and type-checks (AGENTS.md §4, *Definition of Done*). Where the suite is too slow or needs CI, `tdd`'s [SUITE-SCOPE.md](../tdd/references/SUITE-SCOPE.md) says what to run here and how to report the rest.
4. **Run `code-review` over the combined diff**, with `find-bugs` wherever its Defects axis calls for the hunt. Cross-agent problems — duplicated helpers, contradictory assumptions, a shared contract two agents changed differently — are invisible to each agent alone.
5. **Close every finding, the agents' own Concerns included,** by `feature-dev`'s [FINDINGS.md](../feature-dev/references/FINDINGS.md). A real Critical or High gets fixed and rechecked by a fresh agent, and only the user can leave one open. Until then the work isn't done, and nothing is pushed or built on it.

## Gotchas

- **Fan-out is not a substitute for understanding.** If you can't partition the problem, you don't yet understand it well enough to dispatch it. Investigate first, dispatch second — a bad partition costs more than working serially.

- **Agents can be confidently wrong.** A summary saying "fixed" is a claim, not a result. Require the command and its output in the report, then run the tests and read the diff yourself; never pass an agent's verdict on as your own.

- **Paste the evidence, don't point at it.** "The failing tests" and "the file we changed" resolve to nothing in a fresh session. Anything the agent needs to locate the problem goes in the prompt verbatim.

- **Hand over the evidence, never your conclusion.** An agent sent to investigate or review and told what you suspect comes back agreeing — it searches for confirmation, and its agreement then reads as independent corroboration. Give it the error output, the diff, the document; leave out the hypothesis, the suspected file, and "I think it's the cache". When you need a hypothesis tested, say so outright and ask for the evidence against it as well as for it.

- **Independent domains still share the files nobody owns.** Lockfiles, `db/schema.rb`, migration timestamps, locale files, and barrel exports conflict on merge even when no source file overlaps. Name them in the constraints: one designated agent may touch them, or none may and you make the change yourself after merging.

- **Keep the base commit still.** Base agent branches on your current branch, not the default branch — from the default branch they drag unrelated divergence into the merge. `slice-builder` branches are the exception, since you never merge them. And don't rebase, amend, or force-push that base while agents are out: their branches then point at a commit that no longer exists, and every merge becomes a conflict you can't attribute.

- **Don't use the Agent tool's own `isolation: "worktree"` option.** It branches from the default branch instead of yours, skips the config linking in `git-worktree`, and names each worktree and branch `agent-<id>`. A `PreToolUse` hook in Claude Code denies it, and `implementer` and `slice-builder` refuse to build in such a worktree. Create the worktrees with `git-worktree` before dispatch, and give every agent its worktree's absolute path and branch in its prompt.

- **An agent that doesn't commit strands its work.** Its changes sit in a worktree nobody merges. The prompt must say to commit on its branch before finishing.

- **Don't synthesize before every result is in.** A partial synthesis reads exactly like a complete one, to you as much as to the user. Wait for the last agent, or say explicitly which domain is still outstanding. Wait the way the host delivers results — end your turn where each report arrives as a notification, call the host's wait tool where it has one — never in a `sleep`, polling, or output-file watchdog loop, which holds your turn open and delays the very report it waits for.

- **Diminishing returns past ~5 agents.** Every agent is one more result to read, integrate, and verify. A fan-out that keeps growing is usually partitioned too finely.

## Troubleshooting

- **Two branches conflict on merge** — the partition wasn't clean. Resolve by hand and understand both intents; taking either agent's version wholesale discards work whose absence nothing will fail on.

- **An agent failed or came back inconclusive** — investigate that domain yourself. Re-dispatching the same prompt repeats the same failure; you now know more about the problem than the prompt did.

- **An agent reports success but there's nothing to merge** — it never committed. Before removing anything, `cd` into its worktree in its own call and commit there with bare git commands; `git -C <worktree-path> commit` fails on a lock file in a worktree the sandbox keeps read-only.

- **A worktree won't remove** — you're inside it, so `cd` back to the main checkout first. If `git worktree remove` then fails with `Operation not permitted`, the sandbox keeps `.git/worktrees` read-only: hand the user the command.

- **An agent went well outside its scope** — the prompt stated what was in scope but not what was off-limits. Revert, add the boundary, dispatch again.

## References

Read these when you reach that step, not upfront.

- [PROMPTS.md](references/PROMPTS.md) — prompt anatomy, a fill-in template, the constraints every prompt must carry, the quality checklist, and the mistake-to-fix table
- [WORKTREES.md](references/WORKTREES.md) — when isolation is required, preparing one worktree per agent, the extra prompt instructions, merging back, and cleanup

## Attribution

- [obra/superpowers](https://github.com/obra/superpowers/tree/main/skills/dispatching-parallel-agents) - dispatching-parallel-agents, MIT
