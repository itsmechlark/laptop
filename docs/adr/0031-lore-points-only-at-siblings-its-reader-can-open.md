---
name: lore-reachable-pointers
description: Why a lore note cites a spec, slice, or ADR only when its reader can open it, and the two optional keys that carry the pointer.
metadata:
  status: accepted
  topic: artifact-frontmatter
---

# Lore points only at siblings its reader can open

Builds on [ADR 0013](0013-one-frontmatter-shape-for-authored-artifacts.md) and
[ADR 0014](0014-fall-back-to-a-global-home-when-the-repo-has-not-opted-in.md).
It changes the lore row of 0013's table, which listed six keys.

**Context:** ADR 0014 lets each artifact land in the repository or in a global
root depending on whether the repository opted in, per artifact. So a repository
can have `lore/` and no `docs/specs/`, `docs/slices/`, or `docs/adr/`. The
specs, slice lists, and ADRs for that work then sit in `~/.agents/` or a tracker.
A lore note in that repository is committed and read by teammates, but nothing in
the skill stopped it from citing `S2`, a spec name, or an ADR number that only
resolves on the maintainer's machine. `feature-dev` makes it likely: it gives
lore "the slice" as the subject, and the subject arrives carrying the label.
The `topic` row also claimed a join across spec, plan, and lore that a teammate
cannot follow when the spec is private.

**Decision:** A pointer is allowed only if whoever reads the note can open its
target from where the note lives.

| The note lives in | The sibling lives in | Allowed |
| --- | --- | --- |
| the repo's `lore/` | the same repo, tracked | `part-of`, `adrs`, ADR numbers in the body |
| the repo's `lore/` | `~/.agents/*`, another repo, a tracker alone, or an untracked file | no ID, name, number, or local path; a full URL the team can open, as a plain link in the body |
| `~/.agents/lore/` | anywhere on the machine, same `metadata.repo` | all |

The lore note gains two optional keys under `metadata`, copied from the spec
template so no new vocabulary appears: `part-of` (`slice/<list>#<id>` or
`spec/<name>`) and `adrs` (numbers from the repository's own `docs/adr/`). Each
is deleted when its target is out of reach. `tickets`, `prs`, and `topic` stay
either way: the tracker and GitHub are reachable, and `topic` is a bare word.
Reachability is checked with `git ls-files --error-unmatch`, because a directory
that exists says nothing about whether a given file is in a teammate's clone.

The body follows the same rule. A private label is replaced by what it stood
for: the behavior a slice delivers, the constraint a spec set. The note must
read correctly with every private artifact deleted.

**Consequences:** A shared note never contains a dangling reference, and one
filed globally keeps the full thread. Lore gains two keys, though a note
carries one only where it can resolve. The check runs at write time. A target
that is tracked today can move into a tracker later, which `name` as stable
identity softens but does not prevent. A note moved from `~/.agents/lore/` into
a repo is checked again. `feature-dev` and `slice-builder` now pass the slice to
lore by what it delivers, not by its ID. `draft-spec` has the mirror fault, which
this ADR leaves alone: its `part-of` carries no reachability condition, so a spec
in `docs/specs/` can point into `~/.agents/slices/`.

**Rejected:** No new keys, relying on `topic` alone. It avoids touching 0013,
but an in-repo slice and its note then have no exact pointer between them, and
writers fill the gap with an ID in the body, which is the failure this ADR
removes.

Also rejected: allowing the pointer and letting the reader find out. A dangling
`S2` in a committed note reads fine and resolves nowhere, and nobody sweeps lore
to catch it.
