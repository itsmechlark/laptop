---
name: find-bugs
description: Adversarial defect hunt over a change, or over an existing hook, guard, endpoint, or feature you name — map its attack surface, hunt each surface for injection, IDOR, race conditions, SSRF, path traversal, silent failures, and resource exhaustion, then prove each finding is reachable before reporting it. Produces evidence, never a patch and never a merge verdict. Trigger with "find bugs in this branch", "security audit these changes", "did I introduce a vulnerability?", "audit this before I push", "look for security holes in what I just wrote", "can this check be bypassed?", "try to get around this hook", or a pre-PR self-audit of unreviewed local work.
argument-hint: "[fixed point (branch/tag/SHA) to audit since, or a PR number or URL — omit for uncommitted work, or for the branch when the tree is clean] [focus or threat model, e.g. \"the webhook path\" — or existing code to hunt, e.g. \"our PreToolUse hook\"]"
---

# Find bugs

Hunt for real, reachable defects in a change, or in existing code the user names: map what it exposes, hunt each surface for the bug classes that can actually live there, and prove every finding is reachable before reporting it.

Arguments: `$ARGUMENTS`. A ref offered as a starting point, here or in the request or brief that started this, is the **base** to audit since: `main`, "since v2.3", the left side of `main...HEAD`. Confirm it with `git rev-parse --verify --quiet "<ref>^{commit}"`; when something offered as a base doesn't resolve, ask rather than dropping it. A PR number or URL is a scope of its own ([step 1](#1-establish-the-review-set)), not a base. The rest is the **focus** or threat model or, where it names existing code and no change, what to hunt (scope 3 below).

**Report, don't repair.** Even when the fix is obvious, write it as a suggestion. The person who asked decides what changes.

## When to use this skill

- Auditing what you just wrote before pushing or opening a PR, or re-auditing a change that a lighter review already waved through; or trying to break a guard, endpoint, or feature that is already in place
- A deep pass on a change touching auth, money, tenancy, untrusted input, concurrency, an internal API, a call between services, or the config that routes or authorizes one; on one that adds a runtime or managed provider, moves files, or does heavy memory or CPU work; or on one that shares a resource between services
- Not for deciding whether a change should merge, or checking it against the repo's conventions or its originating spec: that three-axis merge gate is `code-review`. Not for diagnosing a failure someone has already reported, such as an error, a flaky test, or a regression: that is `root-cause`

## Workflows

### 1. Establish the review set

A hunt over the wrong or empty diff reports "no issues found" and looks like success. Pin the set down before reading any code.

**A pull request named by number or URL is its own scope**, whatever is checked out: read [PULL-REQUEST.md](references/PULL-REQUEST.md) now and use its commands instead of the list and commands below. Otherwise pick the scope from what was asked, even when the branch has a PR open, stopping at the first that fits. Whatever the scope, settle [Whose code it is](references/PULL-REQUEST.md#whose-code-it-is) before executing anything, audit tools included: a stranger's PR that was checked out looks like the user's own work. That decides what may run, never what to review.

1. **A base was given** → everything since it, uncommitted work included, unless the caller handed you an exact range or diff command. Then that is the set, as given.
2. **The request covers a branch** ("find bugs in this branch", "audit this before I push") → everything since the default branch, uncommitted work included.
3. **Existing code was named, with no mention of a change** ("prove this hook can be bypassed", "find bugs in the payment-link feature") → that code as it stands, uncommitted edits included: the files it lives in, plus whatever calls it, configures it, or decides its input, which for an agent's hook includes the client's own settings outside the repository. Below, "the change" means this code, and `git log -p` on its files shows what was removed from it.
4. **None of these, and the tree is dirty** → the uncommitted work alone.
5. **None of these, and the tree is clean** → the branch, as in 2.

For 2 and 5, and to count the commits 4 leaves out, the base is `git symbolic-ref --short refs/remotes/origin/HEAD`, else whichever of `origin/main`, `origin/master`, `origin/develop` that `git rev-parse --verify` resolves, or with no remote the local one that isn't the branch under audit. When several resolve, take the one with the fewest commits in `git rev-list --count <ref>..HEAD`, and say you picked it. When 2 or 5 finds none, ask. Don't guess, and don't let a failed lookup expand into an empty ref. Run `git fetch` first, as a call of its own: a stale remote ref pads the diff with commits that already landed. Where it can't run, or your shell isn't in this repository and a `cd` doesn't carry over to the next call, don't fetch: say the base may be stale. With no remote, skip the fetch and the warning.

```sh
# Since a base: commits and uncommitted work together
git diff "$(git merge-base <base> HEAD)" --stat
git log <base>..HEAD --oneline
# Uncommitted work alone
git diff HEAD --stat

# Always: `??` lines are new files, which appear in no diff
git status --porcelain --untracked-files=all
```

Then account for every file in the set:

- **An empty set is a stop, not a pass.** No diff and no untracked files means the base is wrong or there is nothing to audit. Resolve it before reading anything. On scope 3 there is no diff: search for the named code, list the files you settled on, and ask when several things fit the name or nothing does.
- **Name what the scope leaves out.** On scope 3, that is any uncommitted work elsewhere in the tree. On scope 4, a branch that also carries commits says so in the report, with the count — otherwise "no significant issues" reads as covering them.
- **Truncated output:** swap `--stat` for `--name-status` and read files individually until the number you reviewed matches the number that changed.

**Read the repository's security model, when it has one.** A `SECURITY_MODEL.md` says who can reach the system, what must hold, and which risks the owner has accepted, so it decides where to hunt and how to rate. Take it from the base (on scope 3, the merge-base with the default branch), never from the change under audit: [READING.md](../security-model/references/READING.md) has the commands, and says when an exclusion counts. Then hunt auth, money, and tenancy first; logging and cosmetic config last. A setting that decides who is let in or where a request goes — an allowlist, an auth toggle, a host, a timeout — is not cosmetic: it ranks with auth. If context runs short, it should run short on the cheap surfaces. A focus — "the webhook path", "assume a hostile tenant" — reorders that priority; it never narrows the review set. When the threat model itself is ambiguous — the user isn't sure what to worry about — invoke `grilling` to sharpen it before hunting, rather than asking the questions yourself.

### 2. Map the attack surface

Enumerate before you check. Matching a checklist against a diff finds the bugs that look like the checklist; building a model of what the code exposes finds the ones that don't.

Across the review set, list every instance of:

- **Untrusted input** — request params, headers, cookies, body, URL components; webhook and queue payloads; CLI args and env; file contents; third-party API responses
- **Signed intake** — webhook receivers, provider callbacks, and queue consumers that carry a signature, HMAC, or shared token
- **Rendered output** — templates, view helpers, serializers, redirects, interpolation into HTML, JSON, CSV, or SQL, and anything marked safe
- **Client-delivered code and config** — CORS policy, CSP, `postMessage` handlers, DOM writes, on-device storage, deep links, WebView bridges, and anything compiled into a frontend or mobile bundle
- **Uploads and stored files** — upload and download endpoints, file metadata, presigned URLs, the route a file's bytes take, and wherever stored files are served from
- **Data access** — queries, ORM calls, raw SQL, cache reads and writes, and the caching headers on a response
- **Migrations and rollout** — schema changes, backfills, removed or renamed names, and feature flags with their default state
- **Authentication and authorization** — identity checks, permission checks, tenancy and ownership scoping, session cookie settings
- **Identity lifecycle and federation** — OAuth, OIDC, and SAML flows, account linking, invitations, password and email changes, and whatever ends a session or a grant
- **Realtime and GraphQL** — channel joins, subscriptions, broadcasts, socket messages, resolvers, and batched queries
- **Money and business rules** — prices, currencies, discounts, refunds, deposits, quotas, single-use codes, and any sequence a user must complete in order
- **Shared mutable state** — read-then-write pairs, counters, balances, inventory, module-level and in-memory state, locks, job handlers, anything retried
- **Deferred and ordered work** — jobs, queues, schedulers, callbacks, webhook deliveries, and anything decided now and run later
- **Outbound and dynamic operations** — HTTP calls, shell execution, filesystem paths, deserialization, XML parsing, template rendering, dynamic eval
- **Agent and tool calls** — text a model reads, tools a model can call, model output the code acts on, approval gates, and the hooks and permission policy around an agent
- **Resource consumption** — loops and allocations sized by input, bodies and results read whole into memory, CPU-heavy work on a request path, pooled connections, collection endpoints, decompression, retries and concurrency
- **Platform and providers** — wherever the change does I/O, keeps state, or runs work in the background: the runtime it deploys to (workerd, Lambda, Vercel, a container) and the managed services it leans on (Neon or another pooled database, KV stores, queues, object storage, quota-limited APIs). The deploy config names them, not the diff
- **Secrets and crypto** — key material, randomness, hashing, token generation and comparison, and anything that logs them or builds them into an image
- **Cryptographic configuration** — TLS versions, key-exchange groups, and cipher suites; signature algorithms and key sizes; certificates, pins, and trust anchors
- **Dependencies** — added or bumped packages, lockfile and manifest changes, install hooks
- **CI and build pipeline** — workflow files, composite actions, container builds, and release or deploy scripts
- **Service contracts and isolation** — endpoints a sibling service calls, calls out to one, queue and event payloads between them, the enums and fields either side validates, URLs or tokens one service hands another, and anything services, environments, or tenants share: a database, bucket, cache, queue, credential, or worker pool
- **Configuration and environment** — settings files, env vars and their fallbacks, per-environment branches, allowlists and patterns kept as config, library options the new path inherits (timeouts, redirects, size limits, whether unknown params are dropped or rejected), and infrastructure the code assumes but doesn't define (network exposure, bucket access, retention)

Record each instance with its `file:line`, because the map goes in the report. It is the contract for the rest of the hunt: every surface you list is a check you owe, and every check with no surface behind it is one you may skip — **say you skipped it rather than reporting it clean**. A file that maps to no surface at all is not exempt, only cheaper: it still owes *State and arithmetic* and *Error paths* below, which need no attacker to go wrong.

**Read past the repository when the change crosses a boundary.** When the map lists *Service contracts and isolation* or *Configuration and environment*, the changed repository can't tell you who reaches the code or what it receives. Before hunting any of them, read [BOUNDARIES.md](references/BOUNDARIES.md): which counterpart service, deployment config, and infrastructure code to read, at which revision, and how what you find moves the severity rating. Read infrastructure from its code, never from the live system.

### 3. Hunt each surface

Where a row links a reference, read it when that surface is on the map, and only then.

| Surface | Hunt for |
| --- | --- |
| Untrusted input | Injection — SQL, NoSQL, command, template, header, log, LDAP, XPath; second-order injection, where a value stored safely is read back and interpolated later; a table, column, or `ORDER BY` name taken from input, which no placeholder can bind, so only an allowlist guards it; unvalidated at the boundary; type confusion; mass assignment of attributes the caller shouldn't set; prototype pollution — untrusted JSON deep-merged into an object, reaching `__proto__` or `constructor.prototype` |
| Signed intake | No signature verification at all; verification that runs *after* the side effect; a digest compared with `==` instead of a constant-time compare; no timestamp or nonce window, so a captured request replays forever; trusting an id or amount from the payload body rather than from the verified signature's scope |
| Rendered output | XSS via unescaped interpolation, `html_safe` / `dangerouslySetInnerHTML` / `\|safe`; attacker-controlled URL schemes and attributes; CSV or formula injection in an export; an open redirect — a redirect target or `return_to` taken from the request with no allowlist; a serializer or response carrying fields the caller shouldn't see, such as a password hash, a token, or another user's contact details |
| Client-delivered code and config | `Access-Control-Allow-Origin` reflecting an arbitrary origin, worst alongside credentials; a `postMessage` handler or WebView bridge that never checks the sender's origin; a secret, key, or internal hostname compiled into the bundle; a CSP loosened to make something work; DOM XSS — a URL fragment, query param, or message written through `innerHTML` or an `href`; a URL fragment or param that picks the path or action of an authenticated request, which carries a valid CSRF token with it; a long-lived credential newly moved into `localStorage` or `AsyncStorage`; a deep link that performs an action or carries a token without confirming who sent it |
| Uploads and stored files | A content type or extension taken from the client and trusted; HTML or SVG served inline from the app's own origin; a stored filename or key built from user input; a file reachable before its scan or ownership check; a presigned URL whose key, method, size, or lifetime is wider than the one operation it is for; file bytes relayed through the app, a bucket opened up, or storage credentials handed out where the provider can sign a URL instead (S3, R2, and any S3-compatible store) — when that is a defect, and when relaying is right, is in [PLATFORM-LIMITS.md](references/PLATFORM-LIMITS.md#hunt-object-storage) |
| Data access | Missing owner or tenant filter (IDOR); a cache key missing its tenant or user component, so one reader's entry serves another's request; an authenticated response a CDN or shared proxy may cache; a cache populated before the authorization check; N+1; unbounded result set; missing index for a new lookup or foreign key |
| Migrations and rollout | A migration that isn't backward-compatible with the running code — the expand/contract violation behind a broken deploy; long-locking DDL or an in-migration backfill on a large table; an irreversible migration; a removed or renamed column, job class, config key, or param that old code, queued work, or an outside caller still uses — [trace the deploy window](../code-review/references/DEFECT-TRACES.md#the-deploy-window); behavior-changing work with no flag, or a default-off flag whose *off* path still changes behavior (AGENTS.md §5, *Safe rollout, feature flags & migrations*) |
| Authentication and authorization | Protected operation reachable with no check; authenticated but not authorized; a check that runs after the side effect; identity taken from client input; a state change with no CSRF token; a session cookie loosened to `SameSite=None` with no cross-site flow that needs it; an API path missing the check its UI path has; a JWT read with `decode` rather than verified, a verifier that accepts `alg: none` or lets the token choose its algorithm (a public RS256 key accepted as an HS256 secret), or no `exp` check; a session id kept across login (session fixation); a login, 2FA, password-reset, or SMS endpoint with no rate limit, or whose responses tell a registered account from an unknown one |
| Identity lifecycle and federation | An OAuth or OIDC callback with no `state` or PKCE check, or a `redirect_uri` matched by prefix; an ID token accepted without checking its audience and issuer; an account linked or signed in on an email the provider never verified; emails compared under different case or Unicode normalization at signup and login; a reset, invite, or magic-link token that is reusable, never expires, or goes out in a link built from the request's `Host` header; sessions, API tokens, or socket connections that outlive a password change, a role removal, or a deactivated account |
| Realtime and GraphQL | A channel join or subscription with no tenant or ownership check; authorization at connect but never again per message or after access is revoked; a broadcast carrying fields some subscribers shouldn't see; a socket handshake that accepts any origin alongside cookies; a nested resolver that skips the check its parent has; aliases or batching that defeat a rate limit; no depth or cost limit on a public schema |
| Money and business rules | A price, currency, discount, or total taken from the client rather than recomputed; a negative, zero, or fractional quantity; a refund or capture above what is left; amounts compared or added across currencies, or minor units assumed to be two digits; a split or rounding that loses the remainder; a single-use code redeemed twice; a required step skipped by calling the later endpoint directly; a limit enforced in the UI alone |
| Shared mutable state | TOCTOU between read and write — name the interleaving, step by step; non-atomic increment; missing lock or unique constraint, or a uniqueness check in application code only; a lock taken after the read it protects, or released before the commit; two paths locking the same rows in opposite orders; a retried job or endpoint that isn't idempotent, or an idempotency key recorded after the side effect; a lock, counter, or cache in one process's memory guarding what several processes touch — the shapes behind double-booking and double-charging. The rest, and how to prove one, are in [RACES.md](references/RACES.md) |
| Deferred and ordered work | A job enqueued inside a transaction onto a queue outside that database (Sidekiq on Redis), so it can run before the commit or after a rollback — a queue in the same database (Oban) commits with it and is safe; state captured at enqueue and stale at perform; events delivered twice or out of order, with an older one overwriting a newer; two jobs pending under one key; a side effect repeated because a later step in the same job failed — [walk the five questions](../code-review/references/DEFECT-TRACES.md#deferred-work) |
| Outbound and dynamic operations | SSRF via attacker-controlled host, including a host validated once and then resolved again at connect (DNS rebinding), parsed differently by the client than by the check, or reached through a redirect; path traversal (`..`, absolute paths, symlinks); unsafe deserialization; an XML parser that resolves external entities or DTDs (XXE); shell metacharacters; missing timeout; TLS certificate verification switched off for the call (`verify=False`, `rejectUnauthorized: false`, `InsecureSkipVerify`) |
| Agent and tool calls | Untrusted text — a ticket, a web page, a file, a tool result — reaching a model that can call a tool with side effects; model output run as SQL, shell, or a URL, or rendered as HTML, without the validation any other untrusted input gets; a tool that trusts an id the model supplies instead of the caller's own authorization; one agent holding private data, untrusted input, and an outbound channel at once; an approval gate that a retry or a second tool skips; a hook or policy check that allows on a parse error, a timeout, or a missing binary, or that matches a command by substring, so quoting or chaining gets past it |
| Resource consumption | Allocation or iteration sized by a client-controlled count, length, or page size; a collection endpoint with no pagination or hard cap; a body, file, or result read whole into memory; a decompression bomb (zip, gzip, or a pixel-bomb image); CPU-heavy work a caller can trigger cheaply, including a regex that backtracks catastrophically; a pooled connection held across an external call; unbounded concurrency or queue fan-out; a retry loop with no ceiling — the full list, and how to measure and rate one, is in [EXHAUSTION.md](references/EXHAUSTION.md) |
| Platform and providers | Code that passes locally and fails where it deploys: request data in a global one instance shares between requests, work dropped after the response, session state through a transaction pooler, a lock or rate limit on an eventually consistent store, a memory, CPU, time, body-size, or connection cap that real input reaches — read [PLATFORM-LIMITS.md](references/PLATFORM-LIMITS.md), and take each number from the provider's docs |
| Secrets and crypto | Hardcoded credentials, including one baked into a container image through `ENV` or a build `ARG`, where every layer keeps it; secrets in logs, errors, or telemetry; non-CSPRNG randomness, or MD5, SHA-1, DES, RC4, or ECB mode, for anything security-bearing; a password stored under a fast hash rather than bcrypt, scrypt, or Argon2; a fixed IV, nonce, or salt; home-rolled crypto; non-constant-time comparison |
| Cryptographic configuration | A change that removes or blocks post-quantum key exchange, adds a weak group, invites a downgrade, or fixes a key or pin nobody can rotate — read [CRYPTO-CONFIG.md](references/CRYPTO-CONFIG.md) for each shape and how to rate it |
| Dependencies | A newly added or bumped package carrying a known CVE — check it with the ecosystem's audit tool (`npm audit`, `bundle audit`, `pip-audit`, `trivy fs --scanners vuln .`), never from memory, and put it under "could not verify" when the tool can't run. On a stranger's PR none of these runs in or against its files, except the one scan [PULL-REQUEST.md](references/PULL-REQUEST.md#nothing-from-a-stranger-runs-here) allows. Also: an install or postinstall hook that executes on `install`; a typosquatted or unmaintained package; a pin replaced by a floating range; a transitive addition nobody chose (AGENTS.md §2, *Quality attributes (always design for these)*) |
| CI and build pipeline | For GitHub Actions, the security axis of the `github-actions` skill, applied to the changed files: read [its reference](../github-actions/references/SECURITY.md) rather than hunting from memory. On any other runner, and in build or release scripts: text an outside contributor controls reaching a shell; a secret or write token available to a job that runs their code; a third-party step, base image, or script fetched by a mutable reference; a privileged job consuming an artifact or cache an unprivileged one wrote |
| Service contracts and isolation | A caller trusted for its network position, a deploy-order break between the two sides, a payload the producer never really sends; one service reading another's tables, staging holding production's credentials, or one tenant's load starving the rest — the full lists are in [BOUNDARIES.md](references/BOUNDARIES.md#hunt-service-contracts) |
| Configuration and environment | An allowlist looser than its description, a check that only production runs, a forwarded header trusted with no known proxy, a library default inherited silently — the full list is in [BOUNDARIES.md](references/BOUNDARIES.md#hunt-configuration-and-environment) |
| Error paths | Swallowed exception, ignored rejected promise, missing `await` on a fallible call, dropped `{:error, _}`; an unexpected error rescued and logged but never reported to the tracker; messages leaking internals or PII; partial failure leaving inconsistent state (AGENTS.md §6, *Error handling, observability & reliability*) |
| State and arithmetic | Invalid state transitions; numeric overflow or float money; off-by-one; empty, null, and boundary inputs; a date computed in the server's zone rather than the venue's or user's, a DST gap or repeated hour, or an expiry compared with the wrong side of its boundary; a branch that falls out with no return; a closure capturing a stale value |

The table is a lookup order, not a priority order. Work the surfaces in the order step 1 ranked them — auth, money, and tenancy before logging and config — and remember that *State and arithmetic* and *Error paths* are owed on every file however far down they sit here.

Three classes sit outside the table, because a diff hides them:

- **What the change removed.** A deleted validation, authorization check, bound, or test is a finding. Added lines attract the eye — the deletions are in the same diff, so read them.
- **What the change never handles.** The missing authz check, the absent CSRF token, the unhandled error branch. An absence occupies no line, so ask what *should* be here, not only what is.
- **What the change makes wrong elsewhere.** A new enum value reaching an old `case`, a new role missing from an old allowlist, a new error class no existing `rescue` lists, a private function that now has an untrusted caller. Search the repository for every place that enumerates or assumes what the change extended, and cite both ends: the changed line and the unchanged one it breaks.

### 4. Verify before reporting

Unverified findings are this skill's failure mode. Every candidate clears all four:

1. **Trace it.** Name the caller, the input, and the privilege level that reaches it — and, where the change crosses a service boundary, who reaches it in the deployed topology rather than only in the code. No concrete path means it isn't a finding yet — drop it, or report it under "could not verify" with the gap named.
2. **Look for the guard elsewhere.** Middleware, a base class, a `before_action`, a DB constraint, a validation layer, the caller, or the infrastructure — an ingress rule, a network policy, a gateway's auth. The check is often real and simply not in this hunk — but find it. "The framework handles that" is a dismissal, not a guard: confirm the protection is switched on and covers *this* path before dropping a candidate. "It's internal" is the same dismissal: confirm the guard exists in every environment that can reach the code.
3. **Look for a test.** An existing test pinning the behavior is evidence it's handled.
4. **Read the whole enclosing function and its call sites**, not the hunk. A diff-shaped view of the code produces diff-shaped mistakes.

**Prove it by running it, where that's cheap and safe.** A `curl` at a local server, a REPL snippet, a timing check on the regex, the production allowlist run against crafted URLs, or a query against a dev database settles candidates a static read can't — and turns "no guard I could find" into a trigger you can write down. The boundaries are not negotiable: local or disposable dev environments only, never production and never a shared or staging system holding real data; read-only or trivially reversible; no destructive command; no [stranger's code](references/PULL-REQUEST.md#whose-code-it-is); and no edit to the repository — put a scratch file outside the working tree if you need one. Running a probe is not repairing: it produces evidence, and the code stays as you found it. When a probe would need to cross any of those lines, don't run it — report the finding under "could not verify" and name what proving it would have taken. A stranger's code is the exception: a finding whose trace is complete stays a finding, with the probe written out as text, and only one with a gap in its trace goes under "could not verify".

**Severity is reachability × impact, and it takes both.** Severe impact means data loss or corruption, code execution, exposed credentials, another tenant's or user's private data, account takeover, money moved wrongly, or an outage of the service or a core flow.

| Severity | Means |
| --- | --- |
| Critical | Severe impact that anyone unauthenticated, or any ordinary account, can cause at will — or that normal use causes with no attacker at all |
| High | Severe impact that takes a race, a precondition an attacker can arrange, or a privileged role that shouldn't have that power; or, on a normal path, a broken invariant, a wrong result, a silent failure, or a visible failure with no ready workaround |
| Medium | Severe impact that needs conditions an attacker can't arrange and normal use rarely produces; or limited impact on a reachable path; or a visible failure on a normal path with a workaround that whoever hits it, person or program, can use on the spot. No workaround lowers a wrong result or a silent failure, since nobody knows to use it |
| Low | Real but bounded — a defensive gap, a noisy failure, a small resource leak |

Reach alone never sets the level. An unauthenticated endpoint that reveals whether an email is registered is Medium, not Critical: ask what the attacker holds afterward. State the trigger for anything Critical or High. If you can't say who does what to set it off, it's Medium at most. Where a service or its infrastructure decides who can reach the code, rate reach against the deployed topology: [BOUNDARIES.md](references/BOUNDARIES.md#rate-reach-against-the-deployed-topology).

**Don't report:** issues with no reachable path; defense-in-depth wishes dressed as vulnerabilities; framework behavior you didn't verify; style, formatting, or naming; anything a linter or type-checker already enforces; a risk the repo had documented as accepted before this change, in a `SECURITY_MODEL.md`, an ADR, or a doc that passes [every test for one](../security-model/references/READING.md#when-an-exclusion-or-accepted-risk-counts).

### 5. Report the evidence

```markdown
## Bug Hunt: [base and HEAD, "+ uncommitted" where included; or "working tree"; or the code named, at its revision]

[N findings — worst is <severity>: <one line>.  |  No significant issues found.]

### Findings

**1. <Severity> — `path/to/file.rb:42` — [one-line description]**
- **Problem:** what's wrong
- **Trigger:** who reaches it, with what input, at what privilege
- **Evidence:** why it's real — no guard at X, no test covering Y
- **Fix:** concrete suggestion
- **Reference:** OWASP / CWE / RFC, or the security model's `INV-n`, where one applies

### Coverage
Reviewed N of N changed files [or, for named code, which files]. [Left out of scope: N commits / uncommitted files, or nothing.] [Security model: each one read and its revision, or none; every finding dropped as an exclusion or accepted risk, with what covers it; any accepted risk past its date; anything this change loosens.]

| Surface | Instances | Checked for | Result |
| --- | --- | --- | --- |
| [each mapped surface] | `file:line`, … | [the classes actually hunted] | [finding #N / clean — the guard at `file:line` / not hunted — why] |

- Not applicable: [surfaces with no instance in this change]
- Beyond the repository: [counterpart services, deployment config, and IaC read, each at its revision — or "none — reachability inferred from code alone"]
- **Could not verify:** [what, and why — the honest half of this report]
```

Every mapped surface gets a row, plus *State and arithmetic* and *Error paths*. "Clean" needs something that makes it so; a surface you ran out of room for is "not hunted", never clean.

Order findings by severity, not by file, and report a defect once at its root cause rather than at every call site. Found nothing significant? Say so plainly — an empty report is a valid result, and a Medium invented to look thorough costs the reader more than it gives.

The report is where this skill stops. Whether to fix anything is the reader's call, not yours — but once they've made it, `tdd` is where the fix belongs: a failing test that reproduces the finding first, then red-green-refactor. An obvious fix is not a mandate to start writing it.

## Gotchas

- **A committed secret is already in git history.** Report the file and line, never the value; the fix is rotation plus history removal, not deleting the line. One still uncommitted needs only to come out before the commit.
- **Large changes: fan out, don't skim.** Skimming a 40-file diff yields a confident, empty report — the worst output this skill can produce. Use the `fan-out` skill, one agent per surface group, each given the diff command and its slice of the map, and aggregate the findings yourself. For a pull request, also give each its URL, `headRefOid`, and whether its code may run, by [Whose code it is](references/PULL-REQUEST.md#whose-code-it-is).
- **Absence of evidence isn't evidence of absence.** "I didn't see an authz check" and "there is no authz check" are different claims. Put the first under "could not verify".

## Attribution

- [getsentry/skills](https://github.com/getsentry/skills/tree/main/skills/find-bugs) - find-bugs, Apache-2.0
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [ulpi-io/skills](https://github.com/ulpi-io/skills/tree/main/find-bugs) - find-bugs
- [github/awesome-copilot](https://github.com/github/awesome-copilot/tree/main/skills/security-review) - security-review, MIT
- [getsentry/skills](https://github.com/getsentry/skills/tree/main/skills/security-review) - security-review
