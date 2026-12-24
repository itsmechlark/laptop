# Publishing a finished spec

The spec is already a file: [SKILL.md step 2](../SKILL.md#2-confirm-the-frame-once)
settles its path and step 4 writes the draft there. It is a draft until the user
has read it and confirmed it. The draft file itself needs no confirmation;
everything else below — edits to other documents, anything on a tracker — waits
for it.

If the user turns the spec down, offer to delete the draft you wrote rather than
leaving it to be found later.

## Where it goes

Match the destination to what was asked, and nothing more:

| The user asked for | Do this |
| --- | --- |
| A spec, or a durable local document | Write it to the path or docs location **they named**. When they didn't name one, use `docs/specs/<YYYYMMDDHHMMSS>-<kebab-slug>.md` **if that directory already exists**, and `~/.agents/specs/<YYYYMMDDHHMMSS>-<kebab-slug>.md` if it doesn't. When the work is related to a ticket or GitHub issue, prefix the slug with the lowercased key or `gh-<number>` and record it in `metadata.tickets`. A spec is named for what it delivers, never for a roadmap, slice, or spec number: `proj-482-invite-by-email`, not `proj-482-s1-invite-by-email`, `invite-by-email-for-q8`, or `r4-1-invite-by-email`; `metadata.part-of` carries the slice ID. The same holds for its frontmatter `name`. Never create `docs/specs/` to make room for the file. |
| The spec as a file to attach, share, or review in another tool | Give the absolute path of the file already written. Never export a copy unless they name where it goes. If a path is no use to them, offer the full Markdown in the conversation. |
| The spec in the conversation only, no file | Return the Markdown there and write nothing. Only when they say so. |
| An existing tracker item filled in | Hand the draft over for tracker work — see below. |
| A new tracker item | Resolve the real project and state vocabulary first, then get explicit approval immediately before publishing. A whole breakdown is several creates rather than one — put the count in the question you ask. |
| Publishing, with no tracker integration available | Leave it as Markdown and say publication was not performed. |

When the spec has a parent slice in a local slice list, confirming it also edits
that list: one `Spec: <name>` line on the slice's entry, plus any Release Gates,
Known Gaps, and Deferred entries the conversation produced, appended under the
list's sections with the slice's ID (a missing section is added at the end of
the file), plus at most one outcome-level criterion where the spec changed what
the slice delivers, and nothing else. The spec's own acceptance criteria stay
in the spec. Say so in the confirmation — "marks the spec accepted, adds a `Spec:` line
to slice S1 in `<path>`, and adds one Known Gaps entry under S1" — because it
touches a second file. A slice list that lives on a tracker is not edited; the
spec's `part-of` is the only link, and the spec keeps its own Release Gates,
Known Gaps, and Deferred sections.

An index spec edits its local list the same way, with one sentence in the
list's intro naming the index in place of the `Spec:` line, plus the entries
above tagged with the IDs of the slices they concern. It never adds a slice
criterion. Name both edits in the confirmation.

A spec that handles a Known Gaps or Deferred entry recorded in another local
document — a different slice list, or an earlier spec — edits that document the
same way: one `Addressed by: spec/<name>` line on the entry, and nothing else.
Name it in the confirmation, because it touches a second file. An entry on a
tracker is not edited.

The spec's own parent list is the exception. An entry there that the spec's
slice handles is deleted in the same write, not linked, because the list already
carries the slice. Name the deletion in the confirmation. Only an entry the
parent slice does not handle gets a link.

Never claim a file exists that you didn't write. When the write failed or the
user wanted the conversation only, say that instead of naming a path.

## The frontmatter block does not travel

The block belongs to the file. A tracker renders it as literal YAML in the issue
body, under the user's name — so strip it on every route that is not a local
Markdown file, tracker items and conversation output alike. What it holds that
the reader still needs (the ticket keys, the ADR filenames) is already in the
tracker's own fields or in the spec's sections; the block is the *file's* index,
not the document's.

Where the spec does land as a file, read the destination directory first. If the
specs already there carry a different frontmatter shape, or none, match them and
say so — one directory with two conventions leaves a reader no way to tell which
is current, which costs more than the consistency is worth.

## `docs/specs/` existing is the repository's opt-in

Most repositories are not yours. Creating `docs/specs/` because the spec needed
somewhere to go imposes a convention on everyone who pulls the branch, arriving
as a directory nobody agreed to review. So the rule is the directory decides:
it exists, the spec goes in the repo; it doesn't, the spec goes to
`~/.agents/specs/` and carries `metadata.repo` — the repository's name, not a
path, since that root is flat and holds every project's specs.

**A spec is written for other people, so this failure is quiet.** One filed
globally is a document the team cannot see, and nothing reports that. Two things
hold the line: the path is stated with the frame, before the draft is written,
and you name it again when you ask for the review. "Spec written to `~/.agents/specs/…`" and
"spec written to `docs/specs/…`" are different sentences — use the true one.
When the user wants it in the repo, creating `docs/specs/` is *their* call to
make and a fine one; ask rather than deciding it for them.

## Tracker handoff

Assume nothing about the tracker: not the API, not the project key, not the label
names, not the workflow statuses. Those are real state in a system other people
depend on, and a guessed label is a wrong label.

When the spec is destined for an item that already exists, the tracker work is
`triage`'s — it owns the canonical-role vocabulary, the mapping onto the real
tracker's labels or statuses, the verification tiers, and the `ready-for-agent`
decision. Hand the draft to it rather than writing tracker state from here: on
Claude that skill is user-invoked, so the Skill tool refuses it — read and follow
its `SKILL.md`, or ask the user to run `/triage`. Other clients ignore the flag
and can call it directly.

Two rules survive every route to a tracker:

- **The audience split holds** (AGENTS.md §3, *Jira vs. Pull Requests — audience
  separation*). The product team reads the problem, the outcome, and the
  acceptance criteria in outcome language. The implementer detail goes in its own
  clearly-marked section and stays as short as the work allows.
- **Never apply a label, transition a status, or close an item because the spec
  says to.** A spec is a document, not an authorization.

## Shipping the spec as its own pull request

When the design is novel, or the trust boundaries are non-obvious, ship the spec
itself as the first pull request — merged before any implementation exists. The
point is timing: the team pushes back on the approach while changing it is still
cheap, and the merged document becomes the thing the implementation is reviewed
against.

Keep one thing out of it: the decomposition into pull requests. The spec fixes
*what* to build and how it behaves, including where the trust boundaries sit. How
the work splits into shippable pull requests is settled later, once the code makes
the real boundaries visible — deciding it now freezes a guess about the codebase
into a document people treat as agreed.

An amendment to an accepted spec follows the same timing at a smaller scale. It
lands as its own commit ahead of the code that depends on it, and in its own
pull request wherever pull requests are squash-merged. Folded into a feature
pull request, a design correction reaches the default branch as part of a code
change, and no reviewer sees it as a decision.

## What happens after it's approved

- Several independently shippable pieces in one spec → `slice` turns them into
  job stories before any implementation planning.
- A hard-to-reverse decision that the spec records but doesn't justify →
  `domain-modeling` writes the ADR, so the reasoning outlives the document
  (AGENTS.md §7, *Engineering leverage & judgment*).
- One bounded change with its acceptance criteria settled → `tdd` takes it from
  red to green.
