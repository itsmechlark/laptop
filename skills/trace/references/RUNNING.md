# Running and recording a trace

Drive the entry point from a script that loads the app in development, record what leaves the process, and keep everything in order. Use what the stack already emits before writing taps of your own, and prefix every line you print with `TRACE` so it filters out of the framework's noise.

## The shape of every run

1. Load the app in development, in-process.
2. Install the taps: outgoing HTTP, the framework's events, a held job queue, stubs for anything destructive.
3. Build the starting state fresh.
4. Send the request, or call the command or job.
5. Perform the held jobs, one level at a time, recording as before.
6. Print the ordered log. Then read the captured outbound bodies field by field before writing anything up.

## Driving it

- **A web handler.** Use the framework's in-process request helper when it works outside the test runner. Otherwise build the request object the framework passes in and call the handler directly.
- **A page that loads data.** Call the data-loading function the page calls, with the same arguments.
- **A command or job.** Invoke it the way the app's own entry point does, not by calling its internals.
- **Auth.** Create the user and whatever session or token record the app checks, then sign in through the real sign-in route as a browser would. If a script can't satisfy the auth library, call the code just past the check and mark the check `read`.
- **The dev server, as a last resort.** Start it on a spare port as a background process you own, send real requests, and stop it by its id. You lose the in-process taps, so outbound calls are visible only through the app's own logs.

## Rails

- **Driver:** `bin/rails runner tmp/trace.rb` runs in development by default. Inside it, `session = ActionDispatch::Integration::Session.new(Rails.application)`, then `session.host! "localhost"` (the default `www.example.com` fails development's host authorization), then `session.post "/users", params: { … }`. Read `session.response` for the status and redirect.
- **Events:** `ActiveSupport::Notifications.subscribe` to `sql.active_record`, `enqueue.active_job`, `perform.active_job`, `deliver.action_mailer`, `redirect_to.action_controller`, and `broadcast.action_cable`. Skip `SCHEMA` and cached queries; keep writes, and keep reads only when there are suspiciously many.
- **Where a write came from:** turn on `ActiveRecord.verbose_query_logs` for the run. It prints the calling `file:line` under each query in the log; note the log's size before and read only what this run appended.
- **Jobs:** `ActiveJob::Base.queue_adapter = :test` holds Active Job's. After the request, perform each from `enqueued_jobs` and clear the list before the next level. Two kinds slip past it, so search for both first. A job class that sets its own `queue_adapter` ignores the base one: give it the same instance, `ThatJob.queue_adapter = ActiveJob::Base.queue_adapter`, since `:test` there would start a second list you never read. A native Sidekiq job (`include Sidekiq::Job` or `Sidekiq::Worker`, enqueued with `perform_async`) never goes through Active Job. It lands in the real Redis, where a worker left running performs it with none of your stubs. `require "sidekiq/testing"` and `Sidekiq::Testing.fake!` hold those in each class's `jobs` list instead. Confirm the call in the installed version's source.
- **Mail:** letter_opener and its kin are catchers, but they open a browser tab; set `ActionMailer::Base.delivery_method = :test` for the script, read `ActionMailer::Base.deliveries`, and list the switch under Holes.
- **Outbound HTTP:** Ruby has no single function to wrap. With WebMock loaded, `WebMock.allow_net_connect!` plus `WebMock.after_request` records without blocking; `stub_request` turns a call into a stub.
- **Between requests:** call `ActiveSupport::ExecutionContext.clear`, or the next query can raise `NoMethodError` from query-log tags.

## Elixir and Phoenix

- **Driver:** `mix run --no-start tmp/trace.exs` with `MIX_ENV=dev`. Adjust config with `Application.put_env` before `Application.ensure_all_started(:my_app)`. Drive a route with `Phoenix.ConnTest.build_conn() |> Phoenix.ConnTest.dispatch(MyAppWeb.Endpoint, :post, "/users", params)`; it doesn't need ExUnit running.
- **Events:** `:telemetry.attach_many/4` to the repo's query event (`[:my_app, :repo, :query]` unless the repo sets its own `telemetry_prefix`), `[:phoenix, :router_dispatch, :start]`, `[:swoosh, :deliver, :start]`, and the job library's start and stop events.
- **Jobs:** with Oban, set `testing: :manual` before the app starts so nothing runs on its own. After the request, run `Oban.drain_queue(queue: :default, with_recursion: false)` once per level. Confirm both options in the installed version's docs.
- **Mail:** `Swoosh.Adapters.Local` is a catcher, and fine to let through.
- **Outbound HTTP:** attach to `[:finch, :request, :start]`, which carries the request struct with its body, for anything that runs on Finch, as Req does. To stub a call, point the configured base URL at a local listener, or swap the client module the app reads from config.

## Node and TypeScript

- **Driver:** import the route handler, or the framework's server object, and call it with a constructed `Request`; for a framework with no in-process entry, use the dev server.
- **Outbound HTTP:** wrap `globalThis.fetch` before anything imports the app's clients:

  ```ts
  const realFetch = globalThis.fetch;
  globalThis.fetch = async (input, init) => {
    if (Symbol.asyncIterator in Object(init?.body)) {
      const url = input instanceof Request ? input.url : String(input);
      console.log("TRACE http", init?.method, url, "<stream>");
    } else {
      const req = new Request(input instanceof Request ? input.clone() : input, init);
      console.log("TRACE http", req.method, req.url, await req.text());
    }
    return realFetch(input, init);
  };
  ```

  Reading the method and body from a `Request` is what catches a call made with a `Request` object, where `init` is empty and a POST would be logged as a GET. The first branch is for a body passed as a stream, which can be read only once: logging it would break the app's own call.

  Check the app doesn't use axios, got, or an SDK with its own transport. If it does, wrap that instead.
- **Queries:** listen on the client the app itself uses, since a second `PrismaClient` made in the script sees none of the app's queries. Import that client and call `prisma.$on("query", …)`. It fires only when the client was built with `log: [{ emit: "event", level: "query" }]`; if it wasn't, add the option where the app builds it and restore the file afterwards. When the exported client was built with `$extends`, it may have no `$on`: attach the listener to the base client before the `$extends` call, in the same temporary edit. Other ORMs have an equivalent logger hook.
- **Jobs:** replace the enqueue function the app calls (its queue module's `add`) with one that records and holds, then run the held handlers yourself.

## Stubbing what must not run

Replace the function the app calls with one that records its arguments and returns what the real one would. That covers a kill, a `dropdb`, a delete outside the repo, or a send to a live provider. For file operations, point the configured directory at a folder under `$TMPDIR` instead. If the app calls the dangerous thing in a way you can't intercept from the script, stop the run before it, and trace the rest by reading.

## When nothing else works

Print statements at each step's entry and exit, in a copy of the file you restore afterwards. `git status` after the run must match before.
