---
name: lore
description: Write a lore note — the in-tree record of what a piece of work taught about the codebase, kept next to the code instead of in a PR description nobody reads twice. Use when asked to write, add, or update lore, to put an implementation summary in the lore folder, to record what an investigation or root-cause analysis found, or to capture what a session learned before the context is gone. Most work earns no note, and this says so rather than writing one. Not for the PR description or commit message of a change, not a status update, and not context handed to another session.
argument-hint: "[what the note is about]"
---

# Lore notes

A lore note records **what the work taught about the codebase** — the mechanism that cost hours to find, the alternative that was tried and rejected, the thing deliberately left broken. It lives in the repository, so it survives the branch, the PR, and the next context window.

Subject: `$ARGUMENTS`. Empty means the note covers whatever the session just finished — say what you think that is before writing, so a wrong guess costs a sentence rather than a file.

Everything else about the change already has a home. The commit says why this diff. The PR description says what changed and how it was tested. The ADR records the decision the codebase must live with. **A lore note that repeats any of them is waste** — it costs a reader a stop and teaches them the directory is filler. [BOUNDARIES.md](references/BOUNDARIES.md) has the full map.

## When to use this skill

- Asked to write, add, or update lore, or to file an implementation summary in the `lore` folder
- An investigation, root-cause analysis, or harden pass turned up something the diff won't show
- A session found non-obvious behavior in a dependency or in code nobody on the team wrote
- Work spanned several PRs and no single PR description holds the arc
- Not for the PR description, the commit message, or the branch name — `pull-request` and `git-commit`
- Not for a hard-to-reverse architectural decision — that is an ADR, via `domain-modeling`
- Not for seeding the next session's context — that is `agent-handoff`
- Not for a status update to a person — that is `standup`
- Not for explaining code to the user right now, with no file written — that is `explain`

## The two gates

Both must pass before a single word gets written.

### 1. Find where the note goes

```sh
if ! top=$(git rev-parse --show-toplevel 2>/dev/null); then
  echo "not inside a repository"
elif [ -d "$top/lore" ]; then
  echo "$top/lore"
else
  echo "no lore directory: $HOME/.agents/lore"
fi
```

The repository's `lore/` when it exists. **When it doesn't, the note goes to `~/.agents/lore/` and carries `metadata.repo`** — never create `lore/` in a repository that doesn't have one, don't substitute `docs/`, and don't write a `lore/README.md` telling the team how notes should look. The directory existing is how a repository opts in; most repositories belong to other people, and this convention is personal. A path the user named beats both. Say which path you wrote to ([KINDS.md](references/KINDS.md#where-the-note-goes)).

The repository is the one the work was in, which may not be the session's directory. Ask when you can't tell which that is: the session isn't inside a repository, the work spanned several, or it seems to belong to a different one from the session's. When the conversation already names the repository, use it without asking. Ask too when the destination is missing or refuses the write. Never settle it by writing to a temp or scratch directory, the parent of the repository, or anywhere else as a stand-in.

### 2. The note survives the deletion test

Ask it literally: **if this note vanished, what would the next person have to rediscover?**

If the answer is "nothing — they would read the diff, the PR, or the commit", there is no note to write. Say that in one line and stop. Most work does not earn one, and the alternative is a directory of files restating diffs — which is how a lore directory becomes something nobody opens.

A note passes the gate when it holds at least one of these four. Worked examples of each, drawn from real findings: [BOUNDARIES.md](references/BOUNDARIES.md).

| It records | Because |
| --- | --- |
| Mechanism in code you didn't write | A framework or library that defies its own docs is not in anyone's diff |
| A rejected alternative | The diff shows what was built, never what was tried and abandoned |
| Something deliberately left alone | Reviewed-and-not-changed leaves no trace at all |
| A cross-PR arc | No single PR description spans a four-PR migration |

`path:line` anchors are not a fifth category — they are how the four above get recorded. A note whose only content is where the scary code lives fails this gate.

## Workflow

### 1. Run both gates

In order. Gate 1 is a directory check; gate 2 is a question you answer out loud before writing. If gate 2 produces only "it summarizes the change", stop.

### 2. Find what the note can point at

A note may cite a spec, slice list, or ADR only if whoever reads it can open that file from where the note lives. A repo's `lore/` is read by teammates, so it points only at siblings tracked in that repo. `~/.agents/lore/` is read by the maintainer, so it may point at anything under the same `metadata.repo`. The full table is in [KINDS.md](references/KINDS.md#what-the-note-can-point-at).

Find the siblings by `topic`, in the repo and in the global roots:

```sh
top=$(git rev-parse --show-toplevel)
repo=$(basename "$(git remote get-url origin 2>/dev/null || echo "$top")" .git)
grep -rlE '^ *topic: <topic> *$' "$top/docs" 2>/dev/null
grep -rl "repo: $repo\$" ~/.agents/specs ~/.agents/plans ~/.agents/slices ~/.agents/adr 2>/dev/null |
  while read -r f; do grep -lE '^ *topic: <topic> *$' "$f"; done
```

Then check every hit the way a teammate's clone would see it. Run it from inside the repository:

```sh
git -C "$(git rev-parse --show-toplevel)" ls-files --error-unmatch -- docs/specs/<file>.md >/dev/null 2>&1 && echo tracked
```

A file that exists is not enough; an uncommitted or ignored one is absent from a teammate's clone. When a sibling fails the check and the note is in the repo's `lore/`, the note carries no slice ID, spec name, ADR reference, or `~/.agents` path, and the template's `part-of` and `adrs` lines are deleted. In a note that has frontmatter ([step 4](#4-write-it)), `tickets`, `prs`, and `topic` stay, and the sibling's `topic` is the one to copy so the maintainer's own grep still joins them. A full URL the team can open, such as a Confluence page or an ADR in another repository, may appear in the body as a plain link, but never as a bare ID.

### 3. Pick the kind and check for a predecessor

Five kinds, one per note — `plan`, `implementation`, `investigation`, `decision`, `operation`. What each is for, and where a harden pass lands: [KINDS.md](references/KINDS.md).

Then look for what this note continues:

```sh
grep -lE '^ *topic: <topic> *$' <directory from gate 1>/*.md
```

The pattern matches the whole line: without the anchors, `invites` also finds `invites-bulk`.

Where the notes carry no frontmatter there is no `topic` to match, so search the filenames and headings for the ticket key and the subject instead. Leave a predecessor found that way unedited: it has no status to flip, and the new note's lead paragraph names it.

In `~/.agents/lore/`, count only hits whose `metadata.repo` is this repository: the same `topic` can belong to another project there.

A match is related work, not automatically a predecessor. Read it, then ask whether this note replaces what it says:

- **It does** — it corrects the earlier conclusion, or it closes out a `plan`. The earlier note gets `metadata.status: superseded` and this one lists it in `metadata.supersedes`. The arc is the value, so never edit the predecessor's body to hold the new finding.
- **It doesn't** — both are still true, like two separate findings about one feature. Leave the earlier note `current` and `supersedes` empty; the shared `topic` already joins them. Retiring a note that still holds hides it from everyone who searches for what is current.

The edit that marks the earlier note `superseded` also adds `metadata.superseded-by` with this note's filename, so a reader who lands on the old one finds the new one. Those two fields are all a merged note takes; its body stays frozen. The rule every authored file shares is in `~/.agents/references/DOCUMENT-STATUS.md`.

### 4. Write it

**In a repository's own `lore/`, match the notes already there.** Before copying the template, list the five newest with their first lines:

```sh
find "<directory from gate 1>" -maxdepth 1 -name '[0-9]*.md' | sort | tail -5 |
  while read -r f; do echo "${f##*/}: $(head -1 "$f")"; done
```

- **No first line is `---`:** this note has no frontmatter either. Drop the template's whole `---` block and start at the `#` heading. The ticket key goes in the heading as well as the filename, and a note that replaces an earlier one names that file in its lead paragraph.
- **The filenames use another date pattern**, such as `20261209-1432-…`: use theirs.
- **They disagree with each other:** follow the majority of the five.
- **Nothing is listed:** the notes may carry no date. Run it again with `-name '*.md' ! -name README.md` in place of `-name '[0-9]*.md'`, and match what turns up, undated filenames included.
- **Still nothing, or the directory is `~/.agents/lore/`:** use the template's frontmatter and the filename below as they are.

Say in one line that you matched the directory. The body rules below apply either way.

Copy [templates/lore-note.md](templates/lore-note.md) to `<YYYYMMDDHHMMSS>-<kebab-slug>.md` directly in the directory gate 1 settled on, and draft it there: a draft is not a temporary file, whatever the host says about where those go. Take the timestamp from `date +%Y%m%d%H%M%S` and never from memory. When the work is related to a ticket or GitHub issue, prefix the slug with the lowercased key or `gh-<number>` — e.g. `proj-482-teammate-invites` — and record it in `metadata.tickets` when the note has frontmatter. Never put a roadmap number, slice ID, or other ordinal in the slug or the frontmatter `name` (`s2`, `slice-1`, `r4-1`, or a legacy slice ID such as `q8` or `s1a`), at the start or the end: `catalog-write-traps-in-q8` is `profile-field-catalog-write-traps`. `KINDS.md` has the rule.

Fill the frontmatter if the note has any, then the lead paragraph, then only the sections that have something in them. **Omit every empty section** — a heading with nothing under it is the filler this skill exists to prevent (AGENTS.md §8).

Five rules decide the prose:

- **Never narrate the diff.** No file-by-file walk, no changed-files list, no test counts. All three are in the PR.
- **Every claim about code carries `path:line`.** It is what makes the note checkable a year later, when the line has moved and the claim has to be re-verified.
- **Present tense for what is true, past tense for what was done.** A note written in the future tense is a plan wearing an implementation's clothes.
- **500 words, and that is a ceiling rather than a target.** Past it the note is a subsystem manual, which has a different lifetime and needs a home that gets updated in place — say so and stop rather than growing it.
- **Hold the prose to AGENTS.md §8 (*Writing for a human reader*).** When it reads wrong and §8 doesn't name the tell, look it up in the `sharpen-prose` skill's [PATTERNS.md](../sharpen-prose/references/PATTERNS.md) — the pattern list only, not that skill's edit workflow.

### 5. Reread, then stop

Reread the draft once, as the next maintainer would, with no ticket, PR, or spec open beside it. Cut filler and add no claim. Leave the frontmatter, every `path:line` anchor, and the constraint behind each rejected alternative as written. Check that no slice ID, spec name, ADR reference, or `~/.agents` path survived that step 2 ruled out. Check the filename and the frontmatter `name` for an item number or slice ID whatever step 2 found: a note whose `part-of` may cite the slice still keeps its ID out of both. The reread runs on the draft only, because a merged note's body is frozen.

Do not commit it. The note is part of the change and gets staged with everything else, by `git-commit`, when the user asks.

## Gotchas

- **Never impose this on the repository.** No `lore/README.md`, no edit to a tracked `CLAUDE.md`, `AGENTS.md`, or `.claude/commands/` file to make the team follow it. In a shared repo those files are everyone's; this convention is one person's. The notes themselves are additive and land in a normal commit.

- **Never restructure someone else's lore.** Existing files predate this convention and most were written by other people or other tools. Adding frontmatter to them, retitling them, or "fixing" their sections is churn in a shared repo that buys the user nothing. Flipping `metadata.status` on a note that already *has* frontmatter is the one exception, and it is maintenance rather than restructuring — [KINDS.md](references/KINDS.md) has when.

- **The note comes after verification, never from the plan.** A note written mid-work records what was believed, and the belief is usually what changed. Write it once the work holds.

- **Don't edit a merged note except to mark it superseded.** A dated record that gets rewritten is not a record. A root-cause note whose conclusion is corrected a week later ends up contradicting its own filename — that correction is a second note, not an edit.

- **A `plan` note is closed out, not deleted.** When the implementation note lands, flip the plan to `metadata.status: superseded` and name it in the successor's `metadata.supersedes`. Deleting it erases the arc, which is the part a PR description can't hold.

- **`kind: operation` is usually not worth writing.** A backport or cherry-pick whose note would be a lead paragraph plus a commit list fails gate 2. Write one only for the conflict resolution that will recur.

- **Don't reach for lore when the finding has a stronger home.** A decision that is hard to reverse, surprising, and the result of a real trade-off is an ADR — all three, or it is lore. A convention that should govern every future edit of a file type is a path-scoped rule, via `agent-rules`.

- **A subject handed to you may carry a private label.** A caller such as `feature-dev` passes "the slice" as the subject, and that can arrive as `S2` or a spec name from a list in `~/.agents/slices/`. When step 2 says the target is out of reach, write what the label stood for, in words: the behavior the slice delivers, the constraint the spec set. The note has to read correctly with every private artifact deleted. Even when the slice list is in reach, the label stays out of the filename and `name`: "traps in S2" becomes the traps in what S2 builds.

- **Take the timestamp from `date`.** Both the filename prefix and the sort order depend on it, and a wrong one puts the note in the wrong place in the arc forever.

## Troubleshooting

| Issue | Solution |
| --- | --- |
| A command or workflow says to write lore, but gate 2 fails | The gate wins. Say in one line what the note would have restated and where that already lives, then skip it. |
| The repo has no `lore/` | Write to `~/.agents/lore/` with `metadata.repo`, and say that's where it went. Don't create the repo directory and don't substitute `docs/` — whether the repo gets one is the team's call, not this note's. |
| The repo has `lore/`, but its specs, slice lists, or ADRs live in `~/.agents`, another repo, or a tracker | Cite none of them by ID, name, number, or local path, and delete `part-of` and `adrs`. A full URL the team can open is fine in the body. Keep `tickets`, `prs`, and `topic`. Say in one line which siblings you left out and why. |
| The finding is worth 3,000 words | Then it isn't a note. Say so — a subsystem reference has a different lifetime and needs a home that gets updated in place, which a dated file never gets. |
| The repo's existing notes have no frontmatter | Neither does yours. Match them and say so ([step 4](#4-write-it)). |
| Two notes for one piece of work, hours apart | One supersedes the other. Pick the one that turned out to be true, flip the other, and link them by `topic`. |
| Unsure whether it's lore or an ADR | Apply the three ADR tests (hard to reverse, surprising, real trade-off). All three hold → ADR via `domain-modeling`. Any missing → lore. |
| Unsure whether it's lore or the PR description | Ask which one outlives the branch and is readable with no network. If the answer is "either", it's the PR's. |
| The user wants a note on every change | Say once what that produces: a directory whose signal-to-noise drops until nobody opens it. Then follow their call — it's their directory. |
| You read a note whose body no longer matches the code | Flip it to `metadata.status: historical` in that turn, if it has frontmatter to flip. Nobody sweeps the directory, so this is the only moment that information exists — [KINDS.md](references/KINDS.md). |

## References

Read these when a step points at them.

- [BOUNDARIES.md](references/BOUNDARIES.md) — the overlap map against commits, PRs, ADRs, handoffs and status updates, with the failure each overlap causes
- [KINDS.md](references/KINDS.md) — the five kinds, every frontmatter field and why two obvious ones are absent, supersession, and the discovery queries
- [templates/lore-note.md](templates/lore-note.md) — the template to copy
