# Boundaries: service contracts, isolation, and configuration

Read this when the map lists service contracts and isolation, or configuration
and environment. For all of them, the changed repository can't tell you who
reaches the code or what it receives, so read what decides that before hunting.

## Read past the repository

- **The counterpart service.** Its code, or its open PR (`gh pr view`,
  `gh pr diff`) when the two ship as one contract: the payload it actually sends
  (shape, nulls, which fields it sends again on later calls), its retry policy
  when this side rejects a request, and what it does with the response.
- **Deployment config.** Kubernetes manifests or Helm values: Service type,
  ingress, network policy, which deployment serves the route, and the env vars
  each environment sets.
- **Infrastructure as code.** Terraform, Pulumi, or CloudFormation: load
  balancers and DNS in front of the endpoint, IAM roles and which environments
  share them, and bucket policy, versioning, and lifecycle rules.
- **Which environments run the code.** A check guarded by
  `Rails.env.production?` or a `NODE_ENV` test is absent everywhere else. The
  deployment config says which other environments run this code; the IaC says
  whether they share production's data, buckets, or credentials.

Find where those repositories live in the machine map (`~/.agents/CONTEXT.md`),
the sibling checkouts beside this one, or the change's linked PRs; ask when none
of those names them. A sibling checkout may sit on another branch or be weeks
behind, so read the counterpart at the revision that ships with this change, and
record the revision of everything you read. When you can't read them, every
reachability claim that depends on them goes under "could not verify", naming
the file that would settle it.

Read the infrastructure from its code, never from the live system. `kubectl`, a
cloud CLI, or `terraform plan` against a shared environment crosses the same
line as any probe there.

## Hunt: service contracts

- A deploy-order break: a new enum value, required field, or renamed param the
  other side rejects or silently drops until both have shipped to every cluster
  and region — and what the caller's retry ceiling does with the rejection
- A stale value the producer repeats on every later call, such as an expired
  presigned URL
- Nulls and absent fields the producer really sends
- Tests stubbing a payload shape the producer never emits

## Hunt: service isolation

Ask what one service, environment, or tenant can read, change, or exhaust that
belongs to another. The answer is in the credentials and the deployment, not the
code's intent.

It's a finding when this change creates, widens, or newly relies on the sharing
and you can name what crosses: whose data, or whose outage. Sharing that was
already there is context for rating the other findings, not one of its own.

**Access**

- An internal caller trusted for its network position alone, or for an identity
  header (`X-Internal`, `X-User-Id`) that anyone who reaches the route can set
- A service that reads or writes another's tables, bucket, or cache directly, so
  the owner's checks never run and its schema can't change safely
- One database role, API key, or IAM role shared by several services, or wider
  than what this one does, so "only service X calls this" holds nowhere and a
  compromise of the least protected reaches everything
- A preview, staging, or CI environment bound to production's database, bucket,
  queue, secrets, or upstream services, including a database branch that copies
  production's data
- Keys, topics, or paths in a shared cache, queue, or bucket with no service,
  environment, or tenant prefix
- An internal or admin route served by the public process, or a second public
  hostname for the same service (a `workers.dev` or preview URL) that skips the
  gateway holding the auth check
- A query missing its tenant filter where nothing beneath it (a default scope,
  row-level security) would catch the omission, or a tenant set as session state
  that a pooled connection carries to the next request

**Failure and load**

- A slow or optional dependency called inline with no timeout or fallback, so it
  ties up both sides' workers and its outage becomes this service's
- One pool, queue, or quota shared by critical and bulk work, or by every tenant,
  with no cap per tenant
- A health check that fails when a shared dependency does, restarting every
  instance at once

## Hunt: configuration and environment

- An allowlist looser than its description: substring or unanchored where it
  needs equality, any host matching a pattern where one host is meant
- A value an env override can replace without its anchor
- A check that runs only in production while another environment shares
  production's data, buckets, or credentials
- A dev-relaxed default reachable through a fallback
- A client IP or scheme read from `X-Forwarded-For` or `X-Forwarded-Proto`, or a
  framework told to trust every proxy, with no known proxy in front to set them
- A library default the new path inherits silently: no overall timeout,
  redirects followed, a size limit applied only after the whole body is buffered
- Infrastructure the code assumes: a bucket that must not be public-read,
  retention with no expiry, versioning with no noncurrent-version expiry

## Rate reach against the deployed topology

Rate reach by the deployment, not the route file, and say which infrastructure
files the rating rests on. What you read can lower a rating as well as raise it:

- **Narrower than the code suggests:** a cluster-internal service with no
  ingress, a network policy, and a per-caller credential.
- **Wider:** no network policy, a credential shared by every internal caller, or
  an auth check skipped outside production.

One limit holds either way: narrowed reach never retires a check that alone
decides where an *outbound* request goes. A redirect to an internal host lands
inside the network whoever sent the URL.
