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

If the user asks you to skip the questions and just produce the slices, draft them — then mark every assumption you had to invent, and hand it back for correction rather than presenting it as settled.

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

**Look for the document this work comes from before asking anything.** Use the one the user names. Otherwise look for a PRD in `docs/prds/`, then in `~/.agents/prds/` among those whose `metadata.repo` is this repository. Look the same way in `slices/` and `specs/` for a list or index spec that already covers this work: a list means a re-cut rather than a second list, and an index spec's decisions bind every slice. Anything you found yourself is a candidate, so ask whether this work is that document's before relying on it. Skip a `superseded` one for the successor it names. An `accepted` PRD already answers who this is for and what done looks like, in words the user agreed to, so confirm its answers in a sentence and ask only about what it leaves open. Its **Out of scope** bounds the cut, and its open questions (`Q1`, `Q2`, …) stay the user's to answer. A `draft` PRD was never agreed, so none of that holds yet: use it to make the questions specific, and still ask them.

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

Past one slice, the list is a file from its first cut. Write it to the path [step 4](#4-capture-the-list-before-it-evaporates) settles with `metadata.status: draft`, tell the user where it is, and revise that file as the sequence, gaps, and deferrals below are answered.

Format every slice as a job story: **When** [situation], **I want** [what], **so** [outcome].

```markdown
## [ID] — [Short name]

When [specific situation], I want [what they need to do]
so [the outcome that matters to them].

**Ships when:** [observable behavior — what a user can do, not what the code does].

### Acceptance criteria

- [ ] [happy path]
- [ ] [edge case or boundary]
- [ ] [error state, if applicable]

**Depends on:** [an earlier slice whose behavior must already be live, or "none"].
**Shares files with:** [a sibling slice that edits the same files, and the plan — stack, serialize, or re-cut — when a repo makes this knowable; omit otherwise].
**Risk / learning:** [what this slice tests or de-risks, or "low risk"].
**Spec:** [the `name` of the spec written for this slice; added when that spec exists, omitted before].
**Landed:** [the pull request and merge commit, e.g. `#209 (27646f61)`; added when the slice merges, omitted before].
```

`[ID]` is `S` and a whole number — `S1`, `S2` — unique within the list and written exactly as a spec cites it: `metadata.part-of: slice/<list-name>#S1`. The first cut numbers the slices in list order. A slice added later takes the number after the highest ever used, wherever the sequence puts it. No other letter and no dotted sub-number (`S4.1`): a slice split in a re-cut gives its pieces fresh numbers. It is never renumbered after a re-cut, and the ID of a slice that was dropped is not given to a new one. A list already filed under another prefix (`M1`, `N2`) keeps it, and a slice added to it continues that prefix, since every spec's `part-of` cites the IDs it has. Where that prefix is a letter another document uses, listed next (`C1`, `Q1`), cite its slices qualified, `slice/<list-name>#Q1`, everywhere outside the list itself. The same shape numbers the documents around the list, one letter per kind of item: a PRD's requirements `P` and open questions `Q` (`draft-prd`); a spec's user stories `U`, decisions `D`, open questions `Q`, and discovery checks `C` (`draft-spec`); a plan's tasks `T` (`draft-plan`). A `D` number is not an ADR number. Every spec numbers from `D1`, so a bare number is unambiguous only where one document could have assigned it. Write it bare in the document that assigns it, and as a slice ID anywhere whose `part-of` names this list. Qualify it everywhere else: `slice/<list-name>#S2`, `spec/<index-name>#D3`, `prd/<name>#P1`.

`Spec:` is a locator and nothing else: the spec's `name`, with no clause after it saying what the spec refines, widens, or reframes. That is the spec's to say, and a sentence about it here is a second copy that goes stale when the spec changes. It is added when the spec is confirmed, as a pointer — not a re-cut — so it does not supersede an `accepted` list. Filing a spec never copies its detail into the entry: the spec carries its own acceptance criteria and is ticked there. The entry gains a criterion only when the spec changed what the slice delivers to someone, written at the entry's altitude.

`Landed:` is where a slice's status lives — the merge, as a locator, once it happens. Ticks say what was verified; `Landed:` says where it went in. Neither the entry nor the list carries a prose account of progress.

`Ships when:` is the demonstration — the one path you'd show someone to prove the slice is live. The criteria are everything that has to hold for that to be true, including the boundaries and failures nobody demos. Three placeholders is not a quota: write as many as the behavior has, and no speculative ones.

**Criteria stay at the slice's altitude.** Each names something a user, operator, or reviewer can observe — what is refused, what persists, what a second attempt gets — never the mechanism that makes it so. A criterion that names a function, hook, trigger, lock mode, file, or test file is a spec's acceptance criterion, not a slice's. Past about eight criteria, check whether the slice is two, or whether its criteria have dropped into implementation; the detail belongs in the spec, where the slice's `Spec:` line points. A slice with no spec yet leaves the detail out; when it matters enough to keep, `draft-spec` writes the spec that holds it.

**A criterion is verifiable at merge, or it is a release gate.** A check only a physical device, a real third-party service, real mail, or a deployed environment can settle cannot be ticked when the slice lands, so it never sits among the slice's criteria. Record it under the list's `## Release Gates`, opening with the slice's ID; the slice is done when its criteria are ticked, and the gate stays open until the release clears it. A gate is cleared by deleting its entry once the user confirms the check passed where it had to run; the evidence goes wherever the release records its checks, never under the entry. The list reaches `done` only when its last gate is gone.

`Depends on:` records **sequence, not coupling** — an earlier slice whose shipped behavior this one builds on. If a slice only makes sense once a *later* slice ships too, they aren't two slices; merge them.

`Depends on:` is about *what ships when*, not *which files change* — and a slice can pass both tests, wait on nothing, and still collide at the merge. Two slices that could ship in either order but edit the same file — one runtime module, a shared config, the migration chain — conflict the moment the second opens its PR. When a repository is in front of you, compare the files each `Depends on: none` slice will touch; where two overlap, record it as **Shares files with:** on both and pick the remedy now — **stack** the second on the first, **serialize** them and rebase the second once the first lands, or **re-cut** so a single slice owns the shared file. A fan whose every slice edits the same core file is a fan on paper and a queue at the merge.

Filled-in examples of every field: [EXAMPLES.md](references/EXAMPLES.md).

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

A sequence agreed in conversation dies with it, and it's the artifact the next two weeks run on. Past one slice, it is written as a Markdown file, job stories verbatim so the criteria survive. Take the first path that applies:

1. The path the user named.
2. `docs/slices/<YYYYMMDDHHMMSS>-<kebab-slug>.md` in the repository the feature belongs to, when `docs/slices/` already exists there.
3. `~/.agents/slices/<YYYYMMDDHHMMSS>-<kebab-slug>.md`.

Never create a directory for the purpose, since a repository opts in by already having somewhere for this. Ask when you can't tell which repository the feature belongs to: the session isn't inside one, the work spans several, or it seems to belong to a different one from the session's. When the conversation already names the repository, use it without asking. Ask too when the destination is missing or refuses the write. In plan mode, which blocks the write by design, state the path and write the file right after exiting. When a draft for the same work is already at the destination, revise it rather than starting a second. Skip the file only when the user says they want the list in the conversation alone. Never put the draft in a temp or scratch directory, the parent of the repository, or anywhere else as a stand-in: a draft is not a temporary file, whatever the host says about where those go.

Don't export copies either. A request for a file to attach, share, or review in another tool is met by this file's absolute path, committed or not, even when it says not to rely on local paths. Copy it only to a destination the user names; a saved note that mentions one doesn't count.

Once the user agrees the sequence, flip the file to `status: accepted`; if they drop it, offer to delete the draft. Never commit it unasked.

Take the timestamp from `date +%Y%m%d%H%M%S`, never from memory. When the work is related to a ticket or GitHub issue, prefix the slug with the lowercased key or `gh-<number>` — e.g. `proj-482-teammate-invites` — and record it in `metadata.tickets`. Name the list for the feature: no ordinal, slice ID (`s2`, or an older list's `q8`), or roadmap number (`r4-1-`) anywhere in the slug or the frontmatter `name`, at the start or the end — `questionnaire-completion`, not `r4-1-questionnaire-completion`. An index spec inherits that `name`, so a number here spreads to it; a `metadata.topic` chosen here, with no roadmap document or PRD to copy it from, follows the same rule. The slice IDs and any roadmap number stay inside the list, in its entries and its body. A list already filed under a numbered name keeps it, since every spec's `part-of` cites it — the rule in lore's `KINDS.md` binds new names only. A list filed at the global root carries `metadata.repo`, the repository's name. Where the repository keeps roadmap documents that carry a `name`, the list carries `metadata.part-of: roadmap/<name>` for the one it delivers and takes that document's `topic`. One slice sharpened in three questions needs no file: say what you'd write, and let them decide.

The file opens with the frontmatter block every artifact in this chain carries, so the specs and plans written under these slices join back to it by `metadata.topic` — the shape, and the two rules bounding it, are in [EXAMPLES.md](references/EXAMPLES.md). Say once, under the title, that where a spec exists for a slice it holds the detail behind that slice's criteria, as acceptance criteria of its own; the entries then carry no per-entry caveat. A list written before these rules is not rewritten to meet them: an edit that touches one of its sections moves that section's content to its home, and leaves the rest.

**The list holds a fixed set of sections**, in this order: the title with an intro of at most three sentences, the slices, `## Sequence`, an optional `## Traceability`, then `## Release Gates`, `## Known Gaps`, and `## Deferred`. `## Sequence` may open with a table of the preferred build order, then gives the dependency edges that bind, the rationale, and the serialization `Shares files with:` forces. `## Traceability` maps the PRD's requirements and the index spec's decisions to the slices that carry them: a `P` or `D` number, a short name, the `S` numbers, and never the rule's text. The table's intro names the PRD and the index spec once by `name`, so the rows can use the numbers bare. A `P` number no slice carries, or a slice no `P` number reaches, is a question for the owner, not a row to leave out. A brief written without `P` numbers is cited by its own section numbers, not renumbered. [EXAMPLES.md](references/EXAMPLES.md#traceability) has the shape. Nothing else goes in. Design the slices share makes a design document, and in a list it turns the list into a second spec. It goes in the list's index spec, which shares the list's name and which the intro names in one sentence: `draft-spec` writes it ([its template](../draft-spec/references/TEMPLATE.md#the-index-spec)), and each slice's spec keeps `part-of: slice/<list-name>#<id>` and cites it. Where each kind of content goes:

| Content | Home |
| --- | --- |
| Decisions every slice inherits, numbered `D1`, `D2`, … | Index spec, `### Decisions every slice inherits`; a behavior one slice delivers is in that slice's criteria |
| A baseline of the code the list was cut from, and what changed since | Index spec `## Evidence`, re-pinned rather than appended to; a slice's own claims go in its spec's Evidence |
| Coordination with other initiatives, shared files, numbering claimed at merge | Index spec, `### Coordination with other work` |
| Migration and data policy every slice follows | Index spec, `### Data and migration policy` |
| How each slice is built and verified | The repository's definition of done; anything list-specific in the index spec's `### Construction and verification` |
| Implementation discovery and work needing separate authorization | The slice's spec, under Further Notes; the index spec's Further Notes for a slice with no spec yet |
| A deployed-environment inventory, pilot readiness, a device or real-service check | `## Release Gates` |
| A risk register | Each slice's `Risk / learning:` line, or a Known Gap once the user accepts it |
| ADRs to write | `### Documents this changes` in the spec that makes the decision — the index spec's for a decision every slice inherits |
| Open product decisions | Asked, not written. Once settled, into the slice's criteria or its spec |
| Planning state, acceptance and approval records | `metadata.status`, the ticks, `Landed:` and the commit history |

**State is structured, never narrated.** `metadata.status`, the ticks, and each slice's `Landed:` line are the whole record of progress. A "current state" paragraph, dated progress notes, and owner decisions recorded in the list all go stale on the next merge, and keeping them in step becomes work of its own. A roadmap or index that mentions the work links the list rather than restating where it stands.

Where the user named release gates, gaps, or deferrals, the file closes with `## Release Gates`, `## Known Gaps`, and `## Deferred` after the last slice. A spec written under one of these slices puts its own gates, gaps, and deferrals here too instead of in the spec, so the list is the one place to read what the work ships without. An entry about one slice opens with that slice's ID in bold; entries take no number of their own, so that ID names the slice, not the entry. Omit a heading with nothing under it, and never write `None`.

**An entry is one or two sentences in outcome language** — what someone can still hit, or what is still wanted, and why it ships anyway. It carries no dates, no record of who accepted it when, and no mechanism; the spec explains the mechanism and the commit history dates the decision. A verification nobody has run yet is not a gap: it is a release gate.

**An entry that something in this same list handles is removed, not linked, whichever was written first.** Entry and slice written together: the entry is never written. Entry first: it leaves in the same edit that adds the slice, including a gap that a spec appended under a slice that has already shipped. A deferred item cut into a slice gets a fresh ID and leaves Deferred, and a gap a new slice closes leaves Known Gaps; the new slice's own text carries where it came from. A shipped slice's gap is not a record to keep next to its fix, and `Addressed by:` pointing at `slice/<this list>#<id>` is the mistake. `Addressed by:` is for a handler outside the list, a spec filed under no slice in it or a slice in another list: a locator with nothing after it, for the same reason `Spec:` is, added once that document exists, on an entry that stays. Appending entries or links, and deleting an entry its own list now handles, is not a re-cut, so it doesn't supersede an `accepted` list; adding the slice is a re-cut and follows the status rules for one. The same holds in the other direction: a new list that handles an entry recorded in another local document adds the one `Addressed by:` line there, and the confirmation names that second file. Entry shape and filled-in examples: [EXAMPLES.md](references/EXAMPLES.md#release-gates-known-gaps-and-deferred).

This step files nothing and specs nothing. Putting the list on a tracker is an outward-facing write and a separate yes: ask where it goes, keep the dependency order, and say the count before creating anything. `triage` works those items once they exist, and is user-invoked, so read and follow its `SKILL.md`. `draft-spec` writes slice one up properly when a contractor or an unattended agent has to work it cold.

## Handing a slice off

Once the sequence is settled, `tdd` turns one slice's acceptance criteria, and the spec decisions behind them, into a test list and a red-green-refactor cycle — one slice at a time, in the order you just justified.

`fan-out` can put a slice per agent, but only across slices waiting on nothing unshipped — `Depends on: none`, or naming only slices already landed with every criterion ticked — **and** touching disjoint files. Two ways this bites: parallelizing a slice that builds on one still unshipped turns a sequencing decision into a merge conflict, and parallelizing two slices that edit the same files does the same even when neither depends on the other — the **Shares files with:** note is what catches the second case before dispatch.

`accepted` records that the list is agreed, not that building may start. Dispatch only the slices the user has asked you to build, by name; a slice's spec being `accepted` doesn't authorize its build either. Then the `slice-builder` agent builds one such slice per worktree: it explores, builds test-first, has fresh agents review the work, fixes the findings, and commits without pushing — or, where the sandbox keeps its worktree's git state read-only, hands the commit back for you to make there, as it always does a branch rename. Create each worktree with `git-worktree` before dispatch, never with the Agent tool's `isolation: "worktree"` option: cut it from the freshly fetched default branch, on a branch named for what its slice delivers to `git-commit`'s convention (ticket key first when the slice has one, never the slice ID or roadmap number), link its local config, and pass its absolute path and branch in the agent's brief, and treat each branch as its own pull request. Unlike `fan-out`'s usual partitions, slices are not merged into one branch. Their status flips and criteria ticks stay with you, once each slice lands.

For the whole chain rather than the build alone — explore, sharpen, build test-first, review, commit — that's `feature-dev`, which calls this skill as its shaping phase. Read and follow its `SKILL.md`, or tell the user to invoke it themselves.

## Re-slicing after something shipped

The common case is not a blank page. A slice shipped, or a build ran over its scope, and the rest of the list is now in question. Work the remainder, not the whole thing again:

- **Don't re-ask the skeleton question.** It's answered — something is live. The question now is what the next most valuable thing is *given* what users are doing with it.
- **Start from what shipping taught.** "What did you learn that you didn't know when we cut these?" is the whole re-entry interview when the answer is substantive, and one question is often all it takes.
- **Mark the shipped slice done.** For each criterion that was verified, change `- [ ]` to `- [x]`, and add its `Landed:` line. When every criterion in a slice is checked, the slice is done — say so plainly. Its release gates stay open under `## Release Gates` and don't hold the slice back. When every slice is done and no release gate remains, set `metadata.status: done`. A tick is the evidence's pointer, not its container: what was run and how it came out belongs in the pull request, not under the criterion.
- **Re-run [the two tests](#2-shape-the-slices) on every remaining slice.** A shipped slice turns `Depends on:` entries into satisfied ones, which can free two slices to run in parallel — or expose one that was only shippable as part of the piece that already went out.
- **Revisit Release Gates, Known Gaps and Deferred.** Shipping shows whether a gate has been run, whether a gap bit anyone, and whether a deferral still matters. Ask about each open gate; clear the ones the user confirms passed. Cut what is now wanted, a deferral or a gap, into a slice and remove its entry in that same edit, even when the gap belongs to a slice that already shipped; delete what nobody wants, saying why.
- **Delete slices the feedback killed.** A slice nobody wants any more is not a slice to reshape. Say it's gone and why, so it doesn't reappear next quarter as an obligation.
- **Scope discovered mid-build re-cuts the remainder.** When a build overran because the slice was really two, the fix is to ship the smaller piece and re-cut what's left — never to append the overflow to the end of the list, which quietly grows the sequence past the point anyone still believes it. Overflow that is wanted but not now goes under Deferred, outside the sequence.

## Gotchas

- **Reject horizontal slices.** "Build the database layer" or "set up the API" delivers nothing a user can touch. A layer isn't a slice, however much work it is.

- **"It's just one thing" is almost always wrong.** Push back. Most features hide two or three independently shippable pieces.

- **Past about five slices, check whether you sliced by task rather than by value.** A build order — model, then endpoint, then UI — masquerades as a slice list; collapse that and cut vertically again. It's a prompt to re-read the list against [the two tests](#2-shape-the-slices), not a cap: a quarter-sized epic can hold more, and if every entry passes both, the count is fine.

- **Every slice depending on the one before it is the same tell.** Real slices fan out from the skeleton; a single chain is a plan of work wearing job-story clothes.

- **A clean fan can still collide at the merge.** Independent-by-value is not independent-by-file. Slices that fan out from the skeleton but all edit the same core module, config, or migration chain ship in any order yet conflict when the second opens its PR — the `Depends on: none` was honest and the merge still broke. Record the overlap as **Shares files with:** and choose stack, serialize, or re-cut; don't discover it when the second PR won't merge.

- **A stack's layers are horizontal slices, and that's fine — for a stack.** `gh-stack` teaches `models <- api <- frontend`, precisely the cut this skill rejects, because a stack orders *review* within one shippable thing and nothing mid-stack ships. So neither direction converts: a stack's layer names are not a slice list, and this sequence is not a stack — `Depends on:` means the earlier slice is already live, so the next one is a fresh PR off the default branch, not a branch layered on an open one.

- **Don't confuse technical risk with user value.** The riskiest assumption should often ship first even when it isn't the most valuable, because it de-risks everything that follows.

- **A default-off flag is what makes an unfinished feature shippable, but flipping it isn't a slice.** Behavior-changing work ships dark and is enabled incrementally (AGENTS.md §5, *Safe rollout, feature flags & migrations*), so an early slice's visible value is often visible-with-the-flag-on, to a pilot group. Say which in `Ships when:`, or nobody can verify it.

- **Expand, backfill, and contract are steps inside a slice, not slices.** A migration nobody can see is the horizontal slice above in a costume; the schema change ships with the behavior that uses it.

- **A closing "prove it all" slice is a horizontal slice.** A last slice that audits, hardens, or end-to-end tests what the others built ships nothing a user can touch; each slice's tests, redaction, and verification ship inside it. A journey test across slices belongs to the slice that completes the journey. If the user keeps the audit slice anyway, record the risk in one line and move on, as with any cut they've overruled.

- **Acceptance criteria that say "it works" say nothing.** Every criterion must be verifiable by someone who's never seen the feature.

- **The slice list is not a second spec.** The tell is a sentence like "where this list and a spec differ, the spec is correct and the list is fixed to match": two copies of one requirement, kept in step by hand. It happens when each new spec's detail is copied up into its slice's criteria, or proof is attached under each tick. Keep criteria at [the slice's altitude](#3-sequence-and-hand-back), and let the spec carry and tick its own.

- **The list is not a build journal.** Discovery findings, review rounds, owner decisions, test runs, and compliance reports appended to the list grow it with every merge and go stale with the next. Decisions go in ADRs, run evidence in the pull request, and what the build taught in a `lore` note. A slice whose design changed gets its spec amended, and the list changes only where what the slice delivers changed.

- **Don't race to the deliverable format.** The questions in [Shape the slices](#2-shape-the-slices) are where the work happens; a filled-in template with unexamined answers is worth nothing.

- **Never answer your own questions from what you read in the codebase.** Grounding tells you what exists; it tells you nothing about who needs this or what done looks like. Slices derived from the code describe the code, and the acceptance criteria then assert your assumptions instead of the user's needs. When the user asks what you'd do, that is different: answer with your pick and the one reason from what you read, then hand the decision back.

- **Deferred is not where slices go to avoid the two tests.** A wanted piece that can ship alone is a slice, sequenced; one nobody wants is deleted, with the reason ([Re-slicing](#re-slicing-after-something-shipped)). Deferred holds only what is wanted and not yet cut, which carries no order and no commitment.

- **A gap you spotted is a question, not an entry.** Known Gaps and Deferred record what the user accepted and postponed; an entry you supplied reads as their decision. Ask, then write what they said.

## Troubleshooting

| Issue | Solution |
| --- | --- |
| The user insists the whole feature is one slice | Ask what they'd ship if the deadline halved. If an answer exists, so does a smaller slice. |
| Every answer is "we need all of it" | It is being cut along the wrong axis. Ask by workflow step, by user, or by input instead, never by layer ([INTERVIEW.md](references/INTERVIEW.md#if-it-wont-cut-change-the-axis)). |
| Everything genuinely depends on everything | Usually the skeleton is missing. Find the thinnest path through all the layers, make that slice one, and re-test the rest against it. |
| Nothing is shippable until a compliance, contract, or launch date clears | That gates the release, not the slices. Slice as normal, ship behind the flag, and record the gate under `## Release Gates`. |
| A criterion can only be confirmed on a physical device, against a real third-party service, or in a deployed environment | It can't be ticked at merge, so it's a release gate, not a criterion. Move it to `## Release Gates` under the slice's ID, and keep in the slice what a test can show at merge — usually the same behavior against a double. |
| The list has grown long enough that nobody reads it whole | Count what isn't a slice: sections outside [the fixed set](#4-capture-the-list-before-it-evaporates), criteria that name mechanisms, prose state, long gap entries. Move each to its home — index spec, slice spec, ADR, pull request — rather than trimming words. |
| A slice is only visible to an internal user or an operator | Still a slice — they're a user. Say which one in the job story, so "ships when" stays verifiable. |
| A slice is blocked on another team, a vendor, or an API nobody has written yet | `Depends on:` covers your own sequence, not theirs. It isn't shippable on its own until that lands, so either cut a slice against a stub or fixture that ships real behavior to a narrower audience, or sequence it last and name the external dependency as the risk. |
| The user rejects a cut you've pushed twice | It's their call. Record the slice as they want it, note the risk you see in one line, and move on — a third round spends the session's goodwill and doesn't change the outcome. |
| The user wants estimates | Out of scope here. Sequencing answers "what first"; sizing is a separate conversation. |
| The feature is a pure refactor with no user-visible change | There are no value slices to cut. Sequence it by risk instead, and use `codebase-design` to place the seams. |
| The conversation keeps reopening what to build | The approach isn't settled, so there's nothing to slice yet. Route to `brainstorming` (read and follow its `SKILL.md`) and come back with a design. |
| The slices are agreed but nobody can pick one up cold | A captured list is a record, not a brief. `draft-spec` writes one slice up so an agent or a contractor can work from it, and `draft-plan` goes one further into tasks and file paths when the implementer won't be able to ask anything. |
| A shipped slice made the rest of the list wrong | Expected. Re-cut the remainder against what shipping taught — [Re-slicing after something shipped](#re-slicing-after-something-shipped) — rather than starting the epic over. |

## References

Read these when you need them, not upfront.

- [INTERVIEW.md](references/INTERVIEW.md) — wording the questions so every cut is the user's: what breaks without a behavior, the cut test, the guardrails no cut removes, changing the axis when nothing cuts, recommending when asked, and job-story craft
- [EXAMPLES.md](references/EXAMPLES.md) — one epic sliced end to end with its sequencing rationale, one small feature sharpened into a single job story, a build order caught pretending to be a slice list, criteria pulled back to the slice's altitude, and the Release Gates, Known Gaps and Deferred sections that close a list, with their `Addressed by:` links

## Attribution

- [thoughtbot/rails-consultant](https://github.com/thoughtbot/rails-consultant/tree/main/skills/slice) - slice, MIT
- [thoughtbot/the-process](https://github.com/thoughtbot/the-process/tree/main/skills/slice) - slice, MIT
- Alistair Cockburn, *Crystal Clear* — the walking skeleton
- Alan Klement, "Replacing the User Story with the Job Story" — job stories
