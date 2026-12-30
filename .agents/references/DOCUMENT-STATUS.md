---
name: document-status
description: What each metadata.status means, when a document may still be edited, and when new work needs a new document
---

# Document status

One definition of `metadata.status` for every file the skills write: PRDs, slice
lists, specs, plans, ADRs, lore notes, traces, handoffs, and team messages. A
skill adds only what is specific to its own file.

The rule under all of it: **a document can be edited until something final rests
on it. Then it is frozen, and new work gets a new document.**

A directory whose existing files follow another convention keeps it. Match them
and say so.

## Published

A file is **published** once it is on the default branch of the repository its
pull requests merge into, and the status recorded there is the one that counts.
A status set only in a working tree or on an unmerged branch can still change.

Check before editing a file whose status could freeze it. Fetch in a call of its
own, then read the published copy; `<path>` is relative to the repository root:

```sh
git fetch <remote>
```

```sh
git show <remote>/<default-branch>:<path>
```

An error saying the path doesn't exist there means the file isn't published.

When you can't fetch, which is common for a subagent, the copy from the last
fetch still proves a file is published. It can't prove the opposite, since the
file may have merged since. Ask whoever dispatched you to fetch; with no answer
to be had, treat the file as published and say why.

A file under `~/.agents/`, or in a repository with no remote, has no published
copy to compare. It counts as published from the moment its status is set, so
record nothing there about a build, ticks included, until the work has merged.

## The hierarchy

```text
Roadmap page          optional; a skill reads it and never writes it
└─ PRD                why, and for whom
   └─ Slice list      what ships, in which order
      └─ Slice        one shippable piece
         └─ Spec      how it behaves
            └─ Plan   the build steps
```

Levels can be missing: a spec can stand alone, and a plan can come straight from
a slice. An index spec sits directly under its slice list. ADRs sit beside the
chain, cited from any level. Lore notes, traces, handoffs, and messages record
what happened and have no children.

## PRDs, slice lists, specs, and plans

| Status | Means | Editing it |
| --- | --- | --- |
| `draft` | Written, not agreed yet | Freely. One nobody wants is deleted, or `dropped` when it is published |
| `accepted` | The user agreed to it. It never means building may start, which waits for the user to ask | With the user's yes, below |
| `done` | Delivered and merged; for a PRD, the whole outcome | Until it is published, so review can still change it. Then frozen |
| `superseded` | Replaced before it was finished | Frozen |
| `dropped` | Agreed, then abandoned with nothing in its place | Frozen |

**Editing an `accepted` document.** Show the user the change, and write it once
they agree. A request that spells out the exact edit is already the yes for that
edit; show only what else has to change with it. The status stays `accepted`.
Rewrite the text so it reads as if it had always said that: no amendment
section, no revision log, no "previously". When the accepted version is
published, also:

- append the date, `YYYY-MM-DD`, to `metadata.amended`, a list added the first
  time it is needed; several changes on one day share one entry
- commit it apart from code and ahead of the code that relies on it, or in its
  own pull request where merges are squashed; changes agreed together can share
  the commit

Numbers (`P1`, `S2`, `D3`) are never reused or renumbered once accepted.

**Supersede an `accepted` document only when its whole approach is replaced** — a
different problem, design, or sequence rather than a corrected one.

**`done` is final.** Later work gets a new document with the same `topic`, and
the old one stays `done`: it was delivered, not replaced. So a `done` document
says what was built then. Look for a newer one on the topic before relying on it.

**Older words.** Read `agreed` and `ready` as `accepted`. Don't rewrite files
that use them.

### Slices inside a list

A slice has no status field. Its state comes from its entry:

| State | How you know | What may change |
| --- | --- | --- |
| Not started | Nobody has asked for it to be built | Anything, including splitting or deleting it, with the user's yes |
| In progress | The user asked for it to be built, and it hasn't merged | Its own text, with the user's yes. It may shrink: what is cut becomes a new slice with a new number, or goes under Deferred when the user wants it but not in this sequence. It is not renumbered, replaced, or deleted while the build runs |
| Done | It has a `Landed:` line, or it merged: every criterion is ticked, or its spec is `done`, in the published copy | Nothing, except adding the ticks and `Landed:` line that record the merge |

The rest of the list stays editable: Sequence, Release Gates, Known Gaps, and
Deferred. The list is `done` when every slice is done, each has its `Landed:`
line, and no gate is left. Work wanted after that goes in a new list.

### Up and down the chain

1. **Parent first.** A document isn't `accepted` while its parent is `draft`.
   Get the parent agreed, or ask for both together.
2. **Changing a parent.** Find its children first: `part-of` and `spec` point up
   at it. Update the ones that haven't started. Raise any in progress with the
   user before the parent changes. Never touch a finished one.
3. **Finished work protects its source.** A requirement or decision delivered by
   a done slice or spec is frozen in the parent too. Changing it means a new
   requirement, with a new number, and a new slice. The new requirement says
   which one it takes over from, `**P4** (replaces P1)`, since the old line can't
   say so itself.
4. **Finishing a parent.** It is `done` only when every child is `done` or
   `dropped`.
5. **Dropping or superseding a parent.** Each unfinished child is dropped too, or
   moved to the successor. Ask which. Finished ones stay as they are.

## ADRs

An ADR records a decision, which holds or doesn't. It is never `done`.

| Status | Means | Editing it |
| --- | --- | --- |
| `proposed` | Not agreed yet | Freely |
| `accepted` | The decision holds | With the user's yes until it is published. Then frozen, typos and rotted paths included |
| `superseded` | A newer ADR replaced it | Frozen |
| `deprecated` | It no longer holds, and nothing replaced it | Frozen |

## Records

These say what was true or happened at one moment, so nobody agrees to them.

| File | Statuses | Editing it | Afterward |
| --- | --- | --- | --- |
| Lore note | `current`, `historical` (the code moved on), `superseded` | Until it is published | A new note |
| Trace | `current`, `superseded` | Never once written | A new trace, which supersedes the earlier one |
| Handoff | `open`, `done` (the work landed), `superseded` | Never once written | A new handoff. It supersedes an `open` one; a `done` one stays `done` |
| Team message | `draft`, `sent` | While it is `draft` | A new message, once the user has said this one was sent |

## What a frozen file still takes

Only its status, moved as the tables allow, and the link to its replacement.
Everything else goes in a new file, including a fix to something it got wrong.

**Superseding** takes two edits, made together:

- The new file names what it replaces in `metadata.supersedes`: a list, or a
  single filename in an ADR.
- The old file gets `status: superseded` and `metadata.superseded-by`. Add that
  field only now, never when the file is first written.

A PRD, slice list, spec, or plan is named by type and `name`, such as
`spec/deposit-refunds`, and may replace one of another type. Every other file is
named by its filename.
