# Platform and provider limits

Read this when the map lists a platform or managed provider, or when a file's
bytes pass through the app. Code that is correct on a laptop can fail on the
runtime it ships to, and nothing in the diff says so.

## Establish the platform first

Read it from configuration, not from the code's style: `wrangler.*`,
`vercel.json`, `fly.toml`, a Dockerfile, the IaC, the database host (Neon's
pooled hosts carry `-pooler`), and the provider SDKs in the lockfile. Note the
plan where the repository records it, since most limits depend on it.

**Take every number from the provider's current limits page, never from memory.**
Limits change, and differ by plan. Start from
[Workers](https://developers.cloudflare.com/workers/platform/limits/),
[Neon pooling](https://neon.com/docs/connect/connection-pooling),
[Vercel Functions](https://vercel.com/docs/functions/limitations),
[Lambda](https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html),
or the provider's equivalent, and cite the page in the finding.

A limit is a finding only when you can name the input, or the normal load, that
reaches it. When that turns on a number you couldn't look up, the whole candidate
goes under "could not verify", naming the page that settles it. A defect that
holds at any number, such as a body with no cap at all, doesn't wait for one.

## Hunt: the runtime

Serverless and edge runtimes, workerd (Cloudflare Workers) above all:

- **Request data in module scope.** One instance serves many requests, some at
  once, so a user, tenant, or client stored in a global leaks into the next
  request. The reverse fails too: a cache, counter, or lock in memory is lost on
  eviction and never shared between instances.
- **An I/O object kept across requests.** A plain Worker can't use a socket,
  stream, or database client that another request opened. A Durable Object
  holding one across its own requests is a different case; check the docs before
  reporting it.
- **Work left running after the response.** An un-awaited promise can be dropped
  when the handler returns. `waitUntil` extends that by a bounded window; an
  export or a long retry belongs in a queue or workflow.
- **A body or result read whole into memory** (`arrayBuffer()`, `text()`, a large
  `SELECT`). The memory cap covers the whole instance, so concurrent requests add
  up against it.
- **CPU time, wall time, and body size are separate limits.** Hashing, parsing,
  image work, and rendering spend the first. A slow upstream spends the second,
  where the platform sets one: Workers cap it on cron, queue, and alarm handlers
  but not on an HTTP request whose client stays connected. An upload can meet the
  third before any handler code runs.
- **A fan-out sized by data.** Subrequests are capped per invocation, and
  connections waiting on a response are capped at a handful, so a `Promise.all`
  over rows queues or fails once there are enough rows.
- **An API the runtime lacks or changes:** a native module, the filesystem, a
  child process, a Node API behind a compatibility flag. On a deployed Worker the
  clock advances only after I/O, so a CPU timeout or timer built on `Date.now()`
  never fires, though it does under local `wrangler dev`.
- **Bindings, vars, and secrets that a named environment never declares.**
  Wrangler doesn't inherit them, so they are missing there.

A long-lived container:

- **Local disk used as storage.** It is lost on redeploy and not shared between
  replicas, unless the deployment mounts a volume.
- **In-flight work with no `SIGTERM` handling,** or that outlasts the grace
  period, so every deploy cuts it off.
- **Memory or worker counts sized for the host, not the container.** Passing the
  memory limit kills the process and every request in it.

## Hunt: databases behind a pooler or that suspend

- **Session state through a pooler in transaction mode** (Neon's pooled host, or
  PgBouncer with `pool_mode = transaction`, which is not its default): `SET`,
  `LISTEN`, SQL-level `PREPARE`, session advisory locks, and temporary tables
  that outlive the transaction. The next statement may run on another connection,
  so a lock can guard nothing or stay held. `SET LOCAL`,
  `pg_advisory_xact_lock`, and an `ON COMMIT DROP` table, each inside one
  transaction, are safe.
- **Migrations or `pg_dump` run through the pooled host.** They need the direct
  one.
- **A direct connection per request or per instance** from a runtime that scales
  out, which exhausts `max_connections`.
- **An interactive transaction over a stateless HTTP driver.** Neon's HTTP driver
  sends each query as its own request; `BEGIN` in one and `COMMIT` in another do
  not form a transaction. Use its batch transaction, or a WebSocket client opened
  and closed inside the request.
- **Code that assumes the connection survives idle time.** A database that scales
  to zero drops its connections and all session state, and the next query waits
  for it to start.

## Hunt: stores and queues

- **An eventually consistent store used as a lock, counter, rate limit, or
  revocation list.** Workers KV has no atomic update, can serve a stale value
  elsewhere for a minute or more, caches misses too, and limits writes to any one
  key.
- **A Durable Object that awaits other I/O mid-update.** Its gates protect storage
  calls; a `fetch()` between the read and the write lets another request in. State
  held only in memory is lost on eviction, and one object handling everything is a
  throughput ceiling.
- **A queue consumer or alarm that assumes exactly-once or in-order delivery.**
- **A provider quota or rate limit with no handling:** a `429` treated as
  success, retried without backoff or `Retry-After`, or a page size the provider
  silently lowers. One quota shared by every tenant lets one tenant spend it all.
- **Message, item, or payload size caps** met by data that grows over time.

## Hunt: object storage

Object stores that sign URLs — S3, R2, GCS, MinIO, and other S3-compatible
services — let the client transfer a file directly. Confirm the provider signs the
operation you need, then look for code that doesn't use it:

- **Upload or download bytes relayed through the app.** Each transfer holds a
  worker or connection for as long as the client takes, and its memory too when
  it's buffered. It's a finding when the size is unbounded or can pass the
  platform's body limit, or when many clients can do it at once.
- **A private object made public to avoid signing:** a public bucket or ACL, or a
  permanent URL protected only by being hard to guess.
- **Storage credentials handed to a client** or a third party in place of a URL
  for one object.

Relaying is right when the app must read the bytes, to scan or transform them, or
when access must end sooner than a short expiry allows, as long as it streams them
under a size cap. It is harmless for small, bounded files. An ownership check
alone is no reason to relay: check, then sign.

Name a fix the code can use. The R2 Workers binding can't sign, so there it takes
S3 API credentials and a signer such as `aws4fetch`.

Then check the signing itself:

- Ownership checked before signing, a key the server chose, one method, and a
  short expiry. The URL is a bearer token: keep it out of logs, analytics, shared
  caches, and stored records, where it leaks or goes stale.
- The upload's type and size enforced by the signature. Passing a header to the
  SDK may not sign it, so look for it in the URL's `X-Amz-SignedHeaders`; a signed
  type still binds only what the client declares, not the bytes. R2 doesn't
  support the form `POST` policy that caps size on S3.
- An upload checked after it lands, then used under the same key. The URL works
  until it expires, so the client can replace the object after the check. The app
  has to pin the version it checked, or copy it to a key the client can't write
  and check the copy.
- The host the provider signs for. R2 doesn't honor presigned URLs on a custom
  domain. If that domain is what makes the bucket public, the object is readable
  there with no signature at all.
- An expiry longer than the signing credential lives. A URL signed with temporary
  credentials stops working when they do.
