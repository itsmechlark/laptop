# Explaining to a newcomer

The reader is technical but has no foothold in this thing: a tool they keep
seeing (`sidekiq`, `helm`, `useEffect`), a word off a ticket (`escrow`,
`dunning`), a directory they've never opened. There is no model to sharpen, so
the explanation has to build one from nothing, once, in terms they already hold.

Two ways this fails. You explain it in its own vocabulary ("the reconciler
converges the cluster toward desired state"), which only reads to someone who
already understands it. Or you reach for concreteness and invent it: a config
value that isn't in the file, a sample record nobody has. The invented one is
worse, because it is memorable, wrong, and this reader has nothing to catch it
with.

## Find this repo's version first

A name or a word gets looked for in the repository before anything else —
manifests, config, a case-insensitive grep. The version this codebase uses beats
the general one, which covers ten features the reader will never touch. Not in
the repo at all? Then there's no codebase to read: say so in one line and give a
short general answer, without the research below. A directory: pick its entry
point and say that's the one you took.

Gather three things while you research:

- **What it's for** — the job it does for a person, who that person is, and what
  visibly breaks if it vanishes. Answered without the thing's own vocabulary.
- **One real instance** — a single run start to finish, with the branch at each
  step and what happens on failure: a real route, a real config value, a row
  from seeds or fixtures, a real filename, each cited `file:line`. This is what
  the drawing is built from. If no real example exists, say so rather than
  making one up.
- **The words** — every term a newcomer would bounce off, and what each means *in
  this repo*, which is usually narrower than in general.

## Write it

- **Lead with the job.** "This decides who gets charged and when," before any
  mechanism — mechanism has nowhere to attach yet.
- **Then one analogy**, from everyday life, that someone outside software would
  follow. A job queue is the ticket rail in a restaurant kitchen: the waiter
  clips the order up and walks away, and a cook pulls it down when free. Map its
  pieces onto the real ones, carry it through the drawing's values, and say
  where it breaks if the gap will bite. One analogy, not a string of them. Keep
  the job and the analogy free of file, class, and code names — a path is jargon
  to this reader until the analogy gives it somewhere to land. Skip the analogy
  when asked to.
- **Anchor the mechanism to something they already have**: elsewhere in this
  repo first, then the stack they already work in (the instruction files and the
  rest of the repo say which). "This file is that stack's router" lands where
  first principles don't.
- **Plain version first, real name once, after**, so they can search for it:
  "the server kills the process when the machine runs low on memory; the logs
  call that *evicted*."
- **Real values.** `ORDERS_PER_PAGE = 25`, so page 3 starts at order 51.
- **Stop at roughly thirty lines of prose**, plus the drawing. Past that you've
  started teaching the subsystem, and completeness is what loses this reader.
  The bar: they could describe it to a coworker in two sentences.
- **Name the holes** — what you couldn't reach, what the code doesn't answer.

## Draw it

At least one drawing, every time, built from the real instance's values. If no
shape is worth drawing, you don't understand it yet; go back to the instance
rather than writing another paragraph. Pick the shape that fits:

| Shape | Shows | Reach for it when |
| --- | --- | --- |
| Order | what happens, then what — failure branches included | there's a sequence to follow |
| Boundary | where each part runs, and what crosses between them | the reader is meeting an unfamiliar stack |
| Change | values in, values out, in two columns | the thing transforms data |
| Structure | which nouns exist and how they hang together | it's a domain, with no sequence |
| Containment | nested boxes: what wraps what | a stack of wrappers looks like magic |
| Choices | a table of only the columns that differ | similar things need telling apart |

```
POST /webhooks/stripe
      |
      v
  verify signature --- bad --> 400, nothing else runs
      |
     good
      v
  enqueue ChargeSucceeded --3s--> worker marks invoice #4821 paid
```

- **Real labels from the repo.** "Service A" and "Service B" draw the category,
  not their system.
- **Same values as the prose.** Two versions of one number is worse than
  neither.
- **One idea per drawing**, under about seventy characters wide; a legend means
  it's two drawings. Elapsed time goes on the arrows, never on a scale.
- **One line under it naming the surprising part** — "nothing after the
  signature check runs." Never restate what the picture already says.

## Last pass

Reread hunting for words that only land for someone who already knows this
thing — the labels inside the drawing included, since a term in the picture is
the one they can't skip past. Gloss each in place or cut it. "Basically",
"simply", "just", and "under the hood" mark a sentence you didn't finish
writing; finish it.
