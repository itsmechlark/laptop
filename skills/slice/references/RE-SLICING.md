# Re-slicing after something shipped

The common case is not a blank page. A slice shipped, or a build ran over its scope, and the rest of the list is now in question. Work the remainder, not the whole thing again:

- **Don't re-ask the skeleton question.** It's answered — something is live. The question now is what the next most valuable thing is *given* what users are doing with it.
- **Start from what shipping taught.** "What did you learn that you didn't know when we cut these?" is the whole re-entry interview when the answer is substantive, and one question is often all it takes.
- **Mark the shipped slice done.** For each criterion that was verified, change `- [ ]` to `- [x]`, and add its `Landed:` line. When every criterion in a slice is checked, the slice is done — say so plainly. Its release gates stay open under `## Release Gates` and don't hold the slice back. When every slice is done and no release gate remains, set `metadata.status: done`. A tick is the evidence's pointer, not its container: what was run and how it came out belongs in the pull request, not under the criterion.
- **Re-run [the two tests](../SKILL.md#2-shape-the-slices) on every remaining slice.** A shipped slice turns `Depends on:` entries into satisfied ones, which can free two slices to run in parallel — or expose one that was only shippable as part of the piece that already went out.
- **Revisit Release Gates, Known Gaps and Deferred.** Shipping shows whether a gate has been run, whether a gap bit anyone, and whether a deferral still matters. Ask about each open gate; clear the ones the user confirms passed. Cut what is now wanted, a deferral or a gap, into a slice and remove its entry in that same edit, even when the gap belongs to a slice that already shipped; delete what nobody wants, saying why.
- **Delete slices the feedback killed.** A slice nobody wants any more is not a slice to reshape. Say it's gone and why, so it doesn't reappear next quarter as an obligation.
- **Scope discovered mid-build re-cuts the remainder.** When a build overran because the slice was really two, the fix is to ship the smaller piece and re-cut what's left — never to append the overflow to the end of the list, which quietly grows the sequence past the point anyone still believes it. Overflow that is wanted but not now goes under Deferred, outside the sequence.

Re-cutting the remainder in place is an edit, not a supersession, so the same file stays. A new file, with the old one marked `superseded`, is warranted only when the whole sequence is re-thought ([the lifecycle](EXAMPLES.md#the-captured-lists-frontmatter)).

New and changed entries follow [ENTRY.md](ENTRY.md), fresh IDs included, and every edit to the file follows [LIST-FILE.md](LIST-FILE.md).
