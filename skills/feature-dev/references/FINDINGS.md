# Working review findings

`code-review` and `find-bugs` report; they never edit. This is what happens to
each finding afterward. `feature-dev` and `slice-builder` follow it in Phase 5,
and `fan-out` and `draft-plan` point here for work other agents built.

**A Critical or High finding that is real gets fixed. Only the user can leave one
open.** The context that wrote the code can fix a finding, but it can't be the one
that dismisses it.

## 1. Put every finding on one list

Take them from the reports as the agents returned them, not only from the summary
you wrote: `code-review`'s three axes, the `reviewer`, `find-bugs` or the
`bug-hunter`, and the **Bugs found** and **Concerns** that a `simplifier` or
`implementer` returned. A bug you notice yourself goes on it too.

- **Check each claim against the code, and keep it whichever way the check goes.**
  When your check says a Critical or High is wrong, that is a dispute for a fresh
  agent ([below](#a-dispute-goes-to-a-fresh-agent)). It never means leaving the
  finding out.
- **Merge duplicates.** Two reports of one cause are one entry, at the higher of
  the two severities.
- **Keep the severity it was reported with.** Lowering one from Critical or High
  is also a dispute. Raise one whenever the code shows it's worse.
- **Have the unrated ones rated by a fresh agent.** Bugs found and Concerns come
  without a severity, so they go into the first review's brief, word for word, for
  an answer on each. One that turns up later is rated by `find-bugs`'
  [levels](../../find-bugs/SKILL.md#4-verify-before-reporting), the higher when
  you're unsure. Closing it as false is then a dispute, whatever you rated it.
- **Settle what couldn't be verified.** An item under "Could not verify" that
  would be Critical or High if true counts as one until it's settled. Write the
  test or run the check that settles it. Where the answer is that there's no bug,
  that is a dispute like any other. One you can't settle here goes to the user,
  with what would settle it.

## 2. Critical and High

Work these first, before anything smaller. Each one ends in a fix or in one of
these reasons:

| Reason | What it takes | Who decides |
| --- | --- | --- |
| **It isn't real, or it's rated too high** | A test or command whose result shows it, or the `file:line` of the guard that stops it | A fresh agent ([below](#a-dispute-goes-to-a-fresh-agent)) |
| **It was there before, and this change neither exposes nor worsens it** | The same failure shown on the starting commit, and no new path to it in the diff | The user: fix it now, or separately |
| **The fix needs a decision that isn't yours** — a schema, a public contract, a dependency, an acceptance criterion | The options, what each costs, and the one you recommend | The user |
| **The risk is accepted** | What can happen, to whom, and what triggers it, in plain words | The user |

A risk the repository had already accepted before this change never reaches the
list: both skills drop it when they read the security model. A line this change
added to that model accepts nothing.

**These are not reasons:** it's unlikely; it can be a follow-up; the diff is over
budget; the code is behind a flag that is off; the tests pass; the reviewer called
the finding inferred. When the fix is large, that is a decision to put to the
user, not a reason to skip it.

### Fix it

1. **Reproduce it first.** Write the failing test, from the reviewer's probe where
   there is one, and watch it fail. Where no test can reach it, such as a
   deployment setting, use the cheapest check that fails now and will pass after,
   and say which. A race is pinned the way `tdd`'s
   [ASYNC.md](../../tdd/references/ASYNC.md) describes.
2. **Fix the cause where it lives**, not the one input the finding named.
3. **Look for the same mistake elsewhere in the change**: the other endpoints, the
   other queries, the sibling branch. Fix each one test-first too. The same
   mistake in code this change didn't touch is its own entry, usually one that was
   there before.
4. **Recheck** ([step 4](#4-recheck-the-fixes)).

### A dispute goes to a fresh agent

Dispatch the `reviewer` agent, or `bug-hunter` for a security finding. Give it the
finding as reported, the scope, and the test or command to rerun. Don't say which
answer you expect, or that anyone doubts it: an agent told that a finding is false
tends to agree.

**Ask for one line per finding, under Coverage: real, false, or can't tell, with
the severity and the evidence.** Those agents report what they find, so without
that line a false finding is just missing, and missing reads like cleared. A
finding the report doesn't answer is still open.

- **Real:** fix it, at the severity it gives.
- **False, with evidence that you can check:** close the entry and keep that
  evidence for the report.
- **Can't tell:** the entry stays open and goes to the user.

Several disputes go in one dispatch per agent type. When a recheck is due too, put
both in the same brief, and send the two agents together where both are needed,
each with every finding. In a shared brief:

- **Point at the code as it was reviewed.** Save a copy of the files a finding
  names outside the repository before you fix anything, and say the line numbers
  refer to it. Otherwise "false" may only mean "fixed since".
- **Ask the same of every finding:** real, false, or can't tell in the reviewed
  version, and present or gone in the current one. Give each one a test or command
  to run. A finding that is asked something different, or comes without a test,
  shows which one you doubt.

## 3. Everything else

- **A missing or wrong Spec requirement, or a firm Standards breach: fix it,** or
  show from the spec or the documented standard why the finding is wrong. A Spec
  finding means the code and the acceptance criteria disagree. Decide which is
  wrong before touching either, and changing a criterion is the user's call.
- **An untested requirement: add the test.** The code and the spec agree and only
  the test is missing. Add its line to the test list and close it the way `tdd`'s
  [TEST-LIST.md](../../tdd/references/TEST-LIST.md#a-line-found-uncovered-after-the-code-exists)
  describes: the test, then a red earned by breaking the code it pins, then green.
  A test that fails on its first run found a missing behavior, which is a Defect
  fixed test-first.
- **Medium and Low Defects: fix them, test-first.** Each is a real bug on a
  narrower path. That no criterion named its edge case is why the review had to
  find it, not a reason to leave it. Leave one only when it's a false positive or
  its fix reaches into code the change merely sits beside. When the fix needs a
  small choice the repository has no convention for, such as which error to
  return, make it and say so in the report. If the fixes push the diff past the
  budget, make [LEANNESS.md](LEANNESS.md#when-it-runs-over)'s three-way call; the
  budget is advisory, and it never outranks a known bug.
- **Anything else non-blocking: fix it when it's worth fixing, which is the
  default.** That covers a judgment-call Standards finding, a nit, and scope creep
  nobody asked for (delete it, unless the user adds it to the criteria). It's
  worth fixing when the fix stays inside code this change wrote or changed and you
  can name what it buys: a sibling's convention matched, duplication removed, a
  name a reader would misread. `simplify-code` applies these against the green
  tests. Leave one only for a reason you can name:
  - the fix reaches into code the change merely sits beside
  - it adds a capability no criterion asked for, or pushes the diff past budget
  - the divergence from a sibling is a deliberate improvement; say why
  - the cure would cost clarity, the overshoot LEANNESS.md names
  - it's taste, with nothing concrete behind it

  "Non-blocking" describes the verdict. It isn't a reason.
- **What no edit resolves: put it to the user.** A Long-term impact flag (a second
  reviewer, or an ADR), a "Missing standard" candidate, a Needs discussion
  verdict. Raise it before the commit, then carry it into the commit body and the
  report's key decisions.

A finding below High that you leave because its fix reaches past the change is a
follow-up. Name it in the report instead of widening the diff.

## 4. Recheck the fixes

Fixes are written last, by the context that made the mistake. **After any Critical
or High fix, a fresh agent checks it.** Dispatch the `reviewer`, or `bug-hunter`
for a security finding, and both when the list held both kinds. Do it once, after
every fix on the list is in and its tests are green, so one pass covers them all.
The brief carries:

- the scope as commands, as for the first review
- each Critical and High finding as it was reported, and the test that now pins it
- the ask: is each one gone, on every path that reaches it, and did a fix break
  anything near it? One line per finding under Coverage, as for a dispute

Leave out your account of how you fixed it. Edit nothing while it runs.

A finding that is still there, or a new one, goes back on the list. **Two rounds on
your own at most,** not counting a dispatch that only settled disputes. What the
second leaves open at Critical or High goes to the user, because a third attempt
usually means the design is wrong rather than the patch. A fix the user then asks
for gets one recheck of its own.

A later edit that touches a rechecked fix, such as a cleanup, a budget cut, or the
repair of a red closing run, undoes the recheck. Run it again for that fix, once,
outside the two rounds. Report a Medium or Low that this last recheck finds there
instead of fixing it, or the rechecks never end. A Critical or High fix that no
fresh agent has checked in its final form is still open, and holds the commit.

## 5. Hold the commit

**No commit while a Critical or High, or an unsettled item that would be one, is
open and the user hasn't decided it.** Put them all in one message, each with what
goes wrong, what triggers it, the options, and your recommendation. Send it once
the rechecks are done and before the closing test run, since an answer can change
the tree. Never leave it for the summary after the commit.

Where the work is already committed, as with branches `fan-out` merged, the same
hold falls on what comes next: don't call it done, push it, or build on it.

Where nobody can be asked, as inside an agent, leave the work uncommitted and
return the open finding first in the report.

When the user accepts a risk, write what they accepted into the commit body, and
offer `security-model` to record it, so the next review doesn't raise it again.

## 6. Report

One line for each Critical and High, whatever became of it, and for each item that
might have been one and couldn't be settled:

| Finding | Severity | Outcome |
| --- | --- | --- |
| Any member can read another account's invoices, `invoices.rb:42` | Critical | Fixed; pinned by "refuses another account's invoice"; recheck clean |
| Coupon applied twice on retry, `redeem.rb:18` | High | Not real: the unique index refuses the second row; confirmed by a fresh reviewer |
| Export times out above 50,000 rows, `export.rb:7` | High | There before this change; you chose to fix it separately |

For the rest, give counts of what was fixed, and name each one left with its
reason. Where no Critical or High was found, say so in one line.
