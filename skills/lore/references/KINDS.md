# Kinds, frontmatter, and finding a note again

## The five kinds

One per note. The kind tells a reader whether to trust the note before reading
it, which is the single most useful bit in the frontmatter.

| `kind` | Records | Trust it? |
| --- | --- | --- |
| `plan` | What the work intends to do, written before it happens | **Predictive.** Usually wrong in part by the end; expect a successor |
| `implementation` | What shipping the work taught about the code | Descriptive — probably still true |
| `investigation` | A question answered: root cause, gap analysis, a standing known issue | True as of its date; the bug may since be fixed |
| `decision` | A choice with real alternatives, below the ADR threshold | Durable until something reverses it |
| `operation` | Mechanical repository work — backport, cherry-pick, release | Expires with the release. Rarely earns a note at all |

**A harden or assessment pass is not its own kind.** It lands as
`investigation` when it only reviewed, or `implementation` when it also changed
code. Either way its most valuable section is *Deliberately not done*, which is
the part a diff can never hold.

**A known issue is `investigation` with `status: current`.** It needs no special
kind — it is findable because its status says it still describes reality.

## Frontmatter

Three keys at the top level, the same shape every artifact these skills author
uses — a spec, a plan, an ADR, and a lore note all open identically, and
`metadata.topic` is what threads them together.

```yaml
---
name: rate-limiting
description: Why the limiter counts requests after auth, not before.
metadata:
  kind: implementation
  status: current
  topic: rate-limiting
  tickets: [PROJ-482]
  prs: [1174]
  supersedes: []
  part-of: slice/rate-limiting#S2   # only when that file is tracked in this repo — see "What the note can point at"
  adrs: [20261001114038-limiter-after-auth.md]   # only when docs/adr/ is this repo's
  repo: billing-api     # only in ~/.agents/lore/ — see "Where the note goes"
---
```

| Field | Purpose |
| --- | --- |
| `name` | Stable identity, deliberately **not** the filename slug — the filename leads with a timestamp nobody cites, and a note that gets renamed keeps its `name` |
| `description` | Required, and short: one line, under 120 characters, no wrapping. It says when a reader should open the note, which is a different job from the title that says what it records |
| `metadata.kind` | One of the five above |
| `metadata.status` | `current` (still describes the code) · `historical` (was true at its date, the code has moved) · `superseded` (a later note replaces it) |
| `metadata.topic` | Kebab-case join key. **The most important field** — it is what clusters plan → implementation → harden for one piece of work, which filenames only do by accident. When a spec, plan, or ADR for the same work exists anywhere on this machine, copy its `topic` so the maintainer's own grep joins them. A teammate can follow that thread only through siblings tracked in the repo |
| `metadata.tickets` | Ticket keys, so the note is reachable from the tracker |
| `metadata.prs` | PR numbers. Load-bearing: this is the *pointer* to where the change narrative lives, which is how the note avoids restating it |
| `metadata.supersedes` | Filenames this note replaces. Empty list when none |
| `metadata.part-of` | The nearest parent, type-qualified as the spec template writes it: `slice/<list-name>#<id>` or `spec/<name>`. One value. **Present only when the reader can open that file** — see "What the note can point at". Omit the line otherwise |
| `metadata.adrs` | Filenames of the ADRs the note rests on or produced, from this repository's `docs/adr/`. **Present only when `docs/adr/` is tracked in this repo.** An ADR kept in another repo, a wiki, or `~/.agents/adr/` has no path a teammate can resolve; omit the line. In `~/.agents/lore/` a filename resolves in `~/.agents/adr/` |
| `metadata.repo` | The repository's name — `billing-api`, not a path and not an owner-qualified slug like `acme/web`. Required in `~/.agents/lore/`, omitted in a repo's own `lore/`. Take it from the remote's basename, else the toplevel directory's, so a worktree or a renamed clone doesn't change it |

`status` is the only one of these you may edit after merge, along with the
`superseded-by` that goes with it, and `historical` is
the reader's call — both below. Everything under `metadata` is this note's own;
only `topic` is shared, and it is copied from the spec or plan rather than
invented here. With no spec or plan on the machine, `topic` is chosen here.

### The lore directory's existing convention wins

Read what is already in `lore/` before writing any note. Where the notes
there carry a different frontmatter shape, or none, **match them and say so** —
a directory holding two conventions gives a future reader no way to tell which
one to follow, and this shape is not worth that. Adopt it in a directory these
skills established, or one holding nothing that contradicts it. Migrating a
directory you own is a deliberate change of its own, never a side effect of
writing the next note.

### Two fields deliberately absent

Both are near-universal in notes written before this convention, and both are
waste:

- **`date`** — the filename already begins with `YYYYMMDDHHMMSS`. A second copy
  is one more thing that can disagree with the first.
- **`branch`** — dead within a week of the merge, and `prs` reaches the same
  work without going stale.

### `status` is the only thing you may edit after merge

A merged note's body is frozen. When a later note supersedes it, flip its
`status`, add `superseded-by` with the later note's filename, and touch nothing
else. Rewriting the body to hold a newer finding
destroys the dated record, which is the entire reason the file has a timestamp
in its name.

### Who sets `historical`, and when

Nobody sweeps the directory. `status` would be worthless if keeping it accurate
required a scheduled pass, because that pass never happens and every note stays
`current` forever — at which point the query that matters (`status: current`)
returns the whole directory and means nothing.

So the rule is opportunistic, and it belongs to the **reader**: when you open a
note and find its body no longer matches the code, flip that note to
`historical` in the same turn, before doing anything else. You are the only
person who will ever have that information, and you have it exactly once.

Two limits on that:

- **Only when the note already has frontmatter.** A note predating this
  convention has no `status` field, and adding one is restructuring someone
  else's file. Leave it, and say what you found instead.
- **`historical` is not a verdict on the reasoning.** It says the code moved,
  not that the note was wrong. The rejected alternative and the mechanism it
  records usually outlive the lines it points at, which is why the note is kept
  rather than deleted.

A note is never deleted for being stale. `historical` is how a directory stays
honest without anyone maintaining it.

## Where the note goes

`lore/` in the repository **when that directory already exists**. When it does
not, the note goes to `~/.agents/lore/` instead, and it carries
`metadata.repo`. Never create `lore/` in a repository that doesn't have one:
most repositories belong to other people, and a directory nobody agreed to is a
convention imposed rather than adopted.

Say which path you wrote to, every time. A note filed globally is easy to
believe was filed in the repo.

| The repo has `lore/` | Write to | `metadata.repo` |
| --- | --- | --- |
| Yes | `lore/` | Omitted — the location already says it |
| No | `~/.agents/lore/` | Required |

`~/.agents/lore/` is flat and holds every project's notes, so `metadata.repo` is
what separates them — `topic` is only unique within one project, and two
codebases with a `billing` topic would otherwise collide. When the directory is
missing, `mac` has not run on this machine: say so in one line and ask where the
note should go rather than creating it or picking somewhere else.

## What the note can point at

A pointer is allowed only if whoever reads the note can open its target from
where the note lives. `part-of`, `adrs`, a slice ID, a spec name, an ADR
reference in the body, and a path under `~/.agents/` are all pointers.

| The note lives in | The sibling lives in | Allowed |
| --- | --- | --- |
| the repo's `lore/` | the same repo, tracked (`docs/specs/`, `docs/slices/`, `docs/adr/`) | `part-of`, `adrs`, ADR links in the body |
| the repo's `lore/` | `~/.agents/*`, another repo, a tracker alone, or an uncommitted or git-ignored file | No slice ID, spec name, ADR reference, or local path, in the frontmatter or the body. `part-of` and `adrs` are deleted. A full URL the team can open may appear in the body as a plain link |
| `~/.agents/lore/` | anywhere on this machine, under the same `metadata.repo` | All of them |

`tickets`, `prs`, and `topic` are always allowed. The tracker and GitHub are
reachable, and `topic` is a bare word rather than a pointer.

A note moved from `~/.agents/lore/` into a repo's `lore/` is a new case: run the
check again and strip whatever no longer resolves before it is committed.

Check a sibling the way a teammate's clone would:

```sh
git -C "$(git rev-parse --show-toplevel)" ls-files --error-unmatch -- docs/specs/<file>.md >/dev/null 2>&1 && echo tracked
```

[SKILL.md](../SKILL.md#2-find-what-the-note-can-point-at) has the query that finds the siblings by `topic`.

A directory that exists is not enough: a spec that is uncommitted or ignored
fails, because it is absent from the clone.

When the sibling is out of reach, put in words what the label would have said.
`S2 of the invites list` becomes the behavior the slice delivers; "per the spec"
becomes the constraint the spec set. The note must read correctly with every
private artifact deleted.

## Filename

```
lore/<YYYYMMDDHHMMSS>-<kebab-slug>.md
~/.agents/lore/<YYYYMMDDHHMMSS>-<kebab-slug>.md
```

From `date +%Y%m%d%H%M%S`, never from memory — leading zeros included. The kebab-slug
is lowercase and hyphenated, and names the *subject*, not the genre: `kind`
already carries the genre, so `-plan` and `-harden` suffixes are redundant.

When the work is related to or created because of a ticket or GitHub issue,
**prefix the slug with the lowercased ticket key or `gh-<number>`** so the file
sorts and greps with its tracker context:
`20261008143000-proj-482-teammate-invites.md`,
`20261008143000-gh-42-rename-saved-reports.md`. The same key belongs in
`metadata.tickets`. When there is no ticket, the slug is the subject alone.

**The slug never carries an ordinal.** The timestamp is the only ordering a
filename holds, so a roadmap number, an item number from the planning chain
(`s2`, `p1`, `d3`, `q2`, `u4`, `c1`, `t5`: slice, PRD requirement, decision,
open question, user story, discovery check, plan task), a spec or plan number,
or an ADR number has no place in it:
`20261201130100-proj-482-s2-teammate-invites.md` is
`20261201130100-proj-482-teammate-invites.md`, and `r4-1-questionnaire-completion`
is `questionnaire-completion`. It holds wherever the number sits: a trailing
`-in-q8` or `-in-the-s1a-closeout` is the same ordinal as a leading `s2-`, so
`catalog-write-traps-in-q8` is `profile-field-catalog-write-traps`, named for
what the slice delivers. It holds for any list's own IDs too, not only the
letters above: a legacy slice ID (`q8`, `s1a`, `m1`, `rs10`) is a number, though
it can read as a word. The frontmatter `name` follows the same rule, and
so does a `metadata.topic` chosen fresh; a topic copied from a sibling is copied
as it stands, since a changed one no longer joins. Name the file for what the
work delivers. The ticket key says which effort it belongs to, and
`metadata.part-of` says which slice. A product or technology name that only
looks like a label (`r2-media-storage` for Cloudflare R2, `s3-uploads`) is a
word, not an ordinal, and stays. A name already filed keeps its number:
renaming it breaks every `part-of` and `Spec:` line that cites it, so the rule
binds new names only, and an index spec still takes its list's name as filed.
This is the one rule for every artifact these skills file: lore notes, specs,
plans, PRDs, slice lists, ADRs, handoffs, traces, and out-of-scope records.

## Finding a note again

There is no index file, on purpose: an index lists filenames and rots the moment
one is added. The frontmatter is the index — which is what `description` is for,
and why it is required. The queries below don't fix where a field starts, so they
match whether it sits at the top level or nested under `metadata:`.

```sh
# the index: every note, one line each
grep -h 'description:' lore/*.md

# every note on one piece of work, in order
grep -lE '^ *topic: rate-limiting *$' lore/*.md

# what still describes the code
grep -l 'status: current' lore/*.md

# standing known issues
grep -l 'status: current' lore/*.md | xargs grep -l 'kind: investigation'

# reachable from a ticket
grep -l 'PROJ-482' lore/*.md

# notes predating the convention — honest about what was never converted
grep -L '^---$' lore/*.md

# cross-references that no longer resolve
grep -hoE 'lore/[A-Za-z0-9._-]+\.md' lore/*.md | sort -u |
  while read -r r; do [ -f "$r" ] || echo "missing: $r"; done
```

That last one is worth running before adding a reference to another note. A
cross-reference to a note that was planned and never committed is trivial to
create and invisible afterwards — the link reads fine, and nothing resolves it
until someone tries to follow it.

## The template

Copy [../templates/lore-note.md](../templates/lore-note.md) and delete the sections
that have nothing in them.
