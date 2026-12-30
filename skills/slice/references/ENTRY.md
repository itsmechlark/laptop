# Writing a slice's entry

What each slice looks like in the list, and what each field may hold. Read it before writing the first entry. Filled-in examples of every field: [EXAMPLES.md](EXAMPLES.md).

## The shape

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

## IDs

`[ID]` is `S` and a whole number — `S1`, `S2` — unique within the list and written exactly as a spec cites it: `metadata.part-of: slice/<list-name>#S1`. The first cut numbers the slices in list order. A slice added later takes the number after the highest ever used, and its entry goes after the last slice, even when it is built next: entries stay in ID order and never move, and `## Sequence` alone says what is built when. No other letter and no dotted sub-number (`S4.1`): a slice split in a re-cut gives its pieces fresh numbers. It is never renumbered after a re-cut, and the ID of a slice that was dropped is not given to a new one.

A list already filed under another prefix (`M1`, `N2`) keeps it, and a slice added to it continues that prefix, since every spec's `part-of` cites the IDs it has. Where that prefix is a letter another document uses, listed next (`C1`, `Q1`), cite its slices qualified, `slice/<list-name>#Q1`, everywhere outside the list itself.

The same shape numbers the documents around the list, one letter per kind of item: a PRD's requirements `P` and open questions `Q` (`draft-prd`); a spec's user stories `U`, decisions `D`, open questions `Q`, and discovery checks `C` (`draft-spec`); a plan's tasks `T` (`draft-plan`). A `D` number is not an ADR number. Every spec numbers from `D1`, so a bare number is unambiguous only where one document could have assigned it. Write it bare in the document that assigns it, and as a slice ID anywhere whose `part-of` names this list. Qualify it everywhere else: `slice/<list-name>#S2`, `spec/<index-name>#D3`, `prd/<name>#P1`.

## Ships when, and the criteria

`Ships when:` is the demonstration — the one path you'd show someone to prove the slice is live. The criteria are everything that has to hold for that to be true, including the boundaries and failures nobody demos. Three placeholders is not a quota: write as many as the behavior has, and no speculative ones.

**Criteria that say "it works" say nothing.** Every criterion must be verifiable by someone who's never seen the feature.

**Criteria stay at the slice's altitude.** Each names something a user, operator, or reviewer can observe — what is refused, what persists, what a second attempt gets — never the mechanism that makes it so. A criterion that names a function, hook, trigger, lock mode, file, or test file is a spec's acceptance criterion, not a slice's. Past about eight criteria, check whether the slice is two, or whether its criteria have dropped into implementation; the detail belongs in the spec, where the slice's `Spec:` line points. A slice with no spec yet leaves the detail out; when it matters enough to keep, `draft-spec` writes the spec that holds it.

**A criterion is verifiable at merge, or it is a release gate.** A check only a physical device, a real third-party service, real mail, or a deployed environment can settle cannot be ticked when the slice lands, so it never sits among the slice's criteria. Record it under the list's `## Release Gates`, opening with the slice's ID, and keep in the slice what a test can show at merge, usually the same behavior against a double. The slice is done when its criteria are ticked, and the gate stays open until the release clears it. A gate is cleared by deleting its entry once the user confirms the check passed where it had to run; the evidence goes wherever the release records its checks, never under the entry. The list reaches `done` only when its last gate is gone.

## Depends on, and shared files

`Depends on:` records **sequence, not coupling** — an earlier slice whose shipped behavior this one builds on. If a slice only makes sense once a *later* slice ships too, they aren't two slices; merge them.

`Depends on:` is about *what ships when*, not *which files change* — and a slice can pass both tests, wait on nothing, and still collide at the merge. Two slices that could ship in either order but edit the same file — one runtime module, a shared config, the migration chain — conflict the moment the second opens its PR. When a repository is in front of you, compare the files each `Depends on: none` slice will touch; where two overlap, record it as **Shares files with:** on both and pick the remedy now — **stack** the second on the first, **serialize** them and rebase the second once the first lands, or **re-cut** so a single slice owns the shared file. A fan whose every slice edits the same core file is a fan on paper and a queue at the merge.

## Spec and Landed

`Spec:` is a locator and nothing else: the spec's `name`, with no clause after it saying what the spec refines, widens, or reframes. That is the spec's to say, and a sentence about it here is a second copy that goes stale when the spec changes. It is added when the spec is confirmed, as a pointer — not a re-cut — so it does not supersede an `accepted` list. Filing a spec never copies its detail into the entry: the spec carries its own acceptance criteria and is ticked there. The entry gains a criterion only when the spec changed what the slice delivers to someone, written at the entry's altitude.

`Landed:` is where a slice's status lives — the merge, as a locator, once it happens. Ticks say what was verified; `Landed:` says where it went in. Neither the entry nor the list carries a prose account of progress.
