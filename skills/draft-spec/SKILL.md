---
name: draft-spec
description: Turn an already-settled conversation or approved design into a formal, agent-ready engineering spec for triage and implementation planning — user stories, implementation decisions, testing decisions, and scope. Use when asked to spec something out, write a discussion up as an issue, or formalize a design that has been agreed — including when an approved design is handed over ready to write up — or to amend an accepted spec because a decision in it changed. Synthesizes what is already decided, for the people who will build it; not for opening a requirements interview, and not for writing the product framing behind a request that has none.
argument-hint: "[feature, decision, or conversation to specify]"
---

# Draft spec

Write down a decision that has already been made, in a form another person or agent can implement without coming back to ask. This skill is synthesis, not an interview: everything it writes should be traceable to the conversation, the repository, or an explicit assumption it labels as one.

Subject: `$ARGUMENTS` — when the conversation settled several things, this names which one to write up. Empty means the conversation itself is the subject.

## When to use this skill

- The design is agreed and the user wants it in writing — a spec, an issue body, a ticket description a contractor or agent can pick up
- An upstream design conversation has produced an approved design that now needs formalizing
- A decision has to survive a handoff: to someone else, to an unattended agent, or to the user's own future self
- An accepted spec no longer matches what was decided, mid-build included — amend it by [step 6](#6-keep-it-current-once-accepted)
- Not for a first spec while the change is in flight — written over half-built code, it documents the guess rather than the decision
- Not to settle what is still open: pressure-testing a plan is `grilling`'s work, and choosing what to build at all is `brainstorming`'s
- Not for splitting work into shippable pieces (`slice`), working an item that already exists on a tracker (`triage`), or judging code against a spec that already exists (`code-review`, whose third axis is exactly that)
- Not for the task-by-task breakdown with file paths and steps — that's `draft-plan`, which argues from a finished spec and is written only when the implementer is cold. A spec that has to carry paths to be usable is being asked to do that skill's job
- Not for the product framing behind a request that never had any — the problem, who has it, and what would count as success are `draft-prd`'s, written for the product team and deliberately approach-free. This spec sits underneath one and describes how the agreed thing gets built

## Is it settled enough to write?

Run this before drafting anything. All three must hold:

1. **The outcome is stated, not implied.** You can say in one sentence what someone can do afterwards that they cannot do now, with no conditional in it.
2. **No rival option is still live.** Every "or maybe we could" in the conversation has a resolution you can point at — not a preference you would be supplying yourself.
3. **The boundary holds.** You can name something adjacent that is *out*, and the user would agree without thinking about it.

When one fails, say which, and name what is open — that sentence is more useful than a spec built over the gap. If the user wants the draft anyway after hearing it, write it, and mark every assumption you had to invent in **Further Notes** rather than letting it read as settled. Deeper ambiguity than one question can close is `grilling`'s to work through first — invoke it and let it run to a confirmed understanding, rather than opening the interview here.

## Workflow

### 1. Ground the spec in the repository

**Read the documents this spec sits under first.** They hold decisions already made, and a spec that misses one contradicts it without saying so. Look in the repository's `docs/slices/`, `docs/prds/`, and `docs/specs/`, then in the matching `~/.agents/` roots among files whose `metadata.repo` is this repository. One the user didn't name is a candidate, so include it in step 2's frame for them to confirm. Follow the `superseded-by` of a superseded one, and treat a `draft` as unsettled until the user confirms it.

- **The slice**, when this specs one: its whole entry, and the specs of the slices it depends on, whose contracts it has to meet
- **The index spec** the slice list's intro names, or with no list, the one this spec will sit under: its decisions and Acceptance Criteria bind this spec, which cites them instead of restating or reopening them
- **The PRD**: its requirements and Out of scope bound this spec, and an open question it still carries isn't yours to answer

Then read enough of the code to know what already exists before describing anything as new:

- The project's glossary (`GLOSSARY.md`, or an older `CONTEXT.md`) — use its vocabulary exactly, not a synonym you prefer
- Relevant ADRs — respect settled decisions, and surface a conflict rather than quietly overwriting one
- Existing behavior and similar features — never spec something the code already does
- The rejection knowledge bases — the repo's `.out-of-scope/` and `~/.agents/out-of-scope/`. A spec for something already declined needs the earlier reasoning answered, not ignored; surface the hit before drafting
- Test seams and prior art — prefer the highest seam already in use over inventing one

With no glossary, ADR, or prior art to lean on, don't manufacture a project-specific convention. New domain terms, or a vocabulary conflict the spec exposes, go to `domain-modeling` to settle in the glossary before drafting — a spec written in words the project hasn't agreed on gets re-litigated in review.

### 2. Confirm the frame, once

Before drafting, show the frame in a few lines and ask whether it matches: the **actors**, the **outcome** each one gets, and **where the behavior is verified**. Name seams by observable behavior, not by file — one high seam covering the user-visible contract, plus lower ones only where they expose independent behavior or make a failure diagnosable.

This is the only confirmation gate before the draft, and it is deliberately cheap: three lines the user can correct in one reply beats a 400-word spec built on a misread actor. Don't turn it into a requirements questionnaire. One targeted question is allowed when a missing answer genuinely blocks a defensible spec — ask it, and say what decision it changes.

**Settle the file's path in the same message**, because the draft is written there from its first line. Take the first that applies:

1. The path the user named.
2. `docs/specs/<YYYYMMDDHHMMSS>-<kebab-slug>.md` in the repository the spec is about, when `docs/specs/` already exists there.
3. `~/.agents/specs/<YYYYMMDDHHMMSS>-<kebab-slug>.md`, with `metadata.repo`.

Take the timestamp from `date +%Y%m%d%H%M%S`, never from memory. When the work is related to a ticket or GitHub issue, prefix the slug with the lowercased key or `gh-<number>` — e.g. `proj-482-teammate-invites` — and record it in `metadata.tickets`. Never put a roadmap number, the slice's ID, or any other ordinal anywhere in the slug or the frontmatter `name` (`invite-by-email`, not `s1-invite-by-email`, `invite-by-email-for-q8`, or `r4-1-invite-by-email`; an older list's own ID such as `q8` or `s1a` counts): they name what the spec delivers. Those numbers belong in the spec's content — `metadata.part-of`, the body's references to sibling slices, decisions, and PRD requirements by their `S`, `D`, and `P` numbers — where the reader has the documents that define them.

State the path rather than asking about it when one of these clearly applies. Ask when you can't tell which repository the spec is about: the session isn't inside one, the work spans several, or it seems to belong to a different one from the session's. When the conversation already names the repository, use it without asking. Ask too when the destination is missing or refuses the write. In plan mode, which blocks the write by design, state the path and write the file right after exiting. When a draft for the same work is already at the destination, revise it rather than starting a second. Skip the file only when the user says they want the spec in the conversation alone. Never put the draft in a temp or scratch directory, the parent of the repository, or anywhere else as a stand-in: a draft is not a temporary file, whatever the host says about where those go, and the user has to be able to open it.

Don't export copies either. A request for a file to attach, share, or review in another tool is met by this file's absolute path, committed or not, even when it says not to rely on local paths. Copy it only to a destination the user names; a saved note that mentions one doesn't count.

### 3. Synthesize, don't interview

The conversation, the repository, the glossary, the ADRs, and the confirmed frame are the source of truth. Preserve uncertainty honestly: unresolved choices go in **Further Notes**, not into a confident sentence. A limitation the conversation accepted goes in **Known Gaps** and work it postponed goes in **Deferred** — neither is an unresolved choice, and neither is out of scope. A check only a device, a real service, or a deployed environment can settle is a **Release Gate**. When the spec has a parent slice in a local slice list, all three belong in that list, not the spec. Keep what the user wants separate from how the code will do it, and on a product-facing tracker keep the narrative in outcome language with implementer detail confined to its own section (AGENTS.md §3, *Jira vs. Pull Requests — audience separation*).

### 4. Write the spec

Write the draft straight to the path from [step 2](#2-confirm-the-frame-once) with `metadata.status: draft`, and make every later revision in that file. Use the fixed template and keep its section order: [TEMPLATE.md](references/TEMPLATE.md), which also carries what belongs in each section and the self-check to run before showing the draft. Its Acceptance Criteria are the checklist the build ticks, so a spec under a slice never pushes its detail up into the slice's criteria; the slice keeps the outcomes. When the subject is the design a slice list's slices share — decisions every slice inherits, the code baseline, coordination with other work, migration policy, how each slice is verified — write the list's index spec instead, with the shape in [TEMPLATE.md](references/TEMPLATE.md#the-index-spec). It takes the list's `name` and `part-of: slice/<list-name>`, and specs for the list's slices still point at their slice and cite the index by name.

Then invoke `cold-read` on that file with the comprehension and reuse lenses. The spec is written for people who weren't in the conversation, and you are the one reader who was: a term the conversation defined, a decision it settled out loud, a "new" capability the code already has — none of them look missing from here. Fix what the read finds, contest what it gets wrong, and put the decisions it surfaces to the user alongside the draft — never into it as if settled.

### 5. Publish only where asked

Give the user the draft's full path and ask them to review it there. It stays `status: draft` until they confirm it; then flip it to `accepted` in place. Never commit it unasked. What confirmation unlocks — edits to a parent slice list, an existing tracker item, a new one — is [PUBLISHING.md](references/PUBLISHING.md). Assume no tracker, no project key, and no label vocabulary until you have read the real ones. A spec written for a slice carries `metadata.part-of: slice/<list-name>#<id>`, and once it is confirmed the slice's entry gets a bare `Spec: <name>` line — the link rules are in [TEMPLATE.md](references/TEMPLATE.md#the-frontmatter). A spec that handles a Known Gaps or Deferred entry recorded in another document gets linked from that entry the same way — [TEMPLATE.md](references/TEMPLATE.md#linking-a-gap-or-deferral-to-what-handles-it).

A user who wants the draft challenged rather than confirmed goes to `grilling`, which interviews a document claim by claim — what each one implies, where it is weak, what was weighed against it. Only when they ask for it. This is not the reopened interview [Gotchas](#gotchas) warns about: that one asks requirements questions instead of writing the spec, where this one questions a document that already exists. Running it unprompted turns synthesis back into an interview, just at the end rather than the start.

### 6. Keep it current once accepted

An accepted spec still changes, mid-build included: discovery contradicts an assumption, review finds a hole, the owner settles what Further Notes left open. Supersede it when the design is replaced, and otherwise amend it in place ([TEMPLATE.md](references/TEMPLATE.md#the-frontmatter)). `~/.agents/references/DOCUMENT-STATUS.md` has the steps: show the change and get a yes, rewrite the text, then date it and commit it ahead of the code when the accepted version is already on the default branch. **A spec that is `done` and merged is frozen,** so a change to what it shipped is a new spec. What the change displaces goes to its own home, never into the spec:

| What | Where it goes |
| --- | --- |
| A correction that is hard to reverse or surprising without context | An ADR (`domain-modeling`), cited from the amended text |
| What was run, with what result: tests, timings, scans, a compliance report | The pull request |
| What the build taught about the codebase | A `lore` note |
| A question discovery opened and hasn't closed | Further Notes, until it is answered |
| Acceptance, authorization, merge, closeout | `metadata.status` and the commit history |

A spec written before these rules is not rewritten to meet them. An amendment that touches one of its history sections moves that section's content to its home above, and leaves the rest.

## Gotchas

- **Don't reopen the interview.** The failure mode this skill exists to avoid is answering a request to write things down with a fresh round of requirements questions. If the conversation converged, the questions are already answered; if it didn't, say so (see [Is it settled enough to write?](#is-it-settled-enough-to-write)) instead of drafting around the gap one question at a time.

- **An invented detail is indistinguishable from a decided one once it's in the document.** Actors, edge-case behavior, API shapes, schema fields, rollout plans — a spec is read as authoritative by exactly the people who weren't in the conversation. Anything you supplied yourself belongs in **Further Notes**, labeled.

- **Known Gaps and Deferred hold what was accepted and postponed, not what you noticed.** A gap you spotted in the design is a question for the user, and a deferral you proposed is a scope decision made for them — both read as settled once written. Take them from the conversation; anything else goes to **Further Notes** as an open question. An entry the spec's own stories or decisions cover, or that its parent slice list already holds a slice for, is not a gap or a deferral at all — leave it out, or delete it from the list, rather than linking the spec or the list to itself.

- **A spec is the current decision, not the story of how it was reached.** Acceptance records, implementation records, dated owner decisions, discovery results, review rounds, and closeout reports appended to a spec make every later reader dig through history for what still holds — and the spec doubles in size during its own build. Rewrite the operative text and send the history where [step 6](#6-keep-it-current-once-accepted) points.

- **`accepted` is agreement, not authorization.** It records that the design was reviewed and agreed, and nothing more. Building waits for the user to ask for it. Don't restate that in the body either: the lifecycle already says it, and a repeated disclaimer is one more sentence to keep in step.

- **Past about 8,000 words, ask what else is in it.** A spec that long has usually absorbed a second slice, a task plan, or a build journal. Split the slice with `slice`, move the plan to `draft-plan`, and the journal per step 6, before adding more.

- **No file paths, diffs, or code snippets.** They are stale before the first commit and they turn a spec into a plan the implementer can't argue with. Claims about existing code go under **Evidence**, cited by symbol at a pinned commit, so a reader can check them without paths spreading through the decisions. The single exception is a compact type, state machine, reducer, or payload shape when the shape *is* the decision — include only the decision-rich part, and say it came from a prototype. When the implementer genuinely can't argue back — a cold subagent, one arm of a parallel dispatch, a contractor — that trade is worth making, and `draft-plan` makes it deliberately in a separate, disposable document rather than by loosening this rule here.

- **The spec fixes what to build, never how it splits into pull requests.** Decomposition into PRs is settled later, once the code makes the real boundaries visible; deciding it here freezes a guess about the codebase into a document people treat as agreed. When the spec reveals several independently shippable pieces, hand them to `slice` rather than sequencing them inline.

- **Never invent tracker vocabulary.** No assumed project key, label name, workflow status, or `ready-for-agent` decision. Those are real state in someone else's system — resolve them against the tracker, and never apply a label or close an item merely because the spec says so.

- **A spec is not an ADR, and doesn't replace one.** A decision that is hard to reverse and surprising without context needs its own record that outlives this document (AGENTS.md §7, *Engineering leverage & judgment*) — that's `domain-modeling`'s. Cite it from the spec; don't bury it here.

- **Rollout constraints belong in the spec, not in the implementer's head.** A behavior change that ships behind a default-off flag, or a migration that has to stay backward-compatible, is a requirement (AGENTS.md §5, *Safe rollout, feature flags & migrations*) — write it into **Implementation Decisions** where review can see it.

## Tone

Precise, collaborative, and honest about uncertainty. The goal is a spec that survives handoff into a codebase that keeps changing — not paperwork that makes an underspecified request look complete. AGENTS.md §8 (*Writing for a human reader*) is the prose standard; when the draft reads wrong and §8 doesn't name the tell, look it up in the `sharpen-prose` skill's [PATTERNS.md](../sharpen-prose/references/PATTERNS.md) — the pattern list only, not that skill's edit workflow.

## References

Read these as needed for the task in hand, not both upfront.

- [TEMPLATE.md](references/TEMPLATE.md) — the spec template, what each section holds (including the Acceptance Criteria the build ticks, the optional Release Gates, Known Gaps, Deferred and Evidence, and how an entry links to what handles it), amending versus superseding, and the self-check before showing a draft
- [PUBLISHING.md](references/PUBLISHING.md) — where a finished spec goes, tracker handoff, and shipping the spec as its own pull request

## Attribution

- [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/to-spec) - to-spec, MIT
- [Build Wide, Ship Narrow (Adapt)](https://adapt.com/blog/build-wide-ship-narrow)
- [liquidslr/system-design-notes](https://github.com/liquidslr/system-design-notes/blob/main/03.%20System%20Design%20Framework/Readme.md) - A Framework for System Design Interviews
- Alex Xu, *System Design Interview: An Insider's Guide*, ch. 3 — the four-step framework
