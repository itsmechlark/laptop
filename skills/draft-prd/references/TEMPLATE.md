# The PRD template

Section order is fixed. Cut a section only when it genuinely holds nothing —
and note that **Out of scope** and **Success measures** are never that section.
An empty one there means the boundary or the measure hasn't been agreed yet,
which is a finding to report rather than a blank to leave.

```markdown
---
name: <the outcome, kebab-case, no roadmap number>
description: <one line, under 120 characters — when a reader should open this>
metadata:
  status: draft
  topic: <the join key every artifact under this PRD will carry>
  # part-of: roadmap/<name>      # only where the repo keeps roadmap documents: the one this belongs to
  tickets: []
  # supersedes: [prd/old-name]   # omit when not superseding; type-qualified slugs
  repo: <the repository's name — only in ~/.agents/prds/; delete this line in a repo's own docs/prds/>
---

# <Outcome, in the user's language>

## Problem

Who is in what situation today, what it costs them, and how often. Two or
three sentences.

## Who this is for

The specific segment, role, or situation — and, where it matters, who this is
explicitly not for.

## Why now

What changed, or what this is blocking. "It's been on the list a while" is an
honest answer and belongs here if it's the true one.

## Outcome

When <situation>, <who> can <what>, so <outcome that matters to them>.

**Done when:**

- **P1** — <an observable behavior that means this is solved>

## Success measures

- <measure> — from <the report or person that has it today>, moving from
  <today> toward <target>

## Out of scope

- <adjacent thing this deliberately does not cover, and why>

## Constraints

Omit when there are none.

- **P2** — <a regulatory, contractual, platform, or rollout requirement the
  solution has to satisfy whatever it turns out to be; numbering runs on from
  the last Done-when condition>

## Open questions

- **Q1** — <question> — decides <what it changes>, owned by <who>

## Assumptions

Anything stated here that came from the author rather than from a person, a
document, or the product. Omit only when the answer is genuinely nothing.
```

## The frontmatter

This PRD is the top of a chain — the slice list cut from it, the specs written
for those slices, the plans under those specs, and the lore notes that follow
all carry the same `metadata.topic`. **Choose it here**, because everything
downstream copies it, and a topic chosen twice is a chain that never joins.
Where the repository keeps roadmap documents and one covers this work, that
document is the top instead: point at it with `metadata.part-of: roadmap/<name>`,
its frontmatter `name` rather than its filename, and copy its `topic`.
Keep a roadmap number out of it (`native-registration`, not
`r2-native-registration`): every artifact downstream carries the topic, so a
number here spreads to all of them.

`description` is required and short: one line, under 120 characters, no
wrapping. It says when someone should open the PRD, not what it is titled.

`metadata.status` moves through the lifecycle every planning artifact shares:
`draft` (written, not yet agreed) → `accepted` (agreed; it does not authorize
building, which waits for the user to ask) → `done` (the outcome it describes
has shipped), with `superseded` for one a successor replaces.

When superseding, the successor lists each predecessor in `metadata.supersedes`
as a type-qualified slug: `prd/old-name`, `spec/old-name`, `plan/old-name`, or
`slice/old-name`. The field is a list even for a single entry — omit the key
entirely when not superseding.

On the **superseded** document, add two frontmatter fields reactively (not in
the template — they are added when the document is replaced, never upfront):

```yaml
status: superseded
superseded-by: prd/new-name   # type-qualified slug of the successor
```

The body is frozen from that point; only the frontmatter changes. The two
documents update in the same commit.

Supersede rather than edit in place once the artifact is `accepted` or `done`,
or once work has started under it. While still `draft` with no work underway,
update in place instead.

A PRD is born `draft`, becomes `accepted` on confirmation, and reaches `done`
only when the whole outcome is delivered — not when its first slice does.

Two rules bound it. **The block belongs to the file, never to the delivered
text** — a PRD published to a tracker or a wiki renders it as literal YAML under
the user's name, so strip it there, and from the draft shown in the chat, which
the PM pastes as-is. And **the output directory's existing
convention wins**: where the documents already in the destination carry a
different shape or none, match them and say so.

`metadata.repo` is filled in only when the PRD lands in `~/.agents/prds/`, which
happens when the repository has no `docs/prds/` of its own — step 3 of the
`SKILL.md` has that rule and owns it.

## Numbering requirements and questions

Each requirement a slice will have to deliver, every **Done when** condition
and every **Constraint**, opens with its number in bold: `**P1**`, `**P2**`, …
in document order, running on from Done when into Constraints. These are what
a slice list's `## Traceability` maps to the `S` numbers that carry them, and
what a spec cites as `prd/<name>#P2` when it delivers one. The rule is the one
every planning document follows: `P` and a whole number, no dotted sub-number,
numbered in document order when first written. An item added later takes the
number after the highest ever used, wherever it sits. Once the PRD is
`accepted` nothing is renumbered, and a removed requirement's number is never
given to a new one.

Open questions are numbered too, `**Q1**`, `**Q2**`, …, in a sequence of
their own, so the answer, or a spec waiting on one, can name it
(`prd/<name>#Q2`). While the PRD is a draft, an answered question leaves the
list in the edit that writes its answer in.

A successor that supersedes an accepted PRD keeps the number of every
requirement and every still-open question it carries over. Its answers land
in the successor, and it numbers anything new after the highest the
predecessor used. That way the slices and specs that cite the old numbers
still point at the right thing, and no retired number comes back.
Success measures, Out of scope, and Assumptions are not numbered, since nothing
is built to satisfy them or waits on them. The numbers stay in the draft shown
in the chat; a PM reads `P1` and `Q1` as labels.

## What each section holds

**Title.** The outcome, in the words the affected person would use. Not a
feature name, and no Conventional Commits prefix — this is product vocabulary
(AGENTS.md §3, *Jira vs. Pull Requests — audience separation*), and the title
carries into roadmaps and release notes that engineers do not read.

**Problem.** The situation and its cost, from the perspective of whoever has
it. Two tests it has to pass: it survives deleting the proposed feature, and it
has a number or a frequency in it somewhere. "Reporting is painful" is a
complaint; "the ops lead rebuilds the same weekly report by hand every Monday
and it takes most of the morning" is a problem you could solve three different
ways.

Resist writing the cause here. A cause is a diagnosis, and a diagnosis in the
problem statement narrows the solution before anyone has looked.

**Who this is for.** A real segment — "restaurant staff on the shared iPad",
"finance, at month end" — not "users". Naming who it is *not* for is worth a
line whenever a reader might reasonably assume otherwise, because the
alternative is discovering the assumption in review.

**Why now.** Prioritization context: what changed, what this unblocks, what it
costs to wait. This is the section that stops a PRD being read as urgent by
default.

**Outcome.** One sentence in job-story form — `When <situation>, <who> can
<what>, so <outcome>` — followed by **Done when**, which states the observable
behavior rather than the work, one numbered condition per line. `slice` uses
the same form, so a PRD written this way cuts cleanly.

Still approach-free at this point. If the outcome cannot be stated without
naming a screen, an endpoint, or a data model, the requirement and the design
have been written together, and the design half needs to come back out.

**Success measures.** How anyone will know afterwards. Prefer something already
instrumented; where nothing is, say that the measurement itself is part of the
work rather than quietly assuming a dashboard exists. Two or three real
measures beat six aspirational ones, and a measure that only moves up is
usually not a measure.

**Out of scope.** The section that does the work. It should name at least one
thing somebody has already suggested and that this deliberately does not
include, with the reason. If nothing comes to mind, the boundary was never
agreed — go and agree it rather than leaving the section thin.

**Constraints.** Requirements the solution must satisfy whichever approach
wins: retention rules, contractual commitments, a platform limit, a rollout
that has to stay reversible (AGENTS.md §5, *Safe rollout, feature flags &
migrations*) — written for the PM as "it has to be possible to switch this
off again". Where the work has an interface, accessibility belongs here —
keyboard operation, labeled controls, and error states that say what to do next
are requirements, not polish (AGENTS.md §2, *Quality attributes (always design
for these)*). Write it in plain words without waiting to be asked: "works with a
keyboard and a screen reader; error messages say what to do next".

**Open questions.** What is still genuinely undecided, each with what it
changes and who can answer it. A question with no consequence attached is
padding; a consequence with no owner never gets answered. A technical answer
the PM relayed — "we need a webhook" — goes here as a suggested approach for
engineering to weigh, the one place a named mechanism is allowed, because it is
recorded rather than decided.

**Assumptions.** Everything the author supplied. This is the section that keeps
a PRD honest: the reader cannot otherwise tell an invented user segment from a
researched one, and both look equally confident on the page.

## Self-check before showing the draft

- [ ] `description` is one line under 120 characters, and `metadata.topic` is a
      key the whole chain under this PRD can carry, with no roadmap number
- [ ] `name` and the filename slug name the outcome, with no roadmap number
      or other ordinal anywhere in either
- [ ] `metadata.status` is `draft` until the PRD is agreed, then `accepted`
- [ ] The Problem survives deleting the proposed feature — something is still
      wrong for somebody
- [ ] The Problem carries a frequency, a volume, or a cost, not just an adverb
- [ ] Who this is for names a real segment, not "users"
- [ ] The Outcome is in job-story form and **Done when** is observable behavior
- [ ] Every Done-when condition and every Constraint opens with a bold `P`
      number, every open question with a bold `Q` number, each in document
      order, and no other section is numbered
- [ ] Nothing in the document names a screen, an endpoint, a schema, a library,
      or a vendor — the approach is still open — outside an open question that
      records a suggested approach for engineering to weigh
- [ ] Every success measure names the report or person the number comes from,
      or says nobody counts it today and a way to count it is needed
- [ ] Out of scope names something actually raised and set aside
- [ ] Accessibility appears in Constraints wherever the work has an interface
- [ ] No effort estimate, sprint, date, or team assignment anywhere
- [ ] Every open question says what it decides and who owns it
- [ ] Everything the author supplied is in Assumptions, labeled — nothing
      invented is presented as researched
- [ ] The project's own vocabulary is used throughout, no synonyms
- [ ] The draft shown in the chat has no frontmatter block, and neither it nor
      the questions before it carry engineering vocabulary — no file path, code
      name, skill name, YAML, "Markdown", or "job story"
- [ ] Nothing here re-decides something an existing ADR already settled
