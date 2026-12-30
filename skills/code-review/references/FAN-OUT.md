# Fanning a large review out

Read this before dispatching anything. A large diff is reviewed one agent per
axis, in parallel, so the axes don't pollute each other's context; this file is
the brief each agent needs, the dispatch rules, and how their reports are put
back together. The `fan-out` skill has the general mechanics.

## The brief

Point each agent at `~/.agents/skills/code-review/SKILL.md`, its axis's section, and **Verify before reporting** — the axis rules live there, not in the brief. Give each the diff command and the commit list — the command, not pasted diff text, because the sibling tier and the unchanged-list check in **Verify before reporting** both read files no hunk points at, and an agent holding only the hunks can run neither. Name every untracked file too, since a new file is in no diff and an agent given only the command never learns it exists.

**For a pull request, say so in every brief, the `bug-hunter`'s included.** A bare commit range doesn't show an agent whose code it is holding. Give the PR's URL, its `headRefOid`, and whether its code may run, by *Whose code it is* in `find-bugs`' [PULL-REQUEST.md](../../find-bugs/references/PULL-REQUEST.md#whose-code-it-is). For any other branch, give the same ruling: you can ask the user, and the agent can't.

Hand over each file below as a path, not a link: where this payload is installed, the references are under `~/.agents/skills/code-review/references/`.

| Agent | Also needs |
| --- | --- |
| Defects | [DEFECT-TRACES.md](DEFECT-TRACES.md), and the **Long-term impact** section: it names and probes the fact each high-blast-radius path is safe because of, since no other seat reads that section. Where the base has a `SECURITY_MODEL.md`, also the base revision and the path to [READING.md](../../security-model/references/READING.md), under `~/.agents/skills/security-model/references/` |
| Standards | The base revision, and the repo's convention docs as they stand there, the matched `rules/*.md`, *and* the path to [SMELLS.md](SMELLS.md) — its section only links the baseline, and an agent working through a brief won't follow the link unasked |
| Spec | [SPEC.md](SPEC.md), and the spec path or contents — every ticket that resolved, comments included, or the criteria the user confirmed, written to a file, and for a filed spec its whole file, decisions and Testing Decisions included, never its Acceptance Criteria alone — and any linked PR's URL, marked as context |

Where the diff carries agent artifacts, give the Defects and Standards agents the path to [AGENT-ARTIFACTS.md](AGENT-ARTIFACTS.md) and the `SKILL.md` path of each specialist it routes to — an agent without the Skill tool can't load them by name.

## Dispatching

- **One `reviewer` per axis, where the host ships it.** It follows this skill, never edits, and honors a narrowed scope: name the one axis it runs and it marks the others not run. Elsewhere, use any read-only fresh agent with the brief above.
- **Fresh context, never a fork of this conversation.** A fork inherits your reading of the change, and the axis then confirms it instead of checking it.
- **No agents of their own.** Tell each to review its axis itself, since a reviewer it spawns duplicates a seat you already filled, at full cost.
- **The hunt is yours to dispatch.** Where the Defects axis owes a `find-bugs` hunt, dispatch `bug-hunter` for it yourself, alongside the axes, rather than leaving the Defects agent to start one.
- **Send them together and aggregate only once every one has reported.** A review that goes out with one still running has silently dropped it.
- **A read-only agent can't run a probe it has to write.** A probe that only reads it runs itself; a finding whose probe needs a new test comes back Traced, with the probe as text. Run the probe yourself, under the rules in **Verify before reporting**, before the finding goes in the report, or keep the rung it reached.

## Composing, first

Two axes landing on the same symbol from *different* angles is corroboration, not repetition: work out the combined consequence and re-rate before collapsing anything. A base-class default flipped on (Defects: an error path that now raises for every subclass that never implemented it) plus the one-line opt-outs it forced in three unrelated callers (Standards: possible Shotgun Surgery, 3 files) is one High finding about the default sitting on the wrong class. Either half alone reads as a nit, and keeping whichever agent shouted louder throws away the reason it blocks. Running the axes in isolation is what keeps them honest and also what splits a finding like this in two; nothing downstream puts it back together. This does not rerank findings across axes: that rule governs the verdict, while this is one defect seen twice, reported once at its real weight.

## Then aggregating

Keep the axes separate, but **de-duplicate across them before reporting.** A swallowed exception is a reliability defect *and* a breach of AGENTS.md §6; a missing test is a Standards finding that a Defects agent will file as an edge case. Report each once, on the axis that makes the reader do the right thing — Defects when the code is wrong, Standards when it's only unconventional.
