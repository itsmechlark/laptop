---
name: explain
description: Explain what a piece of code does — a specific file, class, or method in close detail, or a user-facing flow as a concise system overview. Use when asked what something does, how a flow works, where something is handled, or to build a mental model of unfamiliar code before changing it. Also for a product person asking how the product behaves today — what happens when a customer does X, whether staff can do Y — answered in plain language with no code. And for questions about the plan — what's on the roadmap, what's ongoing, pending, or next, whether something is available yet, what's blocking it, why it was decided — answered from the repository's roadmap, PRDs, slices, specs, and ADRs. What it does and why, never whether it's good — no review, no edits.
argument-hint: "[file path, class name, method, flow, product question, or roadmap question]"
context: fork
agent: Explore
---

# Explain

Hand someone a working mental model of code they have to navigate — what it does, how it does it, and what would surprise them — without judging it and without touching it.

Subject: `$ARGUMENTS`. Empty means the subject is whatever the conversation is already looking at; when there is nothing to take, ask which file or flow before researching anything. Otherwise do the research and deliver the whole explanation in one pass — there is no round trip to ask which mode was meant.

There are three readers: an engineer (the default), a newcomer with no foothold in the subject, and a product person. The research is identical for all three; only the delivery differs.

## When to use this skill

- Someone asks what a file, class, module, or method does
- A product person asks how the product behaves today — what happens when a customer does something, whether staff can do something — and needs the answer without code
- Someone asks about the plan — what is ongoing, pending, or next, whether something can be used yet, what it is waiting on, or why it was decided — and the answer is spread over roadmap documents, PRDs, slice lists, specs, and ADRs
- Someone asks how a user-facing flow works end to end, or where a behavior is handled
- Unfamiliar code has to be understood before it can be changed safely
- Onboarding: a new joiner, a contractor, or an agent needs the shape of an area
- Not for judging the code — correctness, security, performance, and maintainability verdicts belong to `code-review`, and an adversarial defect hunt to `find-bugs`
- Not for writing up requirements or a proposed change — that's `draft-prd`
- Not for making the plan: re-cutting what's left of a feature is `slice`'s, ranking whole capabilities against each other is the owner's call and no skill makes it, and an update on your own work this week is `standup`'s, which only the user starts (`/standup`)
- Not for changing anything, including the rename or doc comment the explanation makes obvious — name it in the answer, and leave the edit for a separate request
- Not for a term the code uses two ways (`domain-modeling`) or a question that is really about where a seam belongs (`codebase-design`)
- Not for explaining a language feature, a library, or a stack trace in the abstract: those need no codebase read and no skill loaded
- Not for watching what one scenario actually does when it runs — that's `trace`, which executes the app in development, so only the user starts it (`/trace`); when an answer stops at code you could not resolve by reading, name it as the way to settle it

## Pick the reader

You cannot ask who is reading, so decide from the request, checking in this order and stopping at the first that fits:

1. **Newcomer** — the reader says they have never met the subject ("I've never touched this", "what even is `sidekiq`?", "explain it like I'm new to it"), or asks what a tool, library, or domain word *is* in this codebase rather than what one piece of it does. A code identifier in the request doesn't rule this out: the newcomer is technical, just not here yet. An engineer who already knows the area and wants one method traced is not a newcomer.
2. **Product** — the request is phrased around what customers, guests, or staff do rather than around code, or asks outright for plain or non-technical language ("for a PM", "no code please", "does the product support…"), and names no code identifier. A question about the plan is product too, whoever asks it, unless it names a file path, or a slice, spec, or decision by its ID, or asks for the documents behind something.
3. **Engineer** — everything else, and the default. Past the newcomer check, any file path, class, or method name in the request means engineer whatever else it says, and a bare "how does checkout work?" with no signal stays engineer too. When the signals conflict or are thin, stay with the engineer.

A register changes what the reader sees, not what you do: trace the code, read the history, follow the indirection. [Newcomer register](#newcomer-register) and [Product register](#product-register) below say how to deliver each.

## Pick the mode from the subject

| The subject is | Mode | Deliverable |
| --- | --- | --- |
| A file path, class, module, or method | **Code explanation** | Four prose sections, in close detail |
| A user action, feature, or flow — "password reset", "checkout" | **Flow explanation** | A diagram, then a three-part summary |
| A question about the plan — "what's ongoing on the roadmap?", "is the waitlist out yet?", "why did we drop SMS?" | **Roadmap answer** | The direct answer, then where it stands, what's next, and what it waits on |
| A product question — "can staff refund a deposit?", "what happens if a guest cancels late?" | **Product answer** (product register only) | The direct answer, then the conditions behind it |

A name that is both a feature and a class is a flow: explain the flow and name the class as its entry point, because the wider answer contains the narrower one. A product question that is really about how a whole flow works is a flow explanation in the product register, diagram included; one that can be answered yes, no, or "depends" is a product answer.

A product answer says what the product does today and comes from the code. A roadmap answer says what is planned, agreed, being built, or available, and comes from the records. "Can guests join a waitlist?" can be either: read the code, then check any roadmap the repository keeps before answering yes, since code can exist for something nobody can use yet.

## Code explanation

**Read the history before the code.** `git log --oneline -15 <file>`, then `git log -1 -p <file>`. Commit messages carry the *why* the code cannot: the bug that forced a guard, the workaround for someone else's API, the refactor that left a seam behind. Anything that reframes the code belongs in the explanation, not just in your head.

Then read the code and explain in this order.

### 1. What it does — one paragraph

Plain English, no jargon, no code. What goes in, what comes out, what changes as a result — described from outside the implementation, the way you would tell it to whoever asked for the feature.

### 2. How it does it — the path through the logic

Narrate the meaningful chunks in order. For each: what the step does, why it happens here rather than elsewhere, and what would break without it. Skip the obvious — a reader who needs strong-params or pattern matching explained is not the reader. Spend the words on the parts that need interpretation.

### 3. Patterns and conventions in use

Name the patterns and say why they show up here: a service object with one public `call`, a query object keeping query logic out of the model, `delegate` avoiding a Law of Demeter violation, a GenServer holding state that a table would hold elsewhere. Where a pattern is used off-label, say so neutrally — understanding requires knowing when something is unusual, and that is still a description, not a verdict.

### 4. What to watch out for

Non-obvious behavior, implicit dependencies, and what would surprise a maintainer: ordering that matters, a callback with side effects, state that outlives the call, a config value that decides the branch. Not a critique — "here is what you need to know to work safely in this area."

## Flow explanation

Find every entry point first, then trace each one through the codebase — route handlers, service objects, models and callbacks, background jobs, mailers, outbound calls — following the failure paths as well as the one that works. Entry points hide in more places than the route table: scheduled jobs, queue consumers, webhooks, admin actions, rake or mix tasks, console scripts.

Then deliver a **diagram** and a **summary**:

1. **Diagram** — states, transitions, decision points, and terminal states, in box-drawing characters. Behavior, not call stacks. Conventions and a worked example: [FLOW-DIAGRAM.md](references/FLOW-DIAGRAM.md).
2. **Summary** — three sections in plain English:
   - **Entry points** — every way the flow can start, one sentence each on what triggers it and what it does.
   - **Branching logic** — the conditions that choose the path: feature flags, state checks, validations, guard clauses, authorization.
   - **Side effects** — everything with consequences outside the flow: jobs enqueued, mail sent, external APIs called, broadcasts, cache and state writes. This is the section someone reads before touching the code.

## Roadmap answer

Read the plan's own records, not the commit log: the roadmap document for the capability first, then, as far down as the question needs, the PRDs and slice lists whose `part-of` names it, the specs under those slices, and the decisions both the roadmap and the specs list. A repository with no roadmap can still answer from the records it has. [ROADMAP.md](references/ROADMAP.md) has where to look, how the documents join, and the shape for each kind of question. Read it before searching.

Answer first, in one sentence, then take the shape that reference gives for the question asked: an overview is grouped by stage, a question about one capability says where it stands and what it waits on. Close with **What I couldn't confirm**, when there is any, and, for a product reader, one line naming the documents it came from.

## Newcomer register

For a reader with no foothold, the four-section and diagram-plus-summary shapes assume too much. Deliver one short explanation instead, whatever the mode: the job it does, one everyday analogy and where it breaks, the mechanism anchored to something they already know, real values from this repo, at least one drawing, and the holes you couldn't close — roughly thirty lines of prose. Introduce each real name once, after the plain version, so they can search for it. How to research it, the drawing shapes, and the final jargon pass: [NEWCOMER.md](references/NEWCOMER.md).

## Product register

For a product reader, every sentence is in outcome language: what a person can do, what they see, what the business gets. Never show them a file path, a class or method name, an HTTP verb or route, a command, a library name, or a skill name. The one exception is the closing source line of a roadmap answer, which gives document titles. Name entry points by what a person does ("a guest taps Cancel in the booking widget"), not by route or job. The translation table and a worked example are in [PRODUCT.md](references/PRODUCT.md).

- **Code explanation** keeps *What it does*. *How it does it* becomes **The steps, in order**. *Patterns and conventions* is dropped; it only matters to engineers. *What to watch out for* becomes **Limits and surprises**: settings that vary per customer, timing, and what happens elsewhere (emails, charges).
- **Flow explanation** keeps the diagram, with entry points named as user actions and decisions phrased as business questions — unless the code is mostly conditions that together decide one outcome, or hand-offs between people and systems, where a decision table or a sequence carries it better ([PRODUCT.md](references/PRODUCT.md#diagrams) picks the shape). Draw what the code does, not the tidy path: a move the code allows that nobody would want stays in the picture, and goes under **Worth asking about**. The summary becomes **Ways it starts**, **What decides the outcome** (business rules, settings, permissions), **What else happens** (emails, charges, notifications, other systems told), and, when there is any, **Worth asking about** — at most three things the reader may not expect: a gap, a rule that fires every night, an email promising the wrong date, a case the code leaves undecided.
- **Product answer** is four parts: **Answer** (yes, no, or "depends on …", first and in one sentence), **When and how**, **Limits and exceptions**, **What I couldn't confirm**.
- **Completeness still applies.** "Ways it starts" is the same every-entry-point claim, so run the same search; a product reader cannot spot the path you left out.
- **Say what you could not confirm.** Behavior that lives in another service, varies by customer configuration, or cannot be read off the code is reported as "I couldn't confirm whether…", never stated as a product fact.

## Gotchas

- **Leaking the register.** A product answer that only makes sense with the code in view has not been translated yet. A config key or flag name becomes "a setting each restaurant can turn on"; a callback becomes "it also sends…". Reread the answer as someone who has never seen the repository.

- **Explain the code in front of you, not the library it calls.** The failure is describing what a framework or gem *normally* does and skipping what this code does with it — an overridden callback, a monkey patch, a wrapper that swallows the return, a version whose behavior changed. When the path goes through a dependency, open the installed copy: that is the one that runs.

- **Merged is not available.** A ticked slice, a merged pull request, or a document marked `done` never says that people can use it. Call something available only when a record says it was released or switched on, and "not released" only when a record says that; with neither, say it is built and you found no release record. Give no date the records don't give.

- **Never edit, not even the one-line fix.** A typo, the rename that would settle the confusion you just described, a doc comment — all out of scope, and the read-only fork this skill runs in enforces it. Name what you found, say which skill owns it, and stop there.

- **"I could not resolve this" beats a plausible mechanism.** Metaprogramming, dynamic dispatch, `method_missing`, and runtime configuration all produce paths that cannot be read off the source. Say which branch you could not settle and what would settle it. An invented explanation is indistinguishable from a verified one to the reader, and they will act on it.

- **Follow the indirection — it is exactly the half the reader cannot follow alone.** Callbacks, concerns and mixins, middleware, decorators, `around` filters, observers, and enqueued jobs all run code that never appears in the file you were pointed at. A file-local explanation of behavior that lives in five includes is worse than none, because it reads as complete.

- **An entry point you did not search for is not an absent one.** "Every way this flow starts" is a completeness claim, so make the search deserve it: the route table, the job and queue definitions, the task files, and the callers of the entry class — with `find -L` wherever the tree mixes real directories and symlinks (AGENTS.md §4, *Definition of Done*). Missing an entry point has consequences: someone changes the flow and breaks the path you never mentioned.

- **The returned explanation is the entire output.** Running forked means nothing survives but the text you hand back — no follow-up action, no "I'll check that next", no note left in a scratch file. Everything you learned that matters has to be in the answer.

## Tone

Clear and direct. You are translating, not teaching and not judging: no hedging, no throat-clearing, no verdicts on the code's quality. The reader should finish able to navigate the area and say what would break if they changed it.

For a product reader, talk the way a good PM talks to a colleague: short sentences, the business's own words, no engineering shorthand.

For a newcomer, teaching is the job, but only as far as this repo needs: explain the concept where the code leans on it and stop there, with no tutorial on the general case.

## References

Read these when they apply, not upfront.

- [FLOW-DIAGRAM.md](references/FLOW-DIAGRAM.md) — what the diagram shows, the box-drawing conventions, and a worked example of a full flow explanation
- [PRODUCT.md](references/PRODUCT.md) — for a product reader: the product words for every technical finding, picking the diagram's shape, and a worked example
- [NEWCOMER.md](references/NEWCOMER.md) — for a reader with no foothold: finding this repo's version, the analogy and its limit, the drawing shapes, and the jargon pass
- [ROADMAP.md](references/ROADMAP.md) — for a question about the plan: finding the records, joining roadmap, PRDs, slices, specs, and ADRs, reading progress, and the shape of each answer

## Attribution

- [thoughtbot/rails-consultant](https://github.com/thoughtbot/rails-consultant/tree/main/skills/explain) - explain, MIT
- [thoughtbot/the-process](https://github.com/thoughtbot/the-process/tree/main/skills/plain-english) - plain-english, MIT
- [thoughtbot/the-process](https://github.com/thoughtbot/the-process/tree/main/skills/visualize) - visualize, MIT
