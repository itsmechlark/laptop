# The slice list file

What the file is called, what it opens with, which sections it may hold, and where everything else goes. Read it before the first write, and again before adding anything to a list that already exists. Where the file is saved is settled in [step 4](../SKILL.md#4-capture-the-list-before-it-evaporates).

A list written before these rules is not rewritten to meet them: an edit that touches one of its sections moves that section's content to its home, and leaves the rest.

## Name

Take the timestamp from `date +%Y%m%d%H%M%S`, never from memory. When the work is related to a ticket or GitHub issue, prefix the slug with the lowercased key or `gh-<number>` — e.g. `proj-482-teammate-invites` — and record it in `metadata.tickets`.

Name the list for the feature: no ordinal, slice ID (`s2`, or an older list's `q8`), or roadmap number (`r4-1-`) anywhere in the slug or the frontmatter `name`, at the start or the end — `questionnaire-completion`, not `r4-1-questionnaire-completion`. An index spec inherits that `name`, so a number here spreads to it; a `metadata.topic` chosen here, with no roadmap document or PRD to copy it from, follows the same rule. The slice IDs and any roadmap number stay inside the list, in its entries and its body. A list already filed under a numbered name keeps it, since every spec's `part-of` cites it — the rule in lore's `KINDS.md` binds new names only.

## Frontmatter and intro

The file opens with the frontmatter block every artifact in this chain carries, so the specs and plans written under these slices join back to it by `metadata.topic` — the shape, and the two rules bounding it, are in [EXAMPLES.md](EXAMPLES.md#the-captured-lists-frontmatter). A list filed at the global root carries `metadata.repo`, the repository's name. Where the repository keeps roadmap documents that carry a `name`, the list carries `metadata.part-of: roadmap/<name>` for the one it delivers and takes that document's `topic`.

Say once, under the title, that where a spec exists for a slice it holds the detail behind that slice's criteria, as acceptance criteria of its own; the entries then carry no per-entry caveat.

## Sections

**The list holds a fixed set of sections**, in this order: the title with an intro of at most three sentences, the slices, `## Sequence`, an optional `## Traceability`, then `## Release Gates`, `## Known Gaps`, and `## Deferred`.

- `## Sequence` may open with a table of the preferred build order, then gives the dependency edges that bind, the rationale, and the serialization `Shares files with:` forces.
- `## Traceability` maps the PRD's requirements and the index spec's decisions to the slices that carry them: a `P` or `D` number, a short name, the `S` numbers, and never the rule's text. The table's intro names the PRD and the index spec once by `name`, so the rows can use the numbers bare. A `P` number no slice carries, or a slice no `P` number reaches, is a question for the owner, not a row to leave out. A brief written without `P` numbers is cited by its own section numbers, not renumbered. [EXAMPLES.md](EXAMPLES.md#traceability) has the shape.

Nothing else goes in. Design the slices share makes a design document, and in a list it turns the list into a second spec. It goes in the list's index spec, which shares the list's name and which the intro names in one sentence: `draft-spec` writes it ([its template](../../draft-spec/references/TEMPLATE.md#the-index-spec)), and each slice's spec keeps `part-of: slice/<list-name>#<id>` and cites it. Where each kind of content goes:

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
| Open product decisions | Asked, not listed. Until answered, the assumption is marked where it is used ([Unanswered questions](#unanswered-questions)); once settled, into the slice's criteria or its spec |
| Planning state, acceptance and approval records | `metadata.status`, the ticks, `Landed:` and the commit history |

## Unanswered questions

A question the user hasn't answered gets no section of its own, where it would sit unread. Write what you assumed, and mark it at the end of the line that depends on it, whether that is a criterion, a job story, or a release gate:

```markdown
- [ ] A party that doesn't answer the text keeps its place for ten minutes. [Assumed: nobody has set the time limit]
```

**Marks live only in a `draft`.** When you hand the list back, repeat every marked line as a question, so nobody has to find them in the file. An answer replaces the assumption and removes its mark. "Go with that" is an answer too. The list becomes `accepted` when no mark is left, since a builder reads an accepted criterion as settled.

Two kinds of question can outlive the draft. One that only shipping will answer goes on the slice's `Risk / learning:` line. One the user wants to settle later takes its behavior out of the slice, and that behavior goes under `## Deferred` if they still want it. When the slice can't ship without it, the question isn't one to settle later: the list stays `draft`.

## Release gates, known gaps, and deferrals

Where the user named release gates, gaps, or deferrals, the file closes with `## Release Gates`, `## Known Gaps`, and `## Deferred` after the last slice. A spec written under one of these slices puts its own gates, gaps, and deferrals here too instead of in the spec, so the list is the one place to read what the work ships without. An entry about one slice opens with that slice's ID in bold; entries take no number of their own, so that ID names the slice, not the entry. Omit a heading with nothing under it, and never write `None`.

**An entry is one or two sentences in outcome language** — what someone can still hit, or what is still wanted, and why it ships anyway. It carries no dates, no record of who accepted it when, and no mechanism; the spec explains the mechanism and the commit history dates the decision. A verification nobody has run yet is not a gap: it is a release gate.

**Deferred is not where slices go to avoid [the two tests](../SKILL.md#2-shape-the-slices).** A wanted piece that can ship alone is a slice, sequenced; one nobody wants is deleted, with the reason ([RE-SLICING.md](RE-SLICING.md)). Deferred holds only what is wanted and not yet cut, which carries no order and no commitment.

**An entry that something in this same list handles is removed, not linked, whichever was written first.**

- Entry and slice written together: the entry is never written.
- Entry first: it leaves in the same edit that adds the slice, including a gap that a spec appended under a slice that has already shipped. A deferred item cut into a slice gets a fresh ID and leaves Deferred, and a gap a new slice closes leaves Known Gaps; the new slice's own text carries where it came from.

A shipped slice's gap is not a record to keep next to its fix, and `Addressed by:` pointing at `slice/<this list>#<id>` is the mistake. `Addressed by:` is for a handler outside the list, a spec filed under no slice in it or a slice in another list: a locator with nothing after it, for the same reason `Spec:` is, added once that document exists, on an entry that stays.

Appending entries or links, and deleting an entry its own list now handles, is not a re-cut, so it doesn't supersede an `accepted` list; adding the slice is a re-cut and follows the status rules for one, in [RE-SLICING.md](RE-SLICING.md). The same holds in the other direction: a new list that handles an entry recorded in another local document adds the one `Addressed by:` line there, and the confirmation names that second file. When that document is `done` and merged it is frozen, so the new list's own text names the entry and where it came from instead. Entry shape and filled-in examples: [EXAMPLES.md](EXAMPLES.md#release-gates-known-gaps-and-deferred).

## What the list must not become

**State is structured, never narrated.** `metadata.status`, the ticks, and each slice's `Landed:` line are the whole record of progress. A "current state" paragraph, dated progress notes, and owner decisions recorded in the list all go stale on the next merge, and keeping them in step becomes work of its own. A roadmap or index that mentions the work links the list rather than restating where it stands.

**The slice list is not a second spec.** The tell is a sentence like "where this list and a spec differ, the spec is correct and the list is fixed to match": two copies of one requirement, kept in step by hand. It happens when each new spec's detail is copied up into its slice's criteria, or proof is attached under each tick. Keep criteria at [the slice's altitude](ENTRY.md#ships-when-and-the-criteria), and let the spec carry and tick its own.

**The list is not a build journal.** Discovery findings, review rounds, owner decisions, test runs, and compliance reports appended to the list grow it with every merge and go stale with the next. Decisions go in ADRs, run evidence in the pull request, and what the build taught in a `lore` note. A slice whose design changed gets its spec amended, and the list changes only where what the slice delivers changed.

**When the list has grown so long that nobody reads it whole,** count what isn't a slice: sections outside [the fixed set](#sections), criteria that name mechanisms, prose state, long gap entries. Move each to its home — index spec, slice spec, ADR, pull request — rather than trimming words.
