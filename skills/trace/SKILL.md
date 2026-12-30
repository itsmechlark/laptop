---
name: trace
description: Run one scenario against the app in development and record, in order, what it actually did — every query written, job enqueued, email sent, and outside call made — with each step marked as seen running, only read, or stubbed. Use when asked to trace a scenario, run a flow and see what happens, find out which callbacks, jobs, or outbound requests a request really triggers, or check what the app sends to a provider. Not for explaining how code works by reading it, and not for diagnosing a known failure.
argument-hint: "[scenario — \"user creates an account\", a route, a command, or a job]"
disable-model-invocation: true
---

# Trace

Reading code tells you what should happen. Running it tells you what does: the callback three files away, the job that enqueues two more, the email that goes out twice, the provider payload carrying `#<Proc:0x…>` where a name belongs. This skill runs one scenario in development and writes down what happened, in order, with real values, marking every step by how you know it.

Scenario: `$ARGUMENTS` — empty means ask for one.

**Run this only when the user asked for a run.** It executes the app and writes to its development database. A question about how something works is `explain`'s, answered by reading; a failure whose cause is unknown is `root-cause`'s.

It fails two ways. The bad one: you read the code, write it up in the past tense, and it looks exactly like a run, so the reader trusts a guess as much as an observation. The loud one: a step that can't be undone runs for real. Both are prevented below; neither is excused by the trace being "just exploration".

## When to use this skill

- "Trace what happens when a guest cancels", "run signup and show me everything it does"
- Finding which callbacks, jobs, mailers, or broadcasts one request really sets off
- Checking what the app sends to an outside service, field by field
- Recording a flow's behavior before a refactor, to compare against after
- Not for explaining code by reading it — that's `explain`
- Not for finding why something is broken — that's `root-cause`, which reproduces before it reasons
- Not for judging the code or recommending changes — that's `code-review`

## Workflows

### 1. Pin the scenario

Turn the request into three things before running anything, found in the code rather than asked for:

- **Entry point.** The route and handler, command, or job that starts it. Two plausible ones (sign up by form, sign up by invite)? Take the common one, say which, and name the other as its own trace.
- **Starting state.** Who is acting and what already exists. Give every association the scenario reads or deletes at least one row: a delete run against a record with no children cannot show the child table it forgets.
- **Input.** Real params, not "valid params". Use reserved values that reach nobody: `sam@example.com`, a `555-01xx` phone number, a test card.

State what you picked in one line and go on.

### 2. Set up a development run

Run in the **development environment**, never test, staging, or production. Test swaps things out — inline jobs, fake mailers, stubbed HTTP — so a trace there records the harness as much as the app. Read [RUNNING.md](references/RUNNING.md) now: it has the drivers and recording taps per stack.

- **Confirm the data stores are local before anything writes.** A development config can point at a shared or staging database, and this run leaves its rows behind. Read the database, cache, queue, and search hosts from the config the app actually loads, environment variables included, and print only the host and database name: a connection URL carries its password. Go on when each is a local socket, a loopback address, a container or a file on this machine, or a store inside the process. A local port can still be a tunnel, so check a port that isn't the service's usual one. For anything else, stop before the run, name the host, and ask.
- **Build the starting state fresh** with the app's own models or factories, so every id in the trace is one this run made. Never borrow existing rows: a development database restored from production holds real people.
- **Drive it in-process** when the stack allows: a script that loads the app and sends the request through it. Same process means you can wrap outgoing calls and subscribe to the framework's events. Fall back to the dev server on a spare port only when nothing can be driven in-process, and stop it after.
- **Stub anything that reaches a person, costs money, or can't be undone, before the run starts**: email, SMS, and push not routed to a local catcher; payment, LLM, and other paid APIs not in test mode; process kills, dropped databases, files moved or deleted outside the repo. Decide from the configured host or mode flag, never by printing a key. The stub records what would have been sent and returns what the real call would. A step that can't be intercepted safely ends the run: trace the rest by reading, marked `read`.
- **Record every outside call at the transport**, URL and body, stubbed or not. Most recording taps only observe: WebMock's `after_request` and Finch's telemetry fire once the call has already left, so a tap is never where you decide to hold one. Then read each captured body field by field. Anything that isn't what the code plainly meant to send goes in Surprises.
- **Follow the chain.** Hold the jobs the scenario enqueues, then perform them yourself after the request returns, one level at a time, until nothing new is enqueued or you reach a stub. Never start the app's real worker: it picks up jobs this run didn't queue.

### 3. Run it and leave nothing behind

Note `git status --porcelain` and `git rev-parse --short HEAD` first; a dirty tree means the trace ran against HEAD plus those changes, and says so. Put the script and its output in a git-ignored scratch location or `$TMPDIR`, run, capture, then:

- Delete the throwaway files. `git status` after must match before; if the run changed a file you didn't write, that is a finding.
- Stop any server or process you started, by its own id.
- Leave the rows the run created in the development database, and list them by table and id. Deleting them runs more code you haven't traced.

A run that won't start — missing database, unapplied migration, a dependency not installed, the sandbox denying a read — is a result. Don't install or upgrade packages to get past it. Try the other driver once; if nothing runs, trace the whole path by reading and say at the top that nothing executed.

### 4. Write it up

Fill in [TRACE.md](templates/TRACE.md). What makes a trace worth having:

- **Every step is marked.** `ran`: seen in this run's recorded output. `read`: taken from the code. `stubbed`: the code reached it and you intercepted it. A step you only read is never written as though you watched it.
- **Real values from the run.** `INSERT INTO users (email) VALUES ('sam@example.com')`, `Project id=17`, `WelcomeEmailJob enqueued on default` — not "a user is created". The drawing and the ledger quote the same run.
- **Order is the point.** Draw it as a sequence, branching only where the run took a branch or a guard stopped it, under about seventy columns, labels from the codebase:

  ```
  POST /users  email=sam@example.com
     |
     v
  UsersController#create
     |-- INSERT users id=31
     |-- after_create: provision_workspace
     |     |-- INSERT organizations id=9
     |     `-- INSERT projects id=17
     |-- enqueue WelcomeEmailJob            (performed: stubbed mail)
     v
  302 -> /projects/17
  ```

- **Surprises get their own list**: what someone reading the code would miss — a callback far away, a query per row, a job that runs twice, a write inside a GET, a malformed outbound field. None is a finding too; write "none" rather than inventing one.
- **Holes get named**: what was stubbed, only read, switched off for the script, or where the chain stopped, and why. That is what the next person checks by hand.

Prose stays short. The drawing and the ledger carry the trace; prose explains the surprises.

### 5. Save it

```sh
root=$(git rev-parse --show-toplevel)
dir="$root/docs/traces"; [ -d "$dir" ] || dir=~/.agents/traces
echo "$dir"
```

Anchor to the repo root: from a subdirectory, a relative `docs/traces` misses the one that exists. The repository's `docs/traces/` when it exists. **When it doesn't, the trace goes to `~/.agents/traces/` and carries `metadata.repo`**, the repository's name from its remote's basename, never a path. Never create `docs/traces/` in a repository that doesn't have one; the directory existing is how the repository opts in. Say which of the two you wrote to.

Name the file `<YYYYMMDDHHMMSS>-<slug>.md`, the timestamp from `date +%Y%m%d%H%M%S` and the slug naming the scenario (`guest-cancels-booking`), never a roadmap, slice, or spec number, wherever it would sit (`guest-cancels-booking-in-s2` is `guest-cancels-booking`). The frontmatter is in the template: `name` is the scenario slug, stable across re-runs; `metadata.topic` is the topic of the spec or slice the scenario belongs to when one exists, else the slug.

**A re-run supersedes, never overwrites.** Before writing, look in `$dir` for an earlier trace with the same `name`, and in the global root the same `repo:` too:

```sh
grep -l '^name: <slug>$' "$dir"/*.md 2>/dev/null
```

A match that is still `current` gets `metadata.status: superseded` and `metadata.superseded-by` with this trace's filename, this trace names the match in `metadata.supersedes`, and the reply says in one line what changed between the runs — that difference is often the most useful thing in either. Never edit the earlier trace beyond those two fields: what the code did then is the record. A directory whose existing traces use another shape wins; match it and say so.

The file is the record; the reply is the headline. Give the path and at most three bullets: what the scenario did in one line, the biggest surprise, and anything stubbed or only read that limits how far to trust it.

A trace records what one run did. It is not a spec and not a review, so it recommends nothing. A real bug the run exposed — a double charge, a write that skips authorization, personal data in a field meant for an id — gets one plain line to the user outside the trace.

## Gotchas

- **Past tense is a claim.** "Sends the welcome email" written from reading the mailer looks identical to one you watched. Mark it `read`, or run it.
- **Development config can hold live credentials.** A development setup pointing at a real mail relay or a live-mode payment key sends real mail and real charges. Check where each outside call is configured to go before letting any through.
- **Redact before writing anything down.** Captured bodies and headers carry tokens and keys; replace them with `[REDACTED]` in the trace and the scratch output alike. A trace in `docs/traces/` gets committed, and one in `~/.agents/traces/` can be moved into a repo later.
- **The sandbox looks like the app failing.** A denied `.env` read, a blocked socket, or a refused outbound host produces an app error that isn't the app's. Read `~/.agents/references/SANDBOX.md` before recording it as behavior, and list it under Holes when it shaped the run.
- **A trace is one run.** A different actor, flag, or tenant can take a different path; name the conditions that held so the reader knows what wasn't covered.

## Troubleshooting

| Issue | Solution |
| --- | --- |
| The app can't boot in development (missing service, unapplied migration) | Report it as the result. Don't migrate, install, or start services the user didn't ask for; trace by reading and say nothing executed. |
| An in-process request breaks the script's next query | Per-request state leaked; clear it between requests (Rails: `ActiveSupport::ExecutionContext.clear`). |
| Development guards reject the scripted request (host allowlist, CSRF, forced browser preview of mail) | Turn each off for the script only and list it under Holes. |
| Auth can't be satisfied from a script | Sign in through the app's real sign-in route; failing that, call the code just past the auth check and mark the check `read`. |
| Outbound calls go through a client you didn't wrap | Find the HTTP client the app uses (axios, Faraday, an SDK's own transport) and wrap that; an unwrapped client means an unrecorded call. |
| The chain never ends (jobs enqueue jobs) | Stop at a fixed depth, say which, and list what was still queued under Holes. |

## References

- [RUNNING.md](references/RUNNING.md) — driving the entry point in-process, wrapping outgoing calls, holding jobs, and subscribing to the framework's events, with Rails, Phoenix, and Node specifics. Read it before step 2.
- [TRACE.md](templates/TRACE.md) — the trace skeleton to fill in at step 4.

## Attribution

- [thoughtbot/the-process](https://github.com/thoughtbot/the-process/tree/main/skills/trace) - trace, MIT
