# Race conditions

Read this when the map lists shared mutable state. For work decided now and run
later, also walk the deferred-work questions the table links.

A race needs three things named: the shared state, the two actors, and the order
of steps that breaks it. Count the actors from the deployment — processes,
replicas, regions, retries, a user's double click — not from the code, which
always reads as if it ran alone.

## Hunt

**Within one process**

- Every `await` is a point where another request can run. A value read before it
  and written after it is a read-then-write, even on one thread.
- Module-level or class-level state written per request; a memoized value filled
  by whichever tenant came first.

**Across processes**

- A mutex, in-memory set, counter, or singleton guarding something that more than
  one process, node, or serverless instance can touch. It protects only its own
  process.
- A distributed lock whose lease can expire while the work is still running, or
  that is released without checking it is still the holder's.

**In the database**

- A check and a write as separate statements at the default isolation level. A
  transaction alone doesn't fix it: under `READ COMMITTED` both can pass the
  check.
- `SELECT … FOR UPDATE` used to stop a duplicate insert. It locks only the rows
  it finds, never the one about to be created. That takes a unique or exclusion
  constraint, or a lock every writer takes first, such as the parent row.
- Two transactions that each check a rule over a set of rows, then write
  different rows, breaking the rule together — the overbooking shape.
- An optimistic-lock conflict swallowed, or an `ON CONFLICT DO NOTHING` that
  inserted nothing treated as having won the claim. Where an empty insert means
  "already handled", as in an inbox table, it is the guard.
- A decision made on a replica or cache that lags the write it depends on.

**With the outside world**

- A provider called after a check that two requests can both pass, with no
  idempotency key.
- A timeout treated as a failure. The call may have succeeded, so a retry or a
  release repeats or strands it.
- A transaction rolled back after an external side effect that can't be.

**Caches, files, and clients**

- A cache filled with a value read before an invalidation that lands after it.
- A file checked, then opened by name; a shared temporary path.
- An older response arriving after a newer one and overwriting it on screen; a
  form that submits twice.

## Prove it

Write the interleaving as numbered steps, naming the actor of each. Those steps,
plus the constraint or lock you looked for and didn't find, are enough to report
it. Where you may use a disposable local database, go further: hold two
connections between the read and the write and show both succeed. A passing
single-threaded test is not evidence against a race.

It isn't a finding when a constraint, an atomic statement, or a correctly scoped
lock stops the harm and the loser gets a clean outcome. Cite that line as the
guard.
