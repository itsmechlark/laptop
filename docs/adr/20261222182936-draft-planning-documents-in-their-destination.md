---
name: draft-planning-documents-in-their-destination
description: Why specs, PRDs, plans, slice lists, and lore notes are written to their final path from the first draft instead of after approval.
metadata:
  status: accepted
  topic: artifact-frontmatter
---

# Draft planning documents in their destination

Amends [ADR 0014](0014-fall-back-to-a-global-home-when-the-repo-has-not-opted-in.md).
Where an artifact lives is unchanged. What changes is its rule that
`draft-spec`, `draft-prd`, and `slice` ask before they write at all.

**Context:** Those skills held the draft in the conversation until the user
confirmed it. A long document needs a file before then: the cold read takes a
path, and so does a user who wants to read it properly. With no sanctioned
place for an unconfirmed draft, agents put it in a temp or scratch directory,
or in `~/Codespace` beside the repositories, where the user could not easily
find or open it.

**Decision:** `draft-spec`, `draft-prd`, `draft-plan`, `slice`, and `lore` settle
the path first and write the draft there. The order is the path the user named,
then the repository's opt-in directory, then the global root. Later revisions
edit that file.

- `metadata.status: draft` marks a planning document as not yet agreed.
  Confirmation flips it to `accepted`. Plans and slice lists, which used to be
  born `accepted`, now start as `draft` too. Lore keeps its own statuses,
  because a note is written after the work is verified.
- The skill asks only when the path is unclear: the session is outside a
  repository, the work spans several or seems to belong to a different one, or
  the destination is missing or refuses the write. A repository the conversation
  already names needs no question.
- Plan mode blocks the write by design, so there the path is stated and the file
  is written right after exiting, as `feature-dev` already does for slice lists.
- A draft already at the destination for the same work is revised, not joined by
  a second one.
- A temp directory, a scratch directory, and the repository's parent are never
  stand-ins.
- Edits to other documents, tracker writes, and commits still wait for the user.

**Consequences:** An abandoned draft now leaves a file behind, possibly
untracked in a repository. The skill offers to delete it when the user turns the
document down. A spec filed globally is still invisible to the team, so the
skill gives the full path when it asks for the review.

**Rejected:** A dedicated drafts directory under `~/.agents/`. It would need a
write grant in every client and a move on approval, and the user would still
have two places to look.
