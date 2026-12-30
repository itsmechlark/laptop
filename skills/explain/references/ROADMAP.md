# Answering a roadmap question

The question is about the plan, not the code: what is being worked on, what is pending or next, whether people can use something yet, what holds it up, or why it was decided that way. The usual reader is a product or business person who will repeat the answer to someone else, so a wrong "done" travels.

The records answer it. Read them, join them, and report what they say. You are not deciding what the plan should be, and you are not reconstructing one from the commit log.

## Find the records

**Check that this copy is current.** A feature branch or an old clone holds an old plan, and reads as confidently as the new one. Compare it with the default branch as last fetched: when `git rev-list --count HEAD..origin/HEAD` is above zero, read the records from there (`git show origin/HEAD:<path>`, `git grep <text> origin/HEAD -- docs`), or say the answer comes from an older copy.

Take the first place that holds each kind, and read what the repository says about its own records before reading them: its instruction file, then any governance or how-to-read page beside the roadmap. **Where a repository defines its stages, use its definitions and its reader-facing words**, not the ones below.

| Kind | Where |
| --- | --- |
| Roadmap | `docs/roadmap/` (its README first, then one document per capability), else `ROADMAP.md` or `docs/roadmap.md` |
| Product requirements | `docs/prds/`, else `~/.agents/prds/` |
| Slice lists | `docs/slices/`, else `~/.agents/slices/` |
| Specs | `docs/specs/`, else `~/.agents/specs/` |
| Decisions | `docs/adr/`, else `~/.agents/adr/`. A decision can also be a row in the roadmap document or the PRD |
| Declined ideas | `.out-of-scope/`, else `~/.agents/out-of-scope/`, and whatever the roadmap says it leaves out |
| Product direction | The product document the roadmap or the instruction file cites |
| Releases | The changelog or release notes, version tags, a deploy or readiness record, and the default of the switch that guards the feature |

The `~/.agents/` roots hold every repository's files side by side, so search them by repository. The name comes from the remote, because a worktree's directory is named for its branch:

```sh
repo=$(basename -s .git "$(git remote get-url origin 2>/dev/null || git rev-parse --show-toplevel)")
grep -rl "repo: $repo" ~/.agents/{prds,slices,specs,adr,out-of-scope}/ 2>/dev/null
```

**With no roadmap document, answer from the records there are, and say which.** A "why" question needs only the decision that settled it. "Can people use it yet?" becomes a product answer from the code, plus whether you found a release record. A question about progress rests on the PRDs and slice lists. Only when nothing bears on the question, say the plan isn't written down in this repository, name where you looked, add that it may live in a tracker, and stop. A plan inferred from branches and commit messages is a guess with a citation.

**Stop when the question is answered.** For an overview, read the index and each capability's own summary, and walk down the chain only for what is being built. For one capability, start with its own page, which often answers alone. Go down to its slice lists for progress, and to specs and decisions for a "why" question or one about the documents. Reading every spec to answer "what's next?" adds nothing the reader will see.

## Join them

Children point up, so walk down by searching for the parent's name:

```
roadmap/<name>  ◄── part-of ── slice list, PRD, spec with no list
slice/<list>#S2 ◄── part-of ── spec           (slice/<list> for the list's index spec)
spec/<name>     ◄── part-of ── spec           (a member of an index spec, or a follow-up)
roadmap, spec   ─── adrs ───►  decisions
```

```sh
grep -rlE "part-of: roadmap/<name>( |$)" docs/slices docs/prds docs/specs
grep -rlE "part-of: slice/<list>(#| |$)" docs/specs
grep -rlE "part-of: spec/<name>( |$)" docs/specs
```

- **Then read the links in the roadmap document's own body**, its delivery table above all. Work that serves two capabilities points at only one of them, and a spec with no `part-of` is reachable only from there.
- **`part-of` resolves by `name`**, never by the filename, which carries a number or a timestamp.
- **Take decisions from `adrs`**, on the roadmap document and on each spec under it. A spec-only walk misses the ones no spec cites. An entry may be a name, a filename, or a number, so match any of them, and check the title when a number belongs to two files. Then collect the decisions both bodies cite, linked or in plain text ("ADR 0012"): a spec with an empty `adrs` often still rests on some.
- **A superseded decision is history.** Answer from the one that replaced it, and use the old one only to say what changed.
- **`topic` finds candidates, not children.** One topic can span several documents, and older records often carry a topic of their own. Use it when `part-of` is missing, check that the candidate really is about this capability, and say the link was inferred.
- **A document without these keys still counts.** Read its title and links, and join by what it says it belongs to.

## Read progress off the right line

| To say | Read |
| --- | --- |
| Where a capability stands | The roadmap document's own stage and summary |
| What is agreed | Requirements marked accepted, not the document's existence |
| How far the work is | The slice list: slices with every criterion ticked or a `Landed:` line, out of all of them. A list marked `done` can still hold criteria nobody ticked, so read its status and any delivery record beside it before counting |
| What is being built | A slice the records say is in progress, or an authorized one that a branch or pull request has started. Authorized alone is "approved to start" |
| Whether people can use it | A release record, from the table above. A status or a merge is not one |
| What is left before release | `## Release Gates`, and any readiness page the roadmap links |
| What it waits on | Open questions and dependencies that name what they block |
| Why it is that way | The decision's context and its rejected alternatives, then the requirement that cites it. For something left out, the declined idea or the roadmap's own row, then the product direction it rests on |

Six things that read alike and are not:

- **Merged is not available, and no release record is not "unreleased".** A ticked slice or a `Landed:` line says the code is in. Say people can use it only when a record says it was released or switched on, and "not released" only when a record says that. Otherwise say it is built and you found no record of a release.
- **`done` means what the repository says it means.** It can be "the code is in", "shipped", or "what was agreed is finished", with most of the capability still proposed. When the document also has a stage, report the stage.
- **Accepted is not started.** An accepted document or list is agreed. Building waits for the owner to ask for a slice. A `dropped` one was agreed and then abandoned, so it is no longer planned.
- **`done` describes the day it shipped.** A finished spec is never edited afterward, so look for a newer document on the same `topic` before saying how something behaves now.
- **The back end is not the feature.** When the server side is finished and the screens aren't, say who can do what today, which is often nobody.
- **Planned is not promised.** Give no date and no estimate the records don't give. "The records don't give a date" is the answer to "when?".

An open branch or pull request (`gh pr list`, `git branch -a`) is evidence that someone has started, and only that. Look only for branches that match a slice not yet landed: a squash merge leaves its branch looking unmerged for good, so check `gh pr list --state merged --head <branch>` before calling one unmerged work. A local branch nobody pushed counts, and `git worktree list` shows what is checked out. When `gh` can't reach the host, say pull requests weren't checked. Report it apart from the plan: "there is also unmerged work on…".

When two records disagree, say so and say which one governs: a requirement over a summary, a slice list over a page that restates it, a later dated note over an earlier one. When the code settles it, check the code. Never take the more advanced of two claims because it is the more useful one. When the record was last changed long before related work landed (`git log -1 --format=%cs -- <file>`), say how old it is. When a record you relied on has uncommitted changes (`git status --short -- <each record>`), say the answer comes from a version others can't see yet.

## Shape the answer to the question

Answer the question in the first sentence, then add only the parts that apply.

| Asked | Deliver |
| --- | --- |
| "What's on the roadmap?", "what's ongoing or pending?" | One sentence on where things stand overall. Then a group per stage or horizon the roadmap uses, one line per capability: what it gives people, and what's next. Then what is waiting on a decision, and whose |
| "What's happening with X?" | **Where it stands**, **What people can do today**, **What's next**, **What it's waiting on** |
| "Can people use X yet?" | Yes, no, or who can, first. Then what is finished and what is missing |
| "What's blocking X?" | Each blocker and who can clear it, the ones that block release first |
| "Why did we decide X?" | The decision in a sentence, the problem that forced it, what was rejected and why, and what would reopen it |
| "When will X ship?" | The date a record gives, or that none does. Then what has to happen first |

A request that asks two of these takes the first one's shape and adds only what the second lacks. "Where is X, and what's blocking it?" is one answer with the blockers in **What it's waiting on**, starting with whatever holds up the very next step.

**Check the question's premise.** "Why did we reject X?" may be about something deferred, or never decided. When the record says otherwise, correct it in the first sentence, because the reader will repeat the premise too.

**Report a reason only as far as the records give it.** Some decisions state facts and never the argument. Give the facts, then say no reason is recorded. A motive that sounds right, such as safety or cost, is invented the moment the record doesn't name it.

When the reader says someone asked them, offer two or three sentences they can repeat, marked as your wording and not an approved statement.

Group a long list of open decisions by what each holds up, and lead with the ones that hold up a release.

Leave out a stage with nothing in it, unless that is the news: "nothing is being built right now".

**Register.** Product by default, and [PRODUCT.md](PRODUCT.md)'s translations apply. No slice, requirement, decision, or pull request number, and no status value the reader would misread. A document's `done` becomes what its stage or a release record supports: "partly built", "built, and I found no record of a release", "available". A question that names a slice, spec, or decision by its ID, or asks for the specs behind something, is an engineer's: keep the IDs and paths, and show the chain as one table, with no `From:` line, since the table already names every source:

| Slice list | Slice | Spec | Spec status | Decisions |
| --- | --- | --- | --- | --- |
| `docs/slices/…-waitlist.md` | S1, merged | `offer-a-freed-table` | done | `offer-one-guest-at-a-time` |
| | S3 | none yet | | |

Below it, list the decisions the roadmap document carries that no spec does.

**End with the sources**, on one line: `From: <title>, <title>`. Give each document's title, as a link only when the reader can open it, such as a page on the code host. Never a path. It is the one place a product answer names a document, because this reader has to be able to check or forward it.

**Say what isn't recorded**, under **What I couldn't confirm**: a capability with no document, a stage nobody set, a decision with no reason written down.

## Worked example

Question: "What's the state of the waitlist? Sales keeps asking."

> **Answer.** Guests can't use the waitlist yet. The part that keeps the list and offers a freed table is finished, and the guest's screen is being built now.
>
> **What people can do today.** Nothing new. Staff still take names by phone.
>
> **What's next.** The screen where a guest joins the list and sees their place in it. After that, the text message that tells them a table is free.
>
> **What it's waiting on.** The operations lead has to decide how long a guest has to accept a table before it goes to the next person. The text message can't be finished without that.
>
> **What I couldn't confirm.** When it will be available. The records give no date.
>
> From: *Waitlist* (roadmap), *Waitlist for guests* (work plan), *Freed tables are offered one guest at a time* (decision)

Behind it: the roadmap document had one accepted requirement left to build, its slice list had two of four slices landed, the third slice was authorized and had an open pull request, and the release gate was still open and named the operations lead. None of those words reached the reader.
