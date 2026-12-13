---
name: planning-documents-hold-the-current-decision
description: Why slice lists and specs keep separate checklists, record no history or prose status, move release-only checks to gates, and amend in place.
metadata:
  status: accepted
  topic: skill-graph
---

# Planning documents hold the current decision

**Context:** In December 2026 a security-heavy epic in another repository ran
through `slice` and `draft-spec` for nine slices, and its documents stopped
being readable. The slice list grew from about 13,000 to 31,600 words and from
109 to 167 criteria. Its specs reached 48,000 words, and one doubled inside its
own implementation pull request. The git history showed four mechanisms:

- The slice list was the only checklist. `draft-spec` had no checklist section,
  and `slice` said the list "is the record of what was verified", so each
  accepted spec's testable detail was copied up into its slice's criteria, and
  each tick gained proof sub-bullets. The list then had to say "where this list
  and a spec differ, the spec is correct", so the two copies were kept in step
  by hand.
- Nothing had a home for the build journal. About a quarter of the commits on
  each feature branch only recorded discovery findings, owner decisions, test
  runs, scans, and a compliance report, into the spec or the list.
- Status was narrated in three places: a "current state" paragraph in the list,
  an acceptance record in each spec, and a roadmap section. Commits existed
  only to reconcile them.
- `accepted` meant "agreed; implementation may start". The owner separates
  agreement from authorization to build, so every document carried a
  disclaimer saying acceptance authorizes nothing. And once a spec was accepted,
  the only sanctioned change was supersession, which nobody does to a
  1,400-line spec for one decision. Specs were amended in place with the
  history appended, and squash merges folded the design changes into feature
  commits.

Checks that only devices, real mail, or a deployed environment can settle sat
among the slice criteria, so slices merged with criteria that could never be
ticked at merge.

**Decision:**

- **Two checklists at two altitudes.** A slice's criteria name what someone can
  observe; a spec gains `## Acceptance Criteria`, which carries the mechanisms
  and is ticked in the spec. Neither is copied into the other, and no tick
  carries evidence. Run evidence is the pull request's.
- **Release Gates.** A check that can't be verified at merge is a release gate,
  recorded under the list's `## Release Gates` (or the spec's, when it has no
  local parent list). A slice is done when its criteria are ticked, and its
  gates stay open until the user confirms each check passed, which deletes the
  entry. A list is `done` only when no gate remains.
- **Structured state.** A slice gains `Landed:` with its pull request and merge
  commit. `metadata.status`, the ticks, and `Landed:` are the whole progress
  record; prose status, dated notes, and acceptance or implementation records
  are not written.
- **A fixed shape for the list.** Intro, slices, Sequence, an optional
  Traceability table, Release Gates, Known Gaps, Deferred. Cross-slice design,
  coordination, risks, and evidence go in an index spec or ADRs. A gap entry is
  one or two sentences, without dates.
- **`accepted` is agreement only.** Building waits for the user to ask for a
  slice, in `slice`, `draft-prd`, `draft-spec`, and `draft-plan` alike.
- **Amend, or supersede.** An accepted spec whose design is corrected rather
  than replaced is amended in place: the operative text is rewritten, the date
  goes in `metadata.amended`, and the amendment lands in its own commit (its
  own pull request where merges squash) ahead of the code that relies on it.
  A replaced design is still superseded. Further Notes holds only what is
  unresolved.
- **Evidence by symbol.** An optional `## Evidence` appendix holds the claims
  about existing code the decisions rest on, each cited by symbol at a pinned
  commit — the one place a spec cites code as proof, and never by path and
  line. The builder re-resolves each citation first; one that no longer holds
  sends the spec back for amendment.
- **Two smaller guards, from the same evidence.** A spec past about 8,000
  words is checked for a second slice or a plan leaking in. And a closing
  slice that only audits or proves what the others built is named as the
  horizontal slice it is.
- **Contracts between sibling specs** have one home: an optional
  `### Contracts for later slices` under the earlier spec's Implementation
  Decisions, which a later spec cites. It covers what one slice exports to the
  next; design that every slice shares up front stays in an index spec.

**Consequences:** `feature-dev` builds and ticks both checklists, places a
criterion added mid-build by its altitude, and commits an amendment ahead of
the slice's code. `slice-builder` builds the spec's criteria as well as the
slice's, re-resolves Evidence, and never edits either document. `pull-request`
ticks the spec's criteria alongside the slice's and leaves `Landed:` to whoever
records the merge. Existing lists and specs are not migrated: an edit that
touches one of their sections moves that section's content to its home, and
leaves the rest.

The cost is an extra place to look. A reader who wants the detailed state of a
slice opens its spec, and one who wants what a build ran opens the pull request.
Both were already true in principle. Rejected: a per-slice verification record
filed next to the spec. It would give the journal a home inside the repository,
but the pull request already holds the same evidence beside the diff it
describes, and a second record would need the same reconciling that status
narration did.
