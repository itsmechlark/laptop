# Recording a spec and slice as done

When the branch implements a spec, or one slice of a slice list, the PR is where that work becomes finished. Update the records before opening, so a spec doesn't sit `accepted` and a criterion doesn't sit unchecked after the code has landed.

None of this reaches the PR text. The reviewer can't open a slice list or a spec under `~/.agents/`, so the title and body never cite a slice id or a spec's status, and say what the PR delivers and leaves out instead. A spec committed to the repository can be linked by path. The edits below are the author's record, and the report to the user is where they get named.

## Find them

- The spec is the one the user, the branch name, or the linked issue names. Otherwise look for a spec whose `metadata.tickets` holds the issue key.
- Look in the repository's `docs/specs/` when it exists, else in `~/.agents/specs/` for a file whose `metadata.repo` is this repository's name. Slice lists live in `docs/slices/` or `~/.agents/slices/` the same way.
- A spec written for a slice carries `metadata.part-of: slice/<list-name>#<id>`. That names the list (the file whose `name` is `<list-name>`) and the slice within it. A branch cut for a slice with no spec names the slice directly.
- Nothing found means nothing to update: say so. Never create a spec or list for this, and never pick between several candidates; ask.

## The spec

- Only `metadata.status: accepted` moves to `done`. A `draft` was never agreed, a `superseded` spec is frozen, and a `done` one needs nothing. Leave those and say which you found.
- It is met when every user story and implementation decision in the spec is delivered by the diff. Read the spec against the diff; a green suite doesn't answer this. If part is missing, leave it `accepted` and name what remains in the report.
- A spec that indexes a set reaches `done`, and has its Acceptance Criteria ticked, only when its last member does.
- Opening as a draft means the work isn't ready, so the spec stays `accepted`. Say so in the report.
- Check each of the spec's Acceptance Criteria the diff shows, by the same rule as a slice criterion below. One that needs a device, a real service, or a deployed environment is a release gate, not a criterion: leave it to the slice list's Release Gates.
- The edits are the `status` line and those ticks, with nothing written under a tick. Any other change to an accepted or `done` spec is an amendment, which `draft-spec` owns.

## The slice

- Check a criterion (`- [ ]` to `- [x]`) only when the diff shows it: a test that pins it, or verification you ran and can name. Don't infer it from the spec reaching `done` — the slice's criteria and the spec's are separate checklists, each ticked on its own evidence. The evidence itself goes in the PR description, never under the tick.
- A criterion the diff doesn't satisfy stays unchecked. One the PR deliberately drops from scope is not yours to rewrite; tell the user, since re-cutting belongs to `slice`.
- When every criterion in the slice is checked, the slice is done: say so plainly. When every slice in the list is done and no release gate remains, set the list's `metadata.status: done`.
- Touch nothing else in the list. Its `Landed:` line needs the merge commit, which doesn't exist yet: whoever records the merge adds it.

## Where the edit lands

- **In the repository** (`docs/specs/`, `docs/slices/`): the edit sits in the working tree, and the PR carries only what is committed. Tell the user the change is waiting for a commit before the push, and don't commit it yourself (`git-commit` covers the message).
- **Under `~/.agents`**: outside the repository, so write it directly; there is nothing to commit. It is recorded before the merge, so say that in the report.
- **On a tracker**: don't transition a status or tick a criterion in someone else's system. Name what needs updating and leave it.
