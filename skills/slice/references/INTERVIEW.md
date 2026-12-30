# Interviewing for the cut

How to word the questions in [SKILL.md](../SKILL.md#workflows) so that every cut is one the user made. The workflow says what to ask about; this says how to ask so the answers mean something.

## Ask what breaks without it

Never ask whether to keep something. "Should we include search?" gets a yes every time, because nobody turns down a free feature. Ask what breaks without it instead: "With a dozen records on the page, would anyone miss search on day one?" An open question gets a real answer.

Spend what you read in the question. You read the code so the questions could be specific: "The customers page already exports CSV through `app/exports/customers_export.rb`. Would invoices going out the same way be enough for your accountant?" Name the file, so they can check it rather than take your word for it.

## The cut test

Put every behavior still standing through one question before it becomes an acceptance criterion, in the skeleton as much as anywhere:

> If we shipped without {behavior}, could you still {outcome}?

A yes is their cut. When you play the slice back, tie each cut to the answer that made it, in a few of their words, so they can spot one you read too much into. A cut they still want later goes under Deferred in their words; one nobody wants is simply gone. Guardrails, below, are exempt.

## Guardrails

Three things survive however thin the slice gets:

- anything that risks losing or corrupting data,
- an authorization boundary that would expose other people's data,
- whatever makes `Ships when:` demonstrable — the entry point, the data, the route a user takes to reach it.

If the user's answers leave one out, ask about it directly. Each becomes an acceptance criterion even when the cut test alone would remove it. Deferring one is a decision rather than a cut, so say that plainly. With their yes, it goes under `## Known Gaps`, opening with the slice's ID, as something a user can hit, so it is owed rather than lost. A single slice with no list file says it in the hand-back instead.

## If it won't cut, change the axis

A feature that resists slicing is usually being cut in the wrong direction. When every answer is "we need all of it", ask along another axis:

- **By workflow step** — "What's the first thing you do with these?"
- **By user** — "Who needs this first?"
- **By input** — one format, one source, one kind of record first.

Never by layer, and never a "phase one" that ships nothing. If the user picks an axis, start the cut over on it. After a second change of axis, carry on with the one you have.

## When the conversation is stuck

- **The user insists the whole feature is one slice.** Ask what they'd ship if the deadline halved. If an answer exists, so does a smaller slice.
- **Every answer is "we need all of it".** It is being cut along the wrong axis: change it, as above.
- **Everything genuinely depends on everything.** Usually the skeleton is missing. Find the thinnest path through all the layers, make that slice one, and re-test the rest against it.
- **The user rejects a cut you've pushed twice.** It's their call. Record the slice as they want it, note the risk you see in one line, and move on — a third round spends the session's goodwill and doesn't change the outcome.
- **The user wants estimates.** Out of scope here. Sequencing answers "what first"; sizing is a separate conversation.
- **The conversation keeps reopening what to build.** The approach isn't settled, so there's nothing to slice yet. Route to `brainstorming` (read and follow its `SKILL.md`) and come back with a design.

## When they ask what you'd do

Answer. Give your pick and the one reason behind it from what you read, then hand the decision back. This is not answering your own questions: they asked for a recommendation, and withholding one makes them guess what you know. What stays theirs is the decision.

## Job story craft

A job story has no persona. "As a hiring manager" says nothing about when the need arises; the situation does that work.

- **Situation** is a concrete moment with a trigger. Ask "Walk me through the last time this came up." Write "When I'm closing out the month and my accountant asks for our invoice history", not "When I am a finance user."
- **Motivation** is the problem, not a solution. Write "I want our invoices out of the app in one file", not "I want to click an Export button." If they name a piece of UI, ask what it would get them; a UI in the motivation is the implementation written into the story.
- **Outcome** is why it is worth anything. Ask "What gets worse if we don't build this?" A good outcome implies the answer.

One job story per slice. A story that needs an "and" is two slices.
