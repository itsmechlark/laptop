# The spec template

Section order is fixed. Every section appears, even when the honest content is
one line — a missing section reads as an oversight, and a reader can't tell
"nothing is out of scope" from "nobody thought about scope". The exceptions are
**Release Gates**, **Known Gaps** and **Deferred**, which appear only when the
conversation produced something for them, or the user confirmed a criterion
moving to Release Gates: a gap written to fill the heading is
an invented requirement, and an empty heading costs the reader a stop. A spec
with a parent slice in a local slice list carries none of the three — its
entries go in that list, as set out under
[Known Gaps and Deferred in a slice's spec](#known-gaps-and-deferred-in-a-slices-spec)
— and **Evidence**, an optional appendix, appears only when the decisions rest
on claims about code a reader should be able to check.

```markdown
---
name: <what it delivers, kebab-case, no roadmap, slice, or spec number — an index spec takes its slice list's name>
description: <one line, under 120 characters — when a reader should open this>
metadata:
  status: draft
  topic: <the join key, same as the PRD and slice list this came from>
  part-of: <the parent document, type-qualified: slice/<list-name>#<id>, spec/<index-name>, or slice/<list-name> for an index spec — omit for a standalone spec>
  tickets: []
  adrs: []
  # supersedes: [spec/old-name, prd/old-name]   # omit when not superseding; type-qualified slugs
  repo: <the repository's name — only in ~/.agents/specs/; delete this line in a repo's own docs/specs/>
---

## Problem Statement

The problem the user is facing, from the user's perspective.

## Solution

The solution to that problem, from the user's perspective.

## User Stories

- **U1** — As an <actor>, I want a <feature>, so that <benefit>

## Implementation Decisions

- The modules or boundaries being built or changed
- The interfaces or contracts that change
- Architectural decisions, and the ADR constraints they sit under
- Schema or data changes, and their compatibility requirements
- API contracts and specific interactions
- Rollout, observability, security, or idempotency constraints
- The load the design was sized against, and what breaks first beyond it

When a decision section covers several distinct areas (monolith, a frontend, an
API contract, rollout), name each with a `### Sub-section` heading rather than a
standalone bold line. A sub-section heading is discoverable and renders as
structure; a standalone bold line is decoration.

Each decision bullet opens with its number in bold, `**D1**`, `**D2**`, …, so
a plan, a sibling spec, or a discovery check can cite it; a `###` sub-section
heading carries none ([Numbers in a spec](#numbers-in-a-spec)).

Three sub-sections have fixed names and places, each only when it has content:

- `### Terms used here` comes first: the labels this spec uses that the
  project's glossary doesn't define yet, one line each.
- `### Documents this changes` comes after the decision areas: the ADR to
  write, the glossary terms to add, the generated contracts to regenerate, and
  the runbooks and guides to correct, named and not drafted.
- `### Contracts for later slices` comes last, when later slices build on what
  this one ships: what each may rely on, by name.

## Alternatives Considered

- **Name of the option**: why it was declined — cost, technical complexity, or
  extensibility for a phase already anticipated.

When nothing was weighed, say so in one sentence rather than leaving the section
empty.

## Testing Decisions

- Which boundaries get tested, and why those
- The happy path, edge cases, failure states, authorization boundaries, and
  compatibility cases that matter
- Prior art: the test types, helpers, fixtures, or conventions already used here

When testing spans multiple engines or repos, name each with a `### Engine`
heading so prior art and cases stay co-located with the boundary they cover.
Within one engine, split by the level or boundary under test instead
(`### Unit`, `### Backend integration`, `### Database`, `### Concurrency`,
`### Migration`), and end with `### Prior art` when it spans them all.

## Acceptance Criteria

- [ ] <a behavior or invariant a reviewer can check at merge, and the build ticks>

## Out of Scope

What this spec explicitly does not cover, including adjacent slices that must
not be pulled into the implementation.

## Release Gates

<optional — omit the heading when there are none, and when part-of names a slice in a local list: those entries go in that list>

- <a check only a device, a real service, or a deployed environment can settle>

## Known Gaps

<optional — omit the heading when there are none, and when part-of names a slice in a local list: those entries go in that list>

- <what a user or operator can still hit, and why it ships anyway>
  Addressed by: <spec/name, or slice/list-name#id — only once something outside this spec handles it>

## Deferred

<optional — omit the heading when there are none, and when part-of names a slice in a local list: those entries go in that list>

- <what is wanted, and why not now>
  Addressed by: <same forms>

## Further Notes

Assumptions, unresolved questions, dependencies, and rollout notes a future
implementer needs.

- **Q1** — <an unresolved question> — decides <what it changes>, owned by <who>

### Implementation discovery

<optional — read-only checks the implementer runs before or while building; each blocks implementation, not acceptance>

- **C1** — <what is checked> — settles D<n>, or names in words the decision not yet written

### Needs separate authorization

<optional — prototypes, feasibility tests, deployed-environment inspections and anything else accepting this spec does not authorize>

- <what runs, against what, and what it gates>

## Evidence

<optional — claims about existing code the decisions rest on, cited by symbol at a pinned commit>

- At `<short SHA>`: <the claim>, per `<package or module>`'s `<symbol>`
```

## The frontmatter

Three keys, the same block a PRD, a plan, an ADR, and a lore note carry.
`metadata.topic` is what threads them: a spec inherits it from the slice list,
PRD, or roadmap document it came from, and the plan written under this spec
repeats it.

The two keys answer different questions, and neither stands in for the other.

- **`topic`** is a cluster key: "show me everything about this work." It is a
  bare kebab-case word, not a pointer to any document, chosen once at the
  roadmap document, PRD, or slice list and copied unchanged by every artifact
  under it — PRD, slice list, specs, plans, lore, ADRs. It is the only key that
  finds them across types.
- **`part-of`** is a parent pointer: "which document do I sit under." It is a
  type-qualified slug with one value, the nearest parent. A spec written for one
  slice of a list points at that slice, `slice/<list-name>#<id>`, even when an
  index spec sits beside the list; it cites the index by name where it relies
  on a shared decision. A spec that is one member of an index spec and has no
  slice behind it points at the index, `spec/<index-name>`. The index spec
  itself points at the whole list, `slice/<list-name>`, the one case where the
  list rather than a slice is the parent ([The index spec](#the-index-spec)). A
  spec written straight from a roadmap document, with no slice list between
  them, points at `roadmap/<name>`. A standalone spec omits it. It never repeats
  `topic`.

A link is a locator and nothing else, in frontmatter and in the body. Say what
this spec changes about its parent in Problem Statement and Solution, where it
can be read without the parent — never in a clause after a pointer, and never as
a paragraph explaining the parent's labels to a cold reader. The slice ID in
`part-of` is that explanation.

When the user confirms a spec that is a local file, add `Spec: <name>` to the
parent slice's entry in the slice list, with nothing after it — in the same edit
that marks the spec `accepted`, and named in the confirmation you ask for
([PUBLISHING.md](PUBLISHING.md)). A
slice list with no IDs gets them added first, `S1`, `S2`, … in list order, as
that edit's only other change;
never cite the whole list as the parent, and never invent an ID the list does
not carry. Keep the dependency and merge order
between members in the slice list's `## Sequence` and `Shares files with:`, not
copied into each child's frontmatter or the index spec, where it goes stale the
first time the set is re-cut.

`metadata.status` moves through the lifecycle every planning artifact shares:
`draft` (written, not yet agreed) → `accepted` (agreed; it does not authorize
building, which waits for the user to ask) → `done` (the work it describes has
shipped), with `superseded` for one a successor replaces.

When superseding, the successor lists each predecessor in `metadata.supersedes`
as a type-qualified slug: `spec/old-name`, `prd/old-name`, `plan/old-name`, or
`slice/old-name`. The field is a list even for a single entry — omit the key
entirely when not superseding. Cross-type entries are allowed: a spec may
supersede a PRD when the spec absorbs its product framing.

On the **superseded** document, add two frontmatter fields reactively (not in
the template — they are added when the document is replaced, never upfront):

```yaml
status: superseded
superseded-by: spec/new-name   # type-qualified slug of the successor
```

The body is frozen from that point; only the frontmatter changes. The two
documents update in the same commit.

While a spec is `draft`, update it in place. Once it is `accepted` or `done`,
choose by how much changed:

- **Supersede** when the problem, the solution, or the approach is replaced —
  a different design, not a corrected one. The successor is a new spec.
- **Amend in place** when a decision is refined or corrected and the design
  stands: discovery contradicts an assumption, a review finds a hole, the owner
  settles an open question. Rewrite the operative text so it reads as if the
  correction had been there all along, and append the date to
  `metadata.amended`, a list added reactively like `superseded-by`. Never
  append an amendment section, a revision log, or "previously this said"; the
  diff and its commit message carry that. A correction that is hard to reverse
  and surprising without its context is an ADR, which the amended text cites.

An amendment lands in its own commit, ahead of the code that depends on it, and
the commit message gives the reason. Where pull requests are squash-merged, it
goes in its own pull request, so the design change is not folded into a
feature commit.

A spec is born `draft` and becomes `accepted` on confirmation — or when
`feature-dev` starts building from it; the build marks it `done` once its slice
lands. Status is the whole state record: a spec carries no acceptance record,
implementation record, build status, or closeout section. Who accepted it and
when is in its commit history, and what the build ran is in the pull request.
Where the spec is one slice of a set, `done` is that slice shipping, and the
index spec reaches `done` only when its last member does.

`description` is required and short — one line, under 120 characters, no
wrapping. It says when someone should open the spec, not what it is titled.

Two rules bound it. **The block belongs to the file, never to the delivered
text** — it renders as literal junk in a Jira or GitHub issue body, so it is
stripped at every tracker boundary ([PUBLISHING.md](PUBLISHING.md)). And **the
output directory's existing convention wins**: read what is already in the specs
directory, and where those files carry a different shape or none, match them and
say so rather than leaving two conventions in one directory.

## Numbers in a spec

Every numbered item opens with a letter and a whole number in bold, so another
line or document can point at it:

| Number | Item | Where |
| --- | --- | --- |
| `U1` | A user story | User Stories, always |
| `D1` | A decision: each decision bullet, never a `###` sub-section | Implementation Decisions, always, so a plan written later can cite one |
| `Q1` | An open question | Further Notes |
| `C1` | A discovery check, naming the decision it settles | `### Implementation discovery` |

A spec cites three more it does not assign: `S1` for a slice, `P1` for a PRD
requirement, and `T1` for a plan task. Every number follows one rule across
the chain. Items are numbered in document order when first written. An item
added later takes the number after the highest ever used, wherever it sits.
Once the spec is `accepted` nothing is renumbered, and a removed item's number
is never given to a new one. There are no dotted sub-numbers.

Write a number bare for this spec's own items and for a slice of the list its
`part-of` names. Qualify anything else with its document:
`spec/<index-name>#D2`, `prd/<name>#P1`. Every spec numbers from `U1` and
`D1`, so a bare number from another document is ambiguous. A `D` number is not
an ADR number; an ADR is cited by its own file name.

## What each section holds

**Problem Statement / Solution.** Both in the user's terms, both describing a
visible outcome. "The nightly job is O(n²)" is not a problem statement; "the
report takes 40 minutes and the manager gives up waiting for it" is. If the
solution can only be stated as an implementation task, the frame was wrong —
go back to it before writing the rest.

**User Stories.** Numbered `U1`, `U2`, …, every one in the `As an <actor>, I
want a <feature>, so that <benefit>` form, and extensive enough to cover the
happy path, boundaries, permissions, failure states, and operational
consequences that the conversation actually supports. Cover, don't pad: a
speculative story is an invented requirement, and the implementer can't tell it
from a real one.

Prefer the actor the glossary names. "As a user" usually means the actor was
never pinned down — and two different actors hiding inside one word is the
cheapest requirements bug there is to find at this stage.

**Implementation Decisions.** Boundaries, contracts, data, interactions, and
rollout constraints — enough that an implementer knows what is already decided,
without turning into a code plan. Where the design was sized against a load,
record the figure and what breaks first past it: a sizing pass that stays in the
conversation is one the implementer has to redo or guess at. Technical
clarifications the developer gave during the conversation belong here rather
than in the narrative, which keeps the product-facing sections readable on a
tracker (AGENTS.md §3, *Jira vs. Pull Requests — audience separation*).

No file paths, no diffs, no code snippets. A compact prototype-derived state
machine, reducer, schema, or type shape is allowed when it states the decision
more precisely than prose can — include only the decision-rich part, and say it
came from a prototype. A decision that rests on what existing code or an
installed dependency does names the claim here and cites its source under
**Evidence**.

`### Terms used here` defines a word once, where the reader first needs it, so
the decisions below can use it without a clause of explanation. A term the
project will keep beyond this spec belongs in the glossary (`domain-modeling`),
and the line here is then deleted in favor of the glossary's.

`### Documents this changes` is the list of documents the build updates beside
the code: which ADR is written or superseded, which glossary terms arrive,
which generated contract is regenerated, which runbook or guide is corrected.
It names them; it never drafts the ADR or the runbook inside the spec.

`### Contracts for later slices` is what a sibling slice's spec may build on:
the operation, state, or guarantee by name, and the rule that holds it. The
later spec cites it rather than restating it, and the slice list carries no
copy.

**Alternatives Considered.** Only options the conversation actually weighed. An
invented alternative is padding, and the reader can't tell it from a real one.
Give the option and which of cost, technical complexity, or future-phase
extensibility ruled it out — "it felt wrong" is not a reason; find the one
underneath it or leave the option out. When nothing was weighed, say so: "the
approach was the only one considered" tells a reviewer the design was never
compared, which is worth knowing. A rejection that is hard to reverse and
surprising without context outgrows this section — that's an ADR
(`domain-modeling`), and the spec cites it rather than restating it.

**Testing Decisions.** Name what gets verified in terms of external behavior
through the highest useful seam, not implementation detail. Prior art is the
half most often skipped and the half that saves the most time: point at the
existing test type, helper, or fixture the new tests should look like. When there
genuinely is no prior art, say that — it is a finding, not a blank.

**Acceptance Criteria.** The checklist the build ticks: each behavior,
invariant, refusal, and boundary from the decisions above, stated so a reviewer
can check it at merge. This is where a spec's detail is ticked, so it never has
to be copied into the parent slice's criteria — the slice keeps the outcomes and
the spec the mechanisms that deliver them. Each criterion starts `- [ ]` and is
ticked when the branch delivering it shows a test that pins it, at the same
point the slice's criteria are ticked, with nothing under the tick: what was
run and how it came out is the pull request's. Write only what can be verified
at merge. A check that needs a physical device, a real third-party service, or
a deployed environment is a release gate; moving one there is shown with the
draft for the user to confirm, like any gate.

**Out of Scope.** This section is what stops a slice from becoming an epic
during implementation. It should contain at least one thing the conversation
raised and deliberately set aside; if nothing comes to mind, the boundary was
never actually agreed.

**Release Gates.** A check this spec's behavior needs before release that no
test at merge can settle: delivery through the real mail provider, attestation
on a physical device, a timing bound on the deployed service, a runbook used in
each environment. One line each, naming what is observed and where. A gate is
not a gap — nothing is known to be missing, only not yet observed — and it
doesn't hold the spec back from `done`.

**Known Gaps.** A limitation the spec knowingly ships with: a case that behaves
badly or not at all, which a user or operator can still reach, and why that is
acceptable for now. Write it in outcome language, because the people who have to
accept it are the product team — "invitees who sign up under a different address
land in a new account", not "the lookup keys on the original email". It has
three neighbors. Out of Scope is a boundary the spec never claimed to cover, so
nothing is missing there. Further Notes holds what is still undecided, where a
gap has been decided and accepted. And a shortfall the spec is meant to fix is a
requirement, so it belongs in the stories.

**Deferred.** Work the conversation wanted and postponed. It belongs to the
feature's intent and not to this spec's delivery. Name what, and why it waits —
a dependency, a risk, something the first release will teach. Out of Scope is
not expected to come back under this banner; Deferred is. When a deferred item is
big enough to ship alone, cutting it is `slice`'s work. If the result lands in
a different list the entry points at it; if it lands in the list that holds the
entry, the entry is removed.

**Further Notes.** Everything that is true but unresolved: assumptions you had
to invent, open questions, dependencies on other work, rollout sequencing. An
assumption recorded here is cheap to correct; the same assumption stated
confidently in the Solution is expensive. A note lives only as long as it is
unresolved. Once the question is settled, the answer moves into Implementation
Decisions or the stories, and the note is deleted in that same amendment. It
never becomes a record of what was approved, when, or by whom. An open question
opens with its number in bold, `**Q1**`, so the reply that settles it can name
it; the number leaves with the question and is not given to a later one.

Two kinds of note recur, and each has a fixed sub-section. `### Implementation
discovery` lists the read-only checks the implementer runs before or while
building, numbered `C1`, `C2`, …, each naming the `D` its answer settles, or
the decision in words when the answer has to come first; they block
implementation and never acceptance. `### Needs separate authorization` lists
what accepting the spec does not authorize: a feasibility prototype, a test
against a disposable database the user has to approve, an inspection of a
deployed environment. Each says what it gates. A check that can only be settled
once the work runs for real is a release gate, not either of these.

**Evidence.** Optional, last. The claims about existing code or an installed
dependency that the decisions rest on — "the adapter runs without
transactions", "after-hooks run outside any transaction" — each cited by
module and symbol at a pinned commit or version, never by file path and line,
which move. The implementer re-resolves each citation before building, and a
citation that no longer holds sends the spec back for amendment. This is the
only place a spec cites code as proof — a symbol at a pinned commit; the
decisions above still name modules and boundaries by what they do. It holds
claims, not discovery logs: a
finding that settled a decision moves into the decision, and the discovery run
itself belongs to the pull request or a `lore` note.

## The index spec

A slice list's fixed shape leaves out the design its slices share: decisions
every slice inherits, the baseline of the code the list was cut from,
coordination with other initiatives, the data and migration policy, and how each
slice is built and verified. That material goes in one index spec beside the
list, written when the first such decision is settled. It holds only what no
single slice owns. A slice's own behavior stays in its criteria or its spec, and
the index never copies either.

It takes the list's `name`, so `spec/<list-name>` and `slice/<list-name>` read
as a pair, the same `topic`, and `part-of: slice/<list-name>`. The list's intro
names it in one sentence. Specs written for the list's slices keep
`part-of: slice/<list-name>#<id>` and cite the index by name.

It uses the template above, in the same order. What changes is what each
section holds:

| Section | In an index spec |
| --- | --- |
| Problem Statement | The initiative's problem as a whole, in the user's terms |
| Solution | How the slices together solve it, without restating any slice |
| User Stories | The stories no single slice owns, usually an operator's or an administrator's. A short list is honest |
| Implementation Decisions | The fixed sub-sections below, each only when it has content. No `### Contracts for later slices`: what one slice exports to the next is in that slice's spec |
| Alternatives Considered | Options weighed for the initiative as a whole, such as a different cut or a shared mechanism declined |
| Testing Decisions | The test levels across the list, what the integrating slice adds that no member can show, and shared prior art |
| Acceptance Criteria | Invariants every member must hold, each checkable at that member's merge. Ticked when the last member lands |
| Out of Scope | Neighboring initiatives' work, and the architecture the initiative refuses |
| Release Gates, Known Gaps, Deferred | None while the list is a local file. Their entries go in the list, like any spec whose parent is a local list |
| Further Notes | `### Implementation discovery` and `### Needs separate authorization` for slices that have no spec yet, a discovery check opening with its `C` number and then the slice's ID, `**C1** (S2)`, and an authorization entry with the slice's ID in bold. An entry moves into that slice's spec when it is written, taking that spec's next number and rewriting a `D` it cites as `spec/<index-name>#D<n>`, and leaves here in the same edit |
| Evidence | The baseline the list was cut from, by symbol at the pinned commit. A later reconciliation re-pins the commit and rewrites the claims; it never appends a "what changed since" section |

Its Implementation Decisions use these sub-sections, in this order, after
`### Terms used here` and before `### Documents this changes`:

- `### Decisions every slice inherits`: each a rule in one or two sentences,
  opening with its number in bold (`**D1**`), that names the slices it binds by
  their `S` numbers, under [Numbers in a spec](#numbers-in-a-spec). When the
  owner gave the decisions numbered, keep their numerals under the `D` prefix,
  so the owner's decision 3 is D3. Member specs and every other document cite
  them as `spec/<index-name>#D2`, and the list's `## Traceability` uses them
  bare under an intro that names this spec. Where a decision is a behavior one
  slice delivers, that slice's criteria carry it and the entry here only names
  it.
- `### Data and migration policy`: what every migration in the list preserves,
  what it may discard, and when a deployed environment still needs its own
  authorized migration.
- `### Coordination with other work`: a table of each shared surface (another
  initiative's contract, a shared file, numbering claimed at merge) and the rule
  for it.
- `### Construction and verification`: how each slice is built and checked,
  citing the repository's definition of done rather than restating its
  commands. An exception to it needs the owner, and is written here when made.

The index reaches `done` when its last member does. It changes the way any
accepted spec does: amended in place, or superseded when the design is
replaced.

## Known Gaps and Deferred in a slice's spec

When `part-of` names a slice in a local slice list, or names the list itself as
an index spec's does, the spec has no Release Gates, Known Gaps, or Deferred
section. Its entries belong to the list, tagged with the ID of each slice they
concern, so the work's shortfalls and postponements are read in one place and
not scattered across every spec written under it. Show them with the draft as the
edit they are — "adds to Known Gaps under S1 in `<path>`" — and file them with
the spec, in the same confirmed write as the `Spec:` line
([PUBLISHING.md](PUBLISHING.md)).

Where the slice list lives on a tracker it is not edited, so the spec keeps the
three sections itself and the rest of this file applies to them.

The spec's Acceptance Criteria are the exception: they stay in the spec,
whatever its parent. Filing the spec adds to the slice's own criteria only when
the spec changed what the slice delivers to someone, as one outcome-level
criterion shown with the draft — never a copy of the spec's checklist.

## Linking a gap or deferral to what handles it

An entry that this same spec handles is removed the moment it is written, never
left in place. A gap the stories now cover is a requirement, and a deferred item
pulled into the decisions is no longer deferred; leaving either behind makes the
spec contradict itself.

The same goes for the spec's parent slice list. An entry in that list which this
spec's slice handles is removed from the list in the edit that files the spec,
whether the entry came before the slice or with it, and it is not linked to
`spec/<name>` or to the slice. The confirmation names that removal as an edit to
the list.

An entry that something outside this spec and its parent list handles — another
spec, or a slice in a different slice list — stays and gains `Addressed by:` with a locator and nothing else:
`spec/<name>` or `slice/<list-name>#<id>`, the type-qualified slugs `part-of`
uses, or the tracker key when the user gave one. What the handler changes goes
in the handler's own Problem Statement, so no clause follows the link, and the
link runs one way only. The entry stays so the spec still shows what it shipped
without and where that went.

The line goes on only once the handler exists. An entry with no link is
unowned, which is an honest state; don't invent a handler to fill it. Adding the
line is a pointer and not a change to the decision, so an `accepted` or `done`
spec takes it without being superseded.

## Self-check before showing the draft

- [ ] `description` is one line under 120 characters, and `metadata.topic`
      matches the slice list, PRD, or roadmap document this came from rather
      than being reinvented, and `part-of` names the nearest parent: the slice,
      even when an index spec sits beside its list
- [ ] `name` and the filename slug say what the spec delivers, with no
      roadmap, slice, or spec number anywhere in either, an older list's own
      slice ID (`q8`, `s1a`) included — except an index spec, which takes its
      list's `name` as filed, number and all
- [ ] `metadata.status` is `draft` while unconfirmed, `accepted` once agreed
- [ ] Problem and Solution both describe a user-visible outcome, not a task
- [ ] Every story is in the `As an <actor>, I want a <feature>, so that
      <benefit>` form, and every actor is a real one — not "the user" standing
      in for two different people
- [ ] Every story traces to something in the conversation or the repository
- [ ] Implementation Decisions cover boundaries, contracts, data, interactions,
      and rollout without becoming a code plan
- [ ] No file paths, diffs, or code snippets — except a prototype-derived shape,
      labeled as one
- [ ] Alternatives Considered names only options the conversation raised, each
      with a reason a reviewer could argue with — or says none were weighed
- [ ] Testing Decisions name observable behavior and identify prior art, or say
      none exists
- [ ] Acceptance Criteria are all verifiable at merge; a check that needs a
      device, a real service, or a deployed environment is a release gate
      instead
- [ ] Out of Scope names something the conversation actually set aside
- [ ] Release Gates, Known Gaps and Deferred appear only when the conversation
      produced entries — no empty heading, no `None` — and each entry was
      accepted or postponed, not undecided (Further Notes) and not excluded
      (Out of Scope)
- [ ] A spec whose parent is a slice in a local list, or the list itself, has
      no Release Gates, Known Gaps, or Deferred section; its entries are shown
      as an edit to that list instead
- [ ] No entry is handled by this same spec or its parent slice list; every
      `Addressed by:` is a locator for a different document that exists, with
      nothing after it
- [ ] Every invented assumption is in Further Notes, labeled — nothing you
      supplied yourself is presented as decided — and Further Notes holds
      nothing already resolved
- [ ] Sub-sections that recur use their fixed names: `### Terms used here`,
      `### Documents this changes` and `### Contracts for later slices` under
      Implementation Decisions, and `### Implementation discovery` and
      `### Needs separate authorization` under Further Notes — never a bold line
      or an invented heading for the same content
- [ ] An index spec takes its list's `name`, carries `part-of:
      slice/<list-name>`, uses its own fixed Implementation Decisions
      sub-sections, holds only what no single slice owns, and copies no slice's
      criteria or member spec's decisions
- [ ] Every number the spec assigns or cites carries its letter from [Numbers
      in a spec](#numbers-in-a-spec); every story, decision bullet, open
      question, and discovery check is numbered, each check names the decision
      it settles, and a number from another document is qualified with it
- [ ] No section records history: no acceptance or implementation record, no
      dated decision log, no build status, no amendment appended after the
      operative text
- [ ] Code is cited as proof only under Evidence, by symbol at a pinned
      commit or version, and no file path or line appears anywhere
- [ ] Past about 8,000 words, the spec was checked for a second slice or a
      plan leaking in, and the answer was no
- [ ] The project's own vocabulary is used throughout, no synonyms
- [ ] No decision here contradicts an existing ADR without saying so

This checks the document's shape. When the spec came out of a design
conversation, run the other pass too — `brainstorming`'s
`references/SPEC-REVIEW.md` measures the draft against the conversation that
produced it and catches what the document lost: a decision that was settled and
never written down, an internal contradiction, a placeholder. Shape and
completeness are different failures, and this checklist only finds the first.
Neither pass can see what only a stranger misses; that is the `cold-read` the
skill runs once this check passes.
