---
name: domain-modeling
description: Build and sharpen a project's domain model while designing — challenge fuzzy terms, invent edge-case scenarios, and write the glossary and architectural decisions down the moment they hold still. Use when discussing codebase terminology, pinning down domain terminology or a ubiquitous language, resolving a naming conflict where product, code, and API each use a different word for the same thing, defining what a word (a 'table', a 'hold', a 'party size') actually means in this system, writing or editing a term in the glossary (GLOSSARY.md, or a CONTEXT.md that predates it), or recording or editing an ADR (architectural decision record).
argument-hint: "[topic, term, or decision to model]"
---

# Domain modeling

Sharpen what the project's words mean *while* the design is being decided, and write each term and each durable decision down the moment it holds still.

## When to use this skill

- One word is carrying two meanings, or two words are carrying one
- A term needs settling before anyone can implement against it
- The code's vocabulary and the team's vocabulary have drifted apart
- A decision has just been made that a future reader would find surprising
- A glossary entry or an ADR needs writing, correcting, or retiring

Not for reading `GLOSSARY.md` to pick up existing vocabulary — that's a habit every skill should already have, and it needs no skill loaded. Not for deciding where code should live once the words are settled: a misplaced module boundary is `codebase-design`'s, and renaming identifiers to match a settled term is ordinary work under the existing suite, with no skill to load.

## Glossary

Use these terms exactly — this skill exists because one word meaning two things is expensive.

**Term** — a word the domain uses for one of its concepts, and whose meaning the project has committed to. Not every noun in the codebase: only the ones a reader could get wrong. _Avoid_: keyword, label.

**Context** — a [bounded context](https://martinfowler.com/bliki/BoundedContext.html) in the DDD sense: a region of the system inside which each **Term** has exactly one meaning. Two contexts may use the same word for different things, which is legal as long as each one's **Glossary** says what it means locally. _Avoid_: module, service. A context bounds *meaning*; `codebase-design`'s **seam** bounds *change*, and the two need not coincide.

**Glossary** — the `## Language` section of a `GLOSSARY.md`: one **Context**'s terms, each with a definition and its rejected synonyms.

**Glossary map** — the root `GLOSSARY-MAP.md`: which contexts exist, where each **Glossary** lives, and how they relate. Present only when there is more than one **Context**. _Avoid_: context map, which DDD uses for the same idea but which here collides with the machine map at `~/.agents/CONTEXT.md`.

**Local overlay** — a git-ignored `GLOSSARY.local.md` (or `GLOSSARY-MAP.local.md`) beside the tracked file, holding terms that are the reader's rather than the team's. Same format, lower authority, never committed.

**Decision record (ADR)** — a dated file under `docs/adr/` recording one decision, why it was made, and what it costs.

## Locate the context first

Before writing a term anywhere, work out which glossary owns it. This is the step that gets skipped, and it is four checks:

1. **`GLOSSARY-MAP.md` at the root?** Read it, then pick the context the topic belongs to.
2. **Only a root `GLOSSARY.md`, or neither?** Single context — the root file is the glossary. Create it when the first term is settled, not before.
3. **A `CONTEXT.md`, `CONTEXT-MAP.md`, or `CONTEXT.local.md` instead?** That is the glossary under the name it had before `GLOSSARY.md`. Read and write it as named, and never create a `GLOSSARY.md` beside it — two glossaries is the failure this skill exists to prevent. Renaming it is the repository's call, the same as adopting `docs/adr/`: offer the rename once, as its own change (`git mv` the tracked file, rename any overlay, update the `AGENTS.md` pointer), and never make it unasked.
4. **Several contexts and the owner isn't obvious?** Ask. A term filed in the wrong context is worse than a term left out: it will be read as authoritative by exactly the people it misleads.

Then read the `*.local.md` overlay beside whichever file you landed on, when one exists — it may already define the term, or contradict the tracked file.

Where these files sit, what a map contains, and how the overlay layers over them: [GLOSSARY-FORMAT.md](references/GLOSSARY-FORMAT.md).

## Sharpening the model

Open-ended work, so these are criteria rather than an order to follow.

**Challenge terms against the glossary.** When a term contradicts what `GLOSSARY.md` already says, say so immediately: *"Your glossary defines 'cancellation' as X, but you seem to mean Y — which is it?"*

**Sharpen fuzzy language.** When a word is vague or carrying two meanings at once, propose a precise one: *"You're saying 'account' — do you mean the Customer or the User? Those are different things."*

**Keep their words, and mark the ones that are yours.** Record the word the business uses, not one you find clearer: swap "lapse" for "expire" and the person who described the process can no longer check the model against what they say. When two of their words seem to mean one thing, ask rather than quietly picking one — sometimes it's loose speech, sometimes two acts with two consequences. When the model needs a word nobody used, propose it as yours (*"you don't have a name for the stretch between lapse and cancellation — I'm calling it the grace period; what does the business call it?"*). A word the user supplied only because you asked for one is the same case: it proves a name now exists, not that anyone says it. Before writing any of these to the glossary, list them back as *"terms I introduced"* so agreement is explicit — a coined word written down untagged reads as the team's own within a week.

**Stress-test with concrete scenarios.** Invent specific cases that force a decision about where one concept ends and the next begins. Six probes, roughly in order of how often they find something:

- **Identity** — are these two the same one? What makes them the same? (*"Is a 'table' the physical table or the seating assignment?"*)
- **Partial** — can half of it happen? What is the half called?
- **Lifecycle** — does it exist before X? Does it survive Y? What is it called in between?
- **Cardinality** — zero, one, or many? Is "none" a thing or an absence?
- **Time** — what did it look like on Tuesday? Does the superseded value still exist?
- **Authority** — who may change it, and what happens to the previous state?

A relationship that survives a scenario is real; one that doesn't was wishful.

**Cross-reference with the code.** When the user states how something works, check whether the code agrees, and surface the contradiction: *"The code cancels whole Orders, but you just said partial cancellation is possible — which is right?"*

**Write a settled term down inline.** A term is settled when all three hold: it has been used twice without hedging, no rival candidate is still in play, and you can state its boundary against its nearest neighbor. Then update `GLOSSARY.md` immediately — don't batch, because a batch is a thing you forget. Keep it a glossary: no implementation detail, no spec, no scratch pad ([GLOSSARY-FORMAT.md](references/GLOSSARY-FORMAT.md)).

**Send a term the team hasn't agreed to into the local overlay instead.** A codename you use but nobody else does, a client name you can't commit, vocabulary you're trying out before proposing it — those go in `GLOSSARY.local.md`, not the tracked glossary. The bar for the tracked file is unchanged; the overlay is where a term waits, not a shortcut past the settling test. Format and precedence: [GLOSSARY-FORMAT.md](references/GLOSSARY-FORMAT.md).

**Write an ADR the moment one is earned.** All three must hold — hard to reverse, surprising without context, and the result of a real trade-off. If any is missing, skip it. When all three hold, write it per [ADR-FORMAT.md](references/ADR-FORMAT.md) rather than offering to: waiting for permission is how the reasoning gets lost between deciding and committing. That is the house rule too (AGENTS.md §7 — durable decisions belong in an ADR, not buried in a PR description that rots). The gate is what makes writing-without-asking safe, and an accepted ADR joins the trail for good — it can be superseded but never withdrawn — so an ADR written on a maybe costs more than one never written.

**Point `AGENTS.md` at each in-repo directory once.** A repo's first `GLOSSARY.md` and first in-repo `docs/adr/` are invisible until the instruction file names them — no client discovers either on its own. Add one pointer when you create the directory, then stop: after that an individual ADR earns an inline mention only where the rule it explains would otherwise look arbitrary enough that someone "fixes" it. A citation per decision grows `AGENTS.md` without informing anyone. A globally-stored ADR is the exception: one that landed in `~/.agents/adr/` for want of a `docs/adr/` gets neither a pointer nor an inline citation — a repo reference to a file the team can't open is a dangling link. It becomes mentionable only once it moves into the repo ([ADR-FORMAT.md](references/ADR-FORMAT.md)). The local overlay is the same case for the same reason: `GLOSSARY.local.md` is git-ignored and exists only on your machine, so naming it in the tracked `AGENTS.md` is a dangling link for everyone else. Point at `GLOSSARY.md` and stop — the global standards already have every client read the overlay beside it.

**Be pedantic about words.** Two people using the same term for two different things is the failure this skill exists to catch, and catching it is worth interrupting for.

## Gotchas

- **`~/.agents/CONTEXT.md` is not a glossary.** It is the machine map the global standards have you read at session start, symlinked into each client's config directory: it maps the machine and its repos, holds no domain terms, and isn't version-controlled. Never write a term into it, and never write through the home symlink. A `CONTEXT.md` *inside a repository* is that repo's glossary under its older name — step 3 of locating the context covers it.

- **Ignore the overlay in `.git/info/exclude`, not `.gitignore`.** Adding `GLOSSARY.local.md` to the tracked `.gitignore` commits everyone who pulls the branch to a convention they never asked for, and shows up in review as unexplained churn. `.git/info/exclude` is per-clone and untracked, which is exactly the scope the file has — and it lives in the common git dir, so linked worktrees inherit it. Put it in the tracked `.gitignore` only once the team has adopted the convention.

- **ADRs get no local tier.** `docs/adr/` is a shared trail; a git-ignored decision record is a contradiction, because the team would never receive it. The private tier for a decision is `~/.agents/adr/`, which already exists for exactly this and carries `metadata.repo` so the file can move in later ([ADR-FORMAT.md](references/ADR-FORMAT.md)).

- **Untracked is not private.** The overlay is excluded from commits, not encrypted, and it is read by every agent that opens the repo. Credentials, tokens, and PII stay out of it exactly as they stay out of the tracked file.

- **A term the code doesn't use is fiction.** Settling on a word obliges one of two follow-ups: rename the identifiers to match, or record the code's word under `_Avoid_` and accept the gap deliberately. Renaming is behavior-preserving work that runs under the existing suite, not from here — and where the identifier has no coverage to run under, the behavior needs characterizing before it is safe to touch, which is `tdd`'s. Silence is the one option that isn't available: a glossary that disagrees with the code teaches the next reader the wrong thing, twice.

- **Delete terms when they die.** A concept that leaves the code leaves the glossary in the same commit. A glossary is trusted in proportion to how current it is, and an entry for something that no longer exists costs more than a missing one.

- **Never edit an accepted ADR that is on the upstream default branch,** not even for a typo. Write a new one and mark the old superseded — the value of the directory is the trail, and editing in place erases exactly the reasoning a future reader came for.

- **A declined request is not an ADR.** `triage` keeps those in an `.out-of-scope/` knowledge base, where reversing a decision means *deleting* the file — the opposite of the rule above, and correct there, because that KB answers "is this rejected?" today rather than preserving a trail. An ADR records a choice the codebase must live with. When a rejection also settles an architectural question, both get written: the ADR for the choice, the entry for the request.

- **A glossary is not a design.** Settling the word "reservation" does not settle where reservation code lives. Hand the second question over rather than answering it here.

## Where the session leads next

Settling vocabulary regularly exposes work this skill doesn't do. Hand it over rather than absorbing it:

- A module boundary that turns out to be wrong — a secret sitting behind the wrong interface — goes to `codebase-design` to place the seam.
- Renaming code to match a settled term is behavior-preserving work under the existing suite; it needs no skill loaded. Only where the identifier has no coverage does it go to `tdd` first, to characterize the behavior before the rename disturbs it.
- A trust boundary — who may call this, or what must hold between tenants — goes to `security-model`, which asks the owner before writing anything down.
- A feature the discussion reveals needs a full specification before anyone implements it goes to `draft-spec`.

Leaving with a sharper glossary and a named next step is a complete outcome.

## References

Read these as needed for the task in hand, not both upfront.

- [GLOSSARY-FORMAT.md](references/GLOSSARY-FORMAT.md) — what belongs in `GLOSSARY.md`, where it and the glossary map live, and how to write both
- [ADR-FORMAT.md](references/ADR-FORMAT.md) — the ADR template, filename, which `docs/adr/` a decision belongs in, supersession, and what earns one

## Attribution

- [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/domain-modeling) - domain-modeling, MIT
- Eric Evans, *Domain-Driven Design* — ubiquitous language, bounded context, context map
- Michael Nygard, [Documenting Architecture Decisions](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions) — the context/decision/consequences shape
- [thoughtbot/the-process](https://github.com/thoughtbot/the-process/tree/main/skills/domain-model) - domain-model, MIT
