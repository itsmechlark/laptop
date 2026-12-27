# Denial of service and resource exhaustion

Read this when the map lists resource consumption. For each entry point, ask what
one request can make the service spend, and who controls that amount. Normal
growth counts as well as an attacker: a query that was fine at a hundred rows is
the same bug.

## Hunt

**Memory**

- A body, file, or query result read whole instead of streamed or paged, with no
  cap checked before the read. A `Content-Length` check alone doesn't cover a
  chunked body.
- A cache, map, or listener list keyed by client input with no eviction; BEAM
  atoms created from input (`String.to_atom`), which are never freed.
- Decompression, image decoding, or document parsing where a small input expands:
  cap the output, the pixel count, and the nesting depth, not only the upload.
- Work buffered faster than it drains: an unbounded in-memory queue, a mailbox, a
  socket writing to a slow reader.

**CPU**

- A pattern that backtracks catastrophically, or a loop inside a loop over
  client-sized lists.
- A password hash, key derivation, or signature check on an unauthenticated route
  with no rate limit, or whose cost or input length the caller picks.
- Synchronous heavy work — parsing, rendering, hashing, compression — on an event
  loop, where one request stalls every other.
- A nested query, filter, or sort the caller composes with no depth, cost, or
  index behind it.

**Connections, workers, and time**

- A pooled connection, transaction, or lock held across an external call, so a
  slow provider drains the pool.
- An outbound call with no total timeout, or one longer than the caller's own.
- Retries at several layers multiplying each other, with no backoff, jitter, or
  ceiling.
- Many requests recomputing the same expired cache entry at once.
- A socket or stream open with no idle limit and no cap per user.

**Storage, queues, and money**

- Uploads, logs, or rows that grow per request with no quota or cleanup.
- One request that enqueues unbounded jobs, or a job that always fails and is
  retried forever.
- One request that spends real money — an SMS, an email, a model call, an
  autoscaled instance — with no limit per caller.

## Prove it and rate it

Look for a guard at the edge first — a proxy body limit, a gateway rate limit, a
statement timeout — and cite it. Then measure locally with growing inputs,
doubling the size and recording time or memory. Keep a hard timeout and a small
ceiling on the probe, and never load-test a shared system.

- **CPU:** growth faster than the input is the evidence. Linear work counts when
  one accepted input is already enough to stall the process.
- **Memory, connections, storage, and money:** linear growth is enough when no cap
  stops it. Show that input the route accepts, or a number of callers it allows,
  reaches the limit; the arithmetic will do, without filling memory to prove it.

State the ratio: what the caller spends, what the service spends, and what stops
working. A cheap request that takes the service down, or that can be repeated
faster than instances recover, is an outage at will. Killing one of many instances
that restart is limited impact. A flood that ordinary capacity absorbs isn't a
finding.
