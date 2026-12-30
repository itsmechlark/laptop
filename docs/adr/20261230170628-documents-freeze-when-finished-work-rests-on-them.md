---
name: documents-freeze-when-finished-work-rests-on-them
description: One frontmatter block for authored files, what each status means, and when a file stops being editable.
metadata:
  status: accepted
  topic: artifact-frontmatter
  supersedes: 0013-one-frontmatter-shape-for-authored-artifacts.md
---

# Documents freeze when finished work rests on them

**Context:** This replaces
[one frontmatter shape for authored artifacts](0013-one-frontmatter-shape-for-authored-artifacts.md).
That decision gave every file the skills write one three-key block and left
`status` to each kind of file, on the reasoning that a single list of statuses
would be too vague to answer the question each file is asked.

The block has held up. The status half drifted. PRDs, slice lists, specs, and
plans moved to one set of words in September 2026 with no ADR to say so, and the
old text still listed `agreed` and `ready`. Sharing the words did not make them
behave alike:

- An accepted spec was amended in place and dated, and an accepted slice list
  was edited without a date. An accepted PRD or plan could only be replaced,
  even for a small correction halfway through a build.
- `pull-request` marked a spec `done` before its pull request opened, while
  `feature-dev` waited for the merge.
- A `done` spec could still be edited, so the record of what shipped could
  change afterward.
- A new handoff marked the earlier one `superseded` even when that one was
  already `done`.
- Nothing covered work that was agreed and then abandoned, which left it looking
  ready to build.

**Decision:** Every authored file keeps the three-key block, and one shared file,
`.agents/references/DOCUMENT-STATUS.md`, defines what each status means and when
a file may change.

*The block.* `name` is the stable identity, never the filename. `description` is
required: one line, under 120 characters, saying when to open the file.
`metadata` holds everything else, so the top level stays at three keys.
`metadata.topic` joins the files about one piece of work. No field holds a count.
The block belongs to the file and never to text pasted into a tracker or a chat.
Where a directory already follows another convention, that convention wins.

*Status.* A file can be edited until something final rests on it. Then it is
frozen, and new work gets a new file. Four points follow:

- **The hierarchy decides when.** A PRD holds slice lists, a list holds slices, a
  slice has a spec, and a spec has a plan. Finished work freezes the lines above
  it that it delivered, and a parent finishes only after its children.
- **Published means on the upstream default branch.** A status freezes a file
  only once it is there, so a spec marked `done` in a pull request can still
  change during review. A file outside any repository freezes when its status is
  set.
- **Files share a status only where they answer the same question.** The planning
  files share `draft`, `accepted`, `done`, `superseded`, and `dropped`. ADRs keep
  `proposed`, `accepted`, `superseded`, and `deprecated`. Lore notes, traces,
  handoffs, and messages keep their own words. A word used in two places means
  the same thing in both.
- **`done` is final.** A finished file is never marked `superseded`. Later work
  gets a new file on the same topic.

| File | `name` is | `metadata` keys besides `status` and `topic` |
| --- | --- | --- |
| PRD | the outcome | `tickets`, `part-of` |
| Slice list | the feature being cut | `tickets`, `part-of` |
| Spec | the slice | `tickets`, `adrs`, `part-of` |
| Plan | the slice | `spec`, `stack`, `tickets` |
| ADR | the decision | none |
| Lore note | the finding | `kind`, `tickets`, `prs`, `part-of`, `adrs` |
| Handoff | the work | `agent` |
| Trace | the scenario | `commit` |

Each also takes `repo` when it is filed under `~/.agents/`, `supersedes` and
`superseded-by` when one replaces another, and, for a planning file, `amended`.
An out-of-scope entry and a standup journal carry no `status` or `topic`: a
rejection starts no chain, and an update spans several.

**Consequences:** A PRD or a plan can now be corrected mid-build with the user's
agreement. In exchange, a published ADR no longer takes any edit, typos and moved
paths included, and a `done` spec stays as written after later work changes the
behavior it describes. A reader has to look for the newest file on a topic.

Checking whether a file is published needs a fetch. When that fails, a skill
treats the file as published, which can cost an unneeded new file but never
rewrites a finished one.

Existing files are not migrated. `agreed` and `ready` are read as `accepted`.
Nothing enforces any of this, since these files are written in other
repositories.

**Rejected:** One set of statuses for every file. The earlier reasoning still
holds: an ADR is never finished, and nobody agrees to a trace.

Also rejected: marking a `done` file `superseded` when later work changes the
same behavior. It would point readers to the newer file, but it would also say
that delivered work was replaced before it finished, which is what the word means
everywhere else.

Also rejected: patching only the status paragraph of the earlier ADR. It is
published, and this decision is that a published ADR does not change.

**Evidence:** `.agents/references/DOCUMENT-STATUS.md`, `skills/slice/`,
`skills/draft-prd/`, `skills/draft-spec/`, `skills/draft-plan/`,
`skills/domain-modeling/`, `skills/pull-request/`, `skills/feature-dev/`
