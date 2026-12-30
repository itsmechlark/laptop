---
name: root-cause
description: Find out why something is broken, slow, leaking, or giving wrong results — reproduce the failure, narrow the cause with evidence from running code instead of guesses from reading it, and trace it back to where the system first went wrong rather than where the error surfaced. Covers exceptions, wrong results, regressions, flaky or order-dependent tests, hangs, leaks, and slowdowns. Produces a cited diagnosis and a reproduction that fails today, then picks the fix's route from the cause, with tdd taking product behavior only. Use for "why is this failing", "debug this", "find the root cause", "track down this error", "this test is flaky", "it worked last week", "why did this get slow", a request to fix an error nobody can explain yet, or when a second fix has failed the same way. Not for a behavior bug whose cause is already known, which is tdd's alone.
argument-hint: "[symptom — an error, a failing test, a ticket, or \"slow since the upgrade\"]"
---

# Root cause

Find out why something is broken, and prove it, before anyone changes code to fix it. The deliverable is a diagnosis with evidence and a reproduction that fails today. A behavior fix goes through `tdd`, which turns that reproduction into its first red test; [step 6](#6-report-the-diagnosis) says where the other kinds go. When the user asked for a fix, that handoff happens straight away; when they asked why, it waits for their decision.

Symptom: `$ARGUMENTS` — empty means ask what is broken, and where it was seen.

**Every link in the diagnosis traces to something that ran.** A diagnosis built from reading code sounds equally convincing whether or not it is true. A change that "might help" is a hypothesis, not a fix, and it doesn't ship.

## When to use this skill

- An error, exception, or wrong result whose cause isn't already known
- A regression — "it worked last week", "it broke after the upgrade"
- A flaky or order-dependent test, a hang, a memory leak, or a slowdown
- Two fixes built on the same assumption have failed the same check
- Not for hunting unreported defects in a change — that adversarial pass is `find-bugs`
- Not for explaining how working code behaves — that is `explain`
- Not for writing a behavior fix once the cause is known — hand the reproduction to `tdd`

## Workflows

### 1. Pin the symptom

Write one sentence each for the expected behavior, the actual behavior, and where it was observed: environment, version or SHA, input, and user or tenant when it matters. Collect the raw evidence — the full error with its stack, the log lines around it, the failing test's output, the ticket. Work from the verbatim text: a paraphrased error loses the frame that locates it.

When the report is too thin to reproduce, ask the reporter for the specific missing fact (which account, which build, which request), never for "more details".

### 2. Reproduce it yourself

Reproduce on the surface where it was reported — the request, the CLI, the job, the browser — before reading much code. Ask the user to reproduce only after you have driven that surface as far as it goes, and say what you could not reach.

When it won't reproduce directly:

- **Tighten the conditions.** Same data, same versions, same config and flags, same order of operations.
- **Synthesize the trigger.** Seed the bad state, pin the clock, replay the payload, force the timeout.
- **Loop it.** A failure that shows once in twenty runs needs a loop that counts. Record the seed and the test order; the failure rate is your before number.

Shrink the reproduction to the smallest input that still fails. It is the most valuable thing this skill produces: keep it as a script or command outside the working tree, so it can become the failing test later.

Probes run against local or disposable environments only — never production or a shared system holding real data — and nothing destructive. Production evidence is read, never poked: the error tracker, logs, traces, and metrics.

**This skill edits the working tree, but only temporarily.** Instrumentation and the change that confirms a cause are edits to real files. Before the first one, save what the tree holds now: `git diff > "$TMPDIR/before.patch"`, `git diff --staged > "$TMPDIR/before-staged.patch"`, the list from `git status --porcelain --untracked-files=all`, and a copy of any untracked file you are about to edit, since no diff shows a change to one.

When the tree carries the user's uncommitted work you'd be editing over, investigate in a scratch worktree through `git-worktree` instead. **First ask whether the bug needs that work.** After "I just changed this and it broke" it does, and a new worktree holds only commits, so the failure vanishes there.

Cut the worktree from this checkout's `HEAD`, not the default branch, or the user's unmerged commits go missing too: `git branch <scratch> HEAD`, then have `git-worktree` check that branch out. A subagent that can't create one asks its caller for it. If creating it moved your session inside, leave it in place first (in Claude Code, `ExitWorktree` with `keep`), since an isolated session refuses the pipeline below. Then copy the work across from the root of the original checkout, which you leave alone:

```sh
git diff --binary HEAD > "$TMPDIR/uncommitted.patch" &&
  git -C <scratch-worktree> apply --allow-empty "$TMPDIR/uncommitted.patch" &&
  git ls-files -z --others --exclude-standard | tar --null -T - -cf - | tar -xf - -C <scratch-worktree>
```

If the patch doesn't apply, stop: the worktree was cut from the wrong commit. Reproduce the failure there before changing anything. Never restore files with `git checkout` or `git restore` to clean up: on a dirty tree that discards the user's work along with yours.

### 3. Narrow the cause with evidence

List the candidate causes. Each round, run the check that rules out the most of what remains, and cross candidates off on what it shows:

- **Bisect history** when a known-good version exists: `git bisect run <reproduction>`, with the reproduction script outside the tree so every checkout runs the same one. Bisect checks out other commits, so run it in a scratch worktree whenever the tree holds uncommitted work. For a flaky reproduction, make the script loop and pass only after N clean runs, or bisect lands on noise.
- **Bisect inputs** — halve the data set, the config diff, the batch of dependency bumps.
- **Instrument the boundary.** Log or break at a point where the state is still right and one where it is already wrong, then move the two together. Read what the program actually holds rather than what the code implies it holds.
- **Read the history for intent.** `git log -S`, `git blame`, and the linked PR say why the code is shaped this way; code that looks wrong for no reason usually had one.
- **Capture the live signal** for a hang, leak, or spin: a CPU profile, a heap snapshot, a thread dump, a query log. Use a profiler that runs inside the process, or attach only to a process started in the same shell call: a sandbox hides processes the agent didn't start, and on macOS the external profilers that attach anywhere need root. [MEASURING.md](references/MEASURING.md) names which tools work where. Reduce the artifact to the hot function, the retainer chain, or the query that ran N times. Parse a large artifact in a subagent and keep only the reduced finding here.

Stop when one cause survives and its mechanism is shown: changing that one thing makes the reproduction pass, and restoring it makes it fail again. Then revert every edit you made — the speculative changes, the instrumentation, and the change that confirmed the cause. The diagnosis ships no code; the fix is a separate step, routed by the table in step 6.

### 4. Trace to the root, not the surface

The line where the error surfaced is rarely where the system went wrong. Walk back to the first place the code did something it should not have, or failed to handle a state it should have handled. Then ask: **is the state that triggered it legitimate?**

- **Legitimate** — an empty list, a nil the API documents, a timeout, a retry delivering twice. The bug is where the code failed to handle it, and the fix belongs there.
- **Should never exist** — a check where it surfaced hides the bug. Find what produced the state. Guards, retries, rescues, clamped values, and `|| default` are how a bug gets hidden instead of fixed.

Then search for the same fault elsewhere: the same pattern, the same assumption made by other callers. The fix covers the pattern, not the one instance that got reported.

### 5. When fixes keep failing, attack the premise

Two fixes that share one assumption have failed the same check: stop fixing. Write the assumption down as one sentence, and find an observation that would come out differently if it were false. Make that observation. Look at how the failures are distributed — which inputs, which workers, which order, which time of day — not only at how large they are. When the evidence contradicts the premise, look for what the failures share that it didn't predict; if one part always lands on the losing side, the fix changes what puts it there rather than adding a mechanism that cleans up after it. No third fix until the premise has been tested.

### 6. Report the diagnosis

```markdown
## Root cause: [symptom, one line]

**Cause:** [one sentence] — `path/to/file.rb:42`

### Reproduction
[command or script] — prints today: [verbatim output, trimmed]; expected: [what it should print]

### Mechanism
1. [trigger] → [each step to the symptom, cited: file:line, log line, or artifact path]
- Inferred, not observed: [any link you could not run — or "none"]

### Ruled out
- [hypothesis] — [the evidence that eliminated it]

### Same fault elsewhere
[locations with the same pattern — or "searched for <pattern>; none"]

### Fix direction
[where the fix belongs and why there; the guard that would only hide it, when one is tempting]

### Earlier signal
[the cheap, always-on signal — a log field, an assertion, a metric — that would have shown this at first look; "none needed" when the symptom already pointed at the cause]
```

Before reporting, confirm the tree is back to where it started: `git status --porcelain --untracked-files=all` lists the same files as the snapshot from step 2, `git diff` and `git diff --staged` match the two saved patches, and each untracked file you copied is unchanged. Anything else is an edit of yours still in place — revert it by hand, hunk by hunk.

Then hand off by what the user asked for. Asked why: stop at the report; whether to fix, and when, is their call. Asked for a fix: the decision is made, so go on without a stop in between. Where the cause sits decides how:

| The cause is in | Fix it by |
| --- | --- |
| Product behavior, including a race a flaky test exposed | Carrying the reproduction into `tdd` as its first failing test |
| The test itself — leaked state, a dependence on order, a wait on the clock | Fixing the test, not the product. The reproduction is the red: the recorded seed and order, or the loop that failed N times in M. The same command, run as many times, is the green. Never loosen an assertion, add a retry, or skip it |
| Cost — a slowdown, a query that grows with the data | Adding the failing case to the performance suite when the repository has one, then fixing until it passes. Without one, keep the behavior tests green, report before and after numbers that pass [MEASURING.md](references/MEASURING.md), and propose a suite separately. A timing or query count never goes into a unit or integration test |
| Configuration or environment | Changing the setting where the repository owns it, then rerunning the original reproduction. A setting on a shared or deployed system is the user's to change: name it and the value |

When the investigation taught something durable about the codebase, `lore` is where that note goes.

### Slowdowns

A slowdown is a bug whose symptom is a number, and numbers mislead in ways an exception cannot: a cache, a no-op, an untuned baseline, or noise between runs. Run the same workflow, but vet every measurement against [MEASURING.md](references/MEASURING.md) before narrowing from it and again before reporting it.

## Gotchas

- **Never fix what you have not reproduced.** "It doesn't happen any more" cannot be told apart from "it didn't happen this run".
- **Passing unit tests do not prove the bug is gone.** Verify on the surface of the original reproduction. A pass on another surface, or an inconclusive run, is reported as such.
- **Flaky is not random.** Ordering, time, shared state, concurrency, and resource limits explain most of it. Record the seed and the order before rerunning, or the next pass destroys the evidence.
- **Don't widen into a refactor.** The diagnosis names where the fix belongs; restructuring the module is a separate change with its own review.
- **Large artifacts flood the context.** A profile, a heap snapshot, or a 10,000-line log goes to a subagent that returns the reduced finding.

## Troubleshooting

| Issue | Solution |
| --- | --- |
| Won't reproduce locally | Diff the environment: versions, config, flags, data shape. Reproduce in a container matching production — under a sandbox the container CLI can't reach its daemon, so give the user the exact command to run in their own terminal and work from its output. Failing that, gather more read-only production evidence and report the cause as unconfirmed. |
| Reproduces only in production | Read the error tracker, logs, and traces. When they can't settle it, propose the log field or metric that would, and report the gap — never probe production. |
| `git bisect` blames an unrelated commit | The reproduction is flaky. Loop it inside the bisect script and require N clean runs before a commit counts as good. |
| Two hypotheses both explain the evidence | Find an observation they predict differently and make it before choosing. |
| Several unrelated failures at once | Split them by independent cause and investigate each separately — in parallel through `fan-out` when they share no state. |

## References

- [MEASURING.md](references/MEASURING.md) — the seven questions to answer before trusting, reporting, or acting on a performance number. Read it whenever the symptom is a slowdown, a regression in a benchmark, or a claimed speedup.

## Attribution

- [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/poteto-mode/playbooks) - pstack bug-fix and runtime-forensics playbooks, MIT
- [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/principle-fix-root-causes) - pstack principle-fix-root-causes, MIT
- [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/principle-attack-the-premise) - pstack principle-attack-the-premise, MIT
- [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills/benchmark-checklist) - pstack benchmark-checklist, MIT
