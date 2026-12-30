---
name: slice
description: Break a feature into independently shippable slices — split an epic into stories, sharpen a story into a job story, or scope work for incremental delivery. Use when asked to break down a feature, slice an epic, split work into stories, write job stories, decide what to ship first, or re-cut the remaining slices after one has shipped or overrun its scope. Not for building a slice once it is defined, not for writing the task-by-task implementation plan inside one already cut, and not for deciding what to build while the approach is still open.
argument-hint: "[feature description]"
---

# Feature slicing

Cut a feature into pieces that each ship on their own and each deliver something a user can see.

Feature to slice: `$ARGUMENTS`. If nothing came with the invocation, open with: **"What are you building? Describe the feature or capability — big or small."**

**This is a thinking tool, not a generator.** Lead the user to define the work through questions instead of filling it in for them. A slice list they didn't argue their way to is a list they won't follow.

**Be collaborative and rigorous at once.** Push back when a slice is too big, too vague, or not end-to-end. Agreeing with a bad slice is the failure mode, not conflict.

**It ends at the slice list.** No code, no tests, no tickets. The handoffs below take it from there.

If the user asks you to skip the questions and just produce the slices, draft them — then mark every assumption you had to invent ([how](references/LIST-FILE.md#unanswered-questions)), and hand it back for correction rather than presenting it as settled.

## When to use this skill

- Breaking a feature or epic into smaller pieces: "cut this into things we can ship weekly"
- Scoping or sharpening a story before anyone starts work
- Deciding what ships first, or in what order
- Writing job stories for a feature
- Naming the increments for something that has to ship incrementally behind a flag
- Re-cutting what's left of a sequence after a slice shipped, or after one overran its scope
- Not for building a slice once it's defined — that's `tdd`, or `feature-dev` for the whole chain
- Not for items already filed on an issue tracker — `triage` works those
- Not for writing the work up as a single spec document — that's `draft-spec`
- Not for cutting one slice into implementation tasks with file paths and steps — that's `draft-plan`, which runs after a spec and only when the implementer can't come back and ask. Tasks are review-sized steps inside a slice, so a task list is the build order this skill's [Gotchas](#gotchas) refuse to accept as a slice list
- Not for deciding *what* to build while the approach is still open — `brainstorming` comes first, and its architectural path hands the approved design here
- Not for stating the problem the feature exists to solve — `draft-prd` writes that for the product team, and a feature with no agreed problem behind it has nothing to slice toward
- Not for estimating, prioritizing a backlog, or splitting a large source file

`brainstorming`, `triage`, and `feature-dev` are all user-invoke-only, so the Skill tool refuses them. Route to any of the three by reading and following the target's `SKILL.md`, or by telling the user to invoke it themselves.

## Workflows

Run this as a conversation. Wait for the user's answers at each step before moving on. How to word the questions so each cut is the user's — asking what breaks without a behavior, the cut test, the guardrails, changing the axis, job-story craft — is in [INTERVIEW.md](references/INTERVIEW.md).

### 1. Understand the work

**Look for the document this work comes from before asking anything.** Use the one the user names. Otherwise look for a PRD in `docs/prds/`, then in `~/.agents/prds/` among those whose `metadata.repo` is this repository. Look the same way in `slices/` and `specs/` for a list or index spec that already covers this work: a list means a re-cut rather than a second list, and an index spec's decisions bind every slice. Anything you found yourself is a candidate, so ask whether this work is that document's before relying on it. Skip a `superseded` one for the successor it names, and ask before reviving a `dropped` one. A `done` list is finished, so new work starts a new list. An `accepted` PRD already answers who this is for and what done looks like, in words the user agreed to, so confirm its answers in a sentence and ask only about what it leaves open. Its **Out of scope** bounds the cut, and its open questions (`Q1`, `Q2`, …) stay the user's to answer. A `draft` PRD was never agreed, so none of that holds yet: use it to make the questions specific, and still ask them.

Once the feature is known, ask conversationally — not as a form:

- **Who is this for, specifically?** Not "users" — which person, in which moment, with which need.
- **What does done look like?** When this ships, what can that person do that they can't today?
- **What's the part you're least sure about**, technically or in terms of what the user actually needs?

Listen for: vagueness about the user (the scope isn't understood yet), vagueness about done (it will expand), and whatever they flag as uncertain (that's where the risk lives). If an answer is vague, ask one follow-up before moving on. Don't slice work you don't understand.

**When there's a repository in front of you, spend a few minutes in it first.** What already exists decides which slice is actually the smallest: half of a proposed skeleton is often already built, and an existing seam makes a different cut cheaper. It also shows which files each candidate slice will touch — how you catch two independent-by-value slices that edit the same code before the merge does. Read the feature's neighbors and any glossary (`GLOSSARY.md` or `CONTEXT.md`), and use the project's own words. Check the rejection knowledge bases too — the repo's `.out-of-scope/` and `~/.agents/out-of-scope/` — because a slice of something already declined needs that reasoning answered before it is cut, not after. Then tell the user in three to five lines what you found — what already exists, the closest pattern, what's missing — before the next question: a misreading caught here costs one reply, and one caught after the cut costs the cut. Skip all this when you arrived from a workflow that already mapped the codebase. Either way this is grounding only — what you find makes the questions specific and never answers them (see [Gotchas](#gotchas)).

**Where the repository keeps a roadmap document for this work, read it before cutting.** When it marks requirements accepted or proposed, cut only from the accepted ones and take the rest, or a missing one, back to whoever accepts them. When it marks nothing, the user's agreement is the acceptance.

**Move on when** you can name the person, the moment they're in, and what they'll be able to do that they can't today. Short of that, ask again.

### 2. Shape the slices

Take one of two paths based on the feature's size, decided by putting the feature *as stated* through the two tests below: if the whole thing ships on its own and one person can see the value, it's a single slice. **When it's a close call, take the large-feature path.** Sharpening an epic into one job story fails quietly — twelve acceptance criteria and nobody notices — while asking the minimum-value question about something already small costs one exchange and collapses back to a single slice. Don't announce which path you took: "this is an epic, so we'll do the breakdown" invites the user to defend the size instead of exploring it. When a caller has already made the size call and handed you one slice, take it — the tie-break is for an undecided feature, not permission to re-open someone else's ruling.

**The small-feature path** — it's already one slice, so sharpen it into a job story:

- "Walk me through the last time this came up — what was going on?"
- "What was the problem in that moment?" If they name a piece of UI, ask what it would get them.
- "What gets worse if we don't build this?"
- "How would you know this is done — something you could demonstrate in 30 seconds?"
- "Is this actually one thing, or are you sneaking two things in?"
- "Is there a simpler version that still solves the problem?"

Push on the acceptance criteria: happy path, edge cases, error states. Each behavior earns its criterion only by surviving the cut test — "if we shipped without it, could you still get the outcome?" — and the guardrails survive however thin the slice gets: data that could be lost or corrupted, an authorization boundary, and whatever makes `Ships when:` demonstrable ([INTERVIEW.md](references/INTERVIEW.md#guardrails)). If pushing reveals multiple slices, switch to the large-feature path.

**The large-feature path** — it holds several slices, so guide the user to find them.

Start with: **"What's the absolute minimum a user would need to get any value from this at all — the smallest thing that's real, not a prototype?"**

That's the walking skeleton. The principle: **cut vertically through the stack** — a thin path through every layer that delivers real behavior — never horizontally, which builds a whole layer with nothing usable on top.

Push on it:

- "Could a user actually do something with that, or is it just plumbing?"
- "If you shipped only that, what feedback could you get from a real user?"
- For each behavior in it: "If we shipped without that, could you still get any value?" — the cut test, which the skeleton faces first.

Then work outward:

- "What's the next most valuable thing to the user — not the next most obvious thing to build?"
- "What's the riskiest assumption? Should that be a slice?"
- "Is there anything here that only exists to support another feature? That's probably not a slice."
- "Which slices depend on each other, and which are actually independent?"

Validate each slice against **the two tests**:

1. **Can it ship on its own** — could it go to production with nothing after it? Building on behavior an earlier slice already shipped is fine; needing a *later* slice is not.
2. **Can a user or stakeholder see the value** — is this end-to-end, or just a layer?

A slice that fails either test is too big or isn't a slice. Worked examples of both paths, including a build order caught masquerading as a slice list: [EXAMPLES.md](references/EXAMPLES.md).

### 3. Sequence and hand back

Format every slice as a job story: **When** [situation], **I want** [what], **so** [outcome]. Under it go `Ships when:`, the acceptance criteria, `Depends on:`, and `Risk / learning:`. **Read [ENTRY.md](references/ENTRY.md) before writing the first one**, a single slice included: it has the template and the rules for every field. Three of them decide most of what goes in:

- **A criterion names what someone can observe,** never the function, file, or lock that makes it so. That detail is the spec's.
- **A criterion is verifiable at merge, or it is a release gate.** A check that needs a real device, a real service, or a deployed environment goes under `## Release Gates`.
- **Independent by value is not independent by file.** When a repository is in front of you, compare the files each `Depends on: none` slice will touch. Record an overlap as **Shares files with:** and choose now whether to stack, serialize, or re-cut, rather than finding out when the second PR won't merge.

Past one slice, the list is a file from its first cut. Write it as [step 4](#4-capture-the-list-before-it-evaporates) says with `metadata.status: draft`, tell the user where it is, and revise that file as the sequence, gaps, and deferrals below are answered.

**For multiple slices**, guide the sequencing:

- "What ships first — not what's easiest to build, but what delivers the most learning or value earliest?"
- "Which slice has the most technical risk, and is it early enough in the sequence?"
- "If you ran out of budget after two slices, which two would you want shipped?"

After the list, give a one-paragraph sequencing rationale.

**Then ask what the list knowingly leaves out** — once, after the sequence has settled, in the user's words rather than yours. Two kinds of answer come back, and they are kept apart:

- **Known Gaps** — something a shipped slice can't do that a user can still run into. "What will someone hit in the first week that this doesn't handle?" A guardrail the user chose to defer goes here too.
- **Deferred** — something the user wants that isn't cut into this list yet. "What did we leave off that you still want, just not now?"

A third kind comes from the criteria rather than the user's wish list: **Release Gates**, the checks that only a device, a real service, or a deployed environment can settle. Ask "which of these can only be proven once it's running for real?" and move what they name out of the criteria.

Record what they say and no more; a gap you noticed in the code is a question to put to them, not an entry (see [Gotchas](#gotchas)).

**Always close with:** "Look at your first slice. Is it actually the smallest thing that delivers real value — or did you sneak scope into it?" Wait for the answer; it is the last chance to catch a skeleton with scope hidden in it. After a multi-slice session, add one sentence on what the answer reveals about how they scope work.

### 4. Capture the list before it evaporates

A sequence agreed in conversation dies with it, and it's the artifact the next two weeks run on. Past one slice, it is written as a Markdown file, job stories verbatim so the criteria survive. **Read [LIST-FILE.md](references/LIST-FILE.md) before the first write and follow it in full**, whoever sent you to this step: it settles the file's name, its frontmatter, the fixed set of sections, and where everything else belongs. For the location, take the first path that applies:

1. The path the user named.
2. `docs/slices/<YYYYMMDDHHMMSS>-<kebab-slug>.md` in the repository the feature belongs to, when `docs/slices/` already exists there.
3. `~/.agents/slices/<YYYYMMDDHHMMSS>-<kebab-slug>.md`.

Never create a directory for the purpose, since a repository opts in by already having somewhere for this. Ask when you can't tell which repository the feature belongs to: the session isn't inside one, the work spans several, or it seems to belong to a different one from the session's. When the conversation already names the repository, use it without asking. Ask too when the destination is missing or refuses the write. In plan mode, which blocks the write by design, state the path and write the file right after exiting. When a draft for the same work is already at the destination, revise it rather than starting a second. Skip the file only when the user says they want the list in the conversation alone. Never put the draft in a temp or scratch directory, the parent of the repository, or anywhere else as a stand-in: a draft is not a temporary file, whatever the host says about where those go.

Don't export copies either. A request for a file to attach, share, or review in another tool is met by this file's absolute path, committed or not, even when it says not to rely on local paths. Copy it only to a destination the user names; a saved note that mentions one doesn't count.

Once the user agrees the sequence and no `[Assumed: …]` mark is left, flip the file to `status: accepted`; if they drop it, offer to delete the draft. Never commit it unasked. One slice sharpened in three questions needs no file: say what you'd write, and let them decide.

This step files nothing and specs nothing. Putting the list on a tracker is an outward-facing write and a separate yes: ask where it goes, keep the dependency order, and say the count before creating anything. `triage` works those items once they exist, and is user-invoked, so read and follow its `SKILL.md`. `draft-spec` writes slice one up properly when a contractor or an unattended agent has to work it cold, and `draft-plan` goes one further into tasks and file paths when the implementer won't be able to ask anything.

## Handing a slice off

Once the sequence is settled, `tdd` turns one slice's acceptance criteria, and the spec decisions behind them, into a test list and a red-green-refactor cycle — one slice at a time, in the order you just justified.

`fan-out` can put a slice per agent, but only across slices waiting on nothing unshipped — `Depends on: none`, or naming only slices already landed with every criterion ticked — **and** touching disjoint files. Two ways this bites: parallelizing a slice that builds on one still unshipped turns a sequencing decision into a merge conflict, and parallelizing two slices that edit the same files does the same even when neither depends on the other — the **Shares files with:** note is what catches the second case before dispatch.

`accepted` records that the list is agreed, not that building may start. Dispatch only the slices the user has asked you to build, by name; a slice's spec being `accepted` doesn't authorize its build either. Then the `slice-builder` agent (not `implementer`, which builds one piece of a slice and returns it unreviewed) builds one such slice per worktree: it explores, builds test-first, has fresh agents review the work, fixes the findings, and commits without pushing — or, where the sandbox keeps its worktree's git state read-only, hands the commit back for you to make there, as it always does a branch rename. Work it returns as blocked by an open Critical or High isn't that case: put the finding to the user before committing. Create each worktree with `git-worktree` before dispatch, never with the Agent tool's `isolation: "worktree"` option: cut it from the freshly fetched default branch, on a branch named for what its slice delivers to `git-commit`'s convention (ticket key first when the slice has one, never the slice ID or roadmap number), link its local config, and pass its absolute path and branch in the agent's brief, with the test commands and scope (`tdd`'s [SUITE-SCOPE.md](../tdd/references/SUITE-SCOPE.md), when the suite is large) and a test database or port of its own where builders would share one, and treat each branch as its own pull request. Unlike `fan-out`'s usual partitions, slices are not merged into one branch. Their status flips and criteria ticks stay with you, once each slice lands.

For the whole chain rather than the build alone — explore, sharpen, build test-first, review, commit — that's `feature-dev`, which calls this skill as its shaping phase. Read and follow its `SKILL.md`, or tell the user to invoke it themselves.

## Re-slicing after something shipped

When a slice has shipped, or a build ran over its scope, work the remainder rather than the whole thing again. Read [RE-SLICING.md](references/RE-SLICING.md) first: it covers what to ask, marking the shipped slice done, re-testing what's left, and clearing gates, gaps, and deferrals. In an `accepted` list, a new or changed slice is agreed with the user before it is written, and a slice that has landed is never edited. Overflow from an overrun is re-cut, never tacked on as it stands.

## Gotchas

- **Reject horizontal slices.** "Build the database layer" or "set up the API" delivers nothing a user can touch. A layer isn't a slice, however much work it is. **Expand, backfill, and contract are steps inside a slice, not slices:** a migration nobody can see is the same cut in a costume, and the schema change ships with the behavior that uses it.
- **"It's just one thing" is almost always wrong.** Push back. Most features hide two or three independently shippable pieces.
- **Past about five slices, check whether you sliced by task rather than by value.** A build order — model, then endpoint, then UI — masquerades as a slice list; collapse that and cut vertically again. It's a prompt to re-read the list against [the two tests](#2-shape-the-slices), not a cap: a quarter-sized epic can hold more, and if every entry passes both, the count is fine. **Every slice depending on the one before it is the same tell.** Real slices fan out from the skeleton; a single chain is a plan of work wearing job-story clothes.
- **A stack's layers are horizontal slices, and that's fine — for a stack.** `gh-stack` teaches `models <- api <- frontend`, precisely the cut this skill rejects, because a stack orders *review* within one shippable thing and nothing mid-stack ships. So neither direction converts: a stack's layer names are not a slice list, and this sequence is not a stack — `Depends on:` means the earlier slice is already live, so the next one is a fresh PR off the default branch, not a branch layered on an open one.
- **Don't confuse technical risk with user value.** The riskiest assumption should often ship first even when it isn't the most valuable, because it de-risks everything that follows.
- **A default-off flag is what makes an unfinished feature shippable, but flipping it isn't a slice.** Behavior-changing work ships dark and is enabled incrementally (AGENTS.md §5, *Safe rollout, feature flags & migrations*), so an early slice's visible value is often visible-with-the-flag-on, to a pilot group. Say which in `Ships when:`, or nobody can verify it.
- **A closing "prove it all" slice is a horizontal slice.** A last slice that audits, hardens, or end-to-end tests what the others built ships nothing a user can touch; each slice's tests, redaction, and verification ship inside it. A journey test across slices belongs to the slice that completes the journey. If the user keeps the audit slice anyway, record the risk in one line and move on, as with any cut they've overruled.
- **Don't race to the deliverable format.** The questions in [Shape the slices](#2-shape-the-slices) are where the work happens; a filled-in template with unexamined answers is worth nothing.
- **Never answer your own questions from what you read in the codebase.** Grounding tells you what exists; it tells you nothing about who needs this or what done looks like. Slices derived from the code describe the code, and the acceptance criteria then assert your assumptions instead of the user's needs. When the user asks what you'd do, that is different: answer with your pick and the one reason from what you read, then hand the decision back.
- **A gap you spotted is a question, not an entry.** Known Gaps and Deferred record what the user accepted and postponed; an entry you supplied reads as their decision. Ask, then write what they said.

## Troubleshooting

When the conversation itself is stuck — "we need all of it", a cut rejected twice, a request for estimates, the approach reopening — see [INTERVIEW.md](references/INTERVIEW.md#when-the-conversation-is-stuck).

| Issue | Solution |
| --- | --- |
| Nothing is shippable until a compliance, contract, or launch date clears | That gates the release, not the slices. Slice as normal, ship behind the flag, and record the gate under `## Release Gates`. |
| A slice is only visible to an internal user or an operator | Still a slice — they're a user. Say which one in the job story, so "ships when" stays verifiable. |
| A slice is blocked on another team, a vendor, or an API nobody has written yet | `Depends on:` covers your own sequence, not theirs. It isn't shippable on its own until that lands, so either cut a slice against a stub or fixture that ships real behavior to a narrower audience, or sequence it last and name the external dependency as the risk. |
| The feature is a pure refactor with no user-visible change | There are no value slices to cut. Sequence it by risk instead, and use `codebase-design` to place the seams. |

## References

Read each at the step that names it, not upfront.

- [INTERVIEW.md](references/INTERVIEW.md) — wording the questions so every cut is the user's: what breaks without a behavior, the cut test, the guardrails no cut removes, changing the axis when nothing cuts, getting a stuck conversation moving, recommending when asked, and job-story craft
- [ENTRY.md](references/ENTRY.md) — the template for one slice and the rules for each field: IDs, `Ships when:`, criteria, dependencies and shared files, `Spec:` and `Landed:`
- [LIST-FILE.md](references/LIST-FILE.md) — the saved list: its name, frontmatter, and fixed sections, where everything else goes, and how gates, gaps, and deferrals are written and removed. Read it again before adding to an existing list
- [RE-SLICING.md](references/RE-SLICING.md) — working the remainder of a list after a slice shipped or a build overran
- [EXAMPLES.md](references/EXAMPLES.md) — one epic sliced end to end with its sequencing rationale, one small feature sharpened into a single job story, a build order caught pretending to be a slice list, criteria pulled back to the slice's altitude, and the Release Gates, Known Gaps and Deferred sections that close a list, with their `Addressed by:` links

## Attribution

- [thoughtbot/rails-consultant](https://github.com/thoughtbot/rails-consultant/tree/main/skills/slice) - slice, MIT
- [thoughtbot/the-process](https://github.com/thoughtbot/the-process/tree/main/skills/slice) - slice, MIT
- Alistair Cockburn, *Crystal Clear* — the walking skeleton
- Alan Klement, "Replacing the User Story with the Job Story" — job stories
