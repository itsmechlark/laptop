# How much of the suite to run, and when

A suite that takes a few minutes needs none of this: run all of it before the
first test and again at close-out. Read on when the suite is large, slow, split
across CI machines, or spread over the packages of a monorepo. There, "run the
full suite" can cost an hour or fail for want of a service, and an agent told to
do it anyway either burns the session or quietly skips it.

The rule for every run: **the smallest scope that answers the question, and a
report that names the scope.** "The suite passes" is a claim about the whole
suite. Never make it for less.

## Size the suite before running it

Don't find out how long it takes by starting it. Three reads settle it:

- **What the repository says.** `AGENTS.md` or the README may name an
  affected-only command or say the full suite is CI's. That wins over
  everything below.
- **How CI runs it.** The CI config shows the command, the parallel jobs, the
  service containers each needs, and the paths that gate a job. CI is not always
  GitHub Actions; [RUNNERS.md](RUNNERS.md#discover-dont-guess) lists where to
  look. The last run on the default branch gives its duration. Check that
  parallel jobs really split the tests: four shards of ten minutes is about
  forty minutes here, but four jobs running one unsplit command is ten.
- **How many test files there are, and where.** Count them per package or
  engine with `git ls-files`.

Then place it. The time decides, not the layout: a monorepo whose whole suite
takes three minutes is quick.

| The suite | Baseline | Close-out |
| --- | --- | --- |
| **Quick** — about five minutes or less | Full suite here | Full suite here |
| **Slow** — runs here, up to about half an hour | CI's result for the base commit, plus the affected scope here | Full suite here, once, in the background |
| **CI-only** — longer, or needs services, shards, or credentials this machine lacks | CI's result for the base commit, plus the affected scope here | Affected scope here; the full suite is CI's, and reported as not run |

The times are defaults, and the user's word or the repository's replaces them.
Leaving the suite to CI only works where CI runs it on pull requests. Where it
doesn't, run here what this machine can, and tell the user that nothing will run
the rest before the merge.

## The four scopes

| Scope | What it holds | When |
| --- | --- | --- |
| **Active test** | One example | After every change |
| **Neighbors** | The test files of what you edited and of its direct callers | At each green, and after each later fix |
| **Affected** | Every package, engine, or app the change touches, and those that depend on them | Baseline and close-out |
| **Full** | Everything CI runs | As the table above says |

Write the choice down once, before the first test: the tier, the command for each
scope, the directory each runs from, the base ref, and what is left to CI. Every
later step and every agent you dispatch uses that note rather than working the
scope out again. `feature-dev` records it in Phase 0.

**When the affected tests can't all run here either,** because they need the same
missing service, split them. Run what works without it, usually the unit tests,
and name the rest as not run. If the project ships a way to start the service
locally, such as a compose file, ask before starting it; an agent that can't ask
names those tests as not run. A test-first cycle needs its own test to run here:
when even that one can't, stop and say so, since no red can be watched.

## The baseline on a slow or CI-only suite

**First half: CI's result for the exact commit you started from.** Look up the
default branch's run for that SHA; on a stacked branch, the parent branch's. A
job that path filters skipped did not run. Where that commit has no finished run,
the nearest earlier commit with one is weaker evidence: use it, and name the
commits in between as unchecked. Where CI can't be read at all, take the user's
word for that commit if they gave it and say that's the source; otherwise say so
and go on from the second half alone.

**Second half: the affected scope, run here, before the first edit.** It proves
this machine can run those tests at all, which CI's result can't. For the same
reason, don't accept a cached pass for it: `--skip-nx-cache` on Nx, `--force` on
Turborepo. The scope isn't known until you've found where the change lands, so
run it once you have, still ahead of the first test.

**Pick this scope by package name.** Nothing has been edited yet, so a
changed-files filter selects nothing, exits 0, and looks like a green baseline.

Record failures by name. When the work later reaches a package outside the
baseline and a test there fails, look at CI's result for the base commit, or run
that one file in a clean checkout of it, before treating the failure as yours.

## Finding the affected scope

**Let the workspace's own tool work out the dependents where there is one,** since
it knows the dependency graph and you would be guessing. Use the version the
repository pins, and the script or target name it defines, often not `test`.

| Tool | At the baseline, by name | At close-out, by change |
| --- | --- | --- |
| Nx | `nx affected -t <target> --files=<a file in each project>` | `nx affected -t <target> --base=<base>` |
| Turborepo | `turbo run <task> --continue --filter='...<package>'` | `turbo run <task> --continue --filter='...[<base>]'` |
| pnpm | `pnpm --filter '...<package>' --no-bail --no-sort run <script>` | `pnpm --filter '...[<base>]' --no-bail --no-sort run <script>` |
| Vitest | `vitest run <paths>` | `vitest run --changed <base>` |
| Jest | `jest <paths>` | `jest --changedSince=<base>` |
| Mix umbrella | `mix test apps/<app>/test`, for the app and each app that depends on it | The same |
| Go | `go test ./<pkg>/...`, for the package and its importers | The same |
| Cargo | `cargo test --no-fail-fast -p <crate>`, for the crate and its dependents | The same |

Vitest and Jest follow imports inside one package. In a workspace, pick the
packages with the workspace tool first.

**List the selection before running it.** Every package you edited, or plan to
edit, must be on the list, along with the ones that use it:

- Nx: `nx show projects --affected --withTarget=<target>`, with the same
  `--files` or `--base`
- Turborepo: the same command with `--dry`
- pnpm: `pnpm --filter '<filter>' ls --depth -1`. This lists a package even when
  it has no script of that name, and the run then skips it without saying so, so
  check each one's `package.json`
- Vitest: `vitest list`; Jest: `--listTests`

When a package is missing from the by-change list, use the by-name form for it.
After the run, check that every package on the list reported tests, and that none
reported zero.

**Then look for users the tool can't see.** It knows only declared dependencies.
Search the rest of the repository for the package's name and path, and for the
class, route, event, job, or table you changed. A script that imports by relative
path, or an engine that calls yours by constant name, is in no graph. Add what
you find by name.

**`<base>` is the commit the branch was cut from:** `git merge-base HEAD
origin/HEAD`, or the parent branch on a stack. Without a remote, or where
`origin/HEAD` isn't set, take the merge base with the branch this one was cut
from. Always pass it: Nx and Turborepo otherwise compare with a local `main`,
which may be stale or not exist.

**Uncommitted work has to count,** because a slice under construction is all
uncommitted, and much of it untracked:

- Nx counts it with `--base` alone. Adding `--head`, which is how CI configs
  write it, limits Nx to committed changes, so don't copy CI's flags here.
- Vitest and Jest count it, untracked files included.
- pnpm counts edits to tracked files but not untracked ones. A change made only
  of new files selects nothing.
- Turborepo's documentation doesn't say. Check with `--dry`.

**Without such a tool,** as with engines or packages inside one application, the
scope is each unit you touched plus each that uses it. Read the declared
dependencies first (`*.gemspec`, `Gemfile`, `package.yml`), then make the same
search.

**Widen it when the change reaches further than the graph shows:** a lockfile, a
root config, a shared test helper or factory, a schema change, an event or HTTP
payload another service reads. Those affect everything that loads them. If that
comes to the whole suite, a slow suite runs in full at close-out as planned. On a
CI-only one, run the packages you edited and their direct dependents, and tell
the user that this change in particular needs CI's full run before it merges.

**Narrow it when one unit is itself huge.** A single engine can hold more tests
than most repositories. Run the directories covering what you touched, their
callers, and the unit's integration tests, then treat the rest of the unit as
part of the full suite: run here once if it's slow, or CI's if it's CI-only.

## Don't pay for the same answer twice

A result stands until something it covers changes. A slice needs one baseline
and one closing run, not one for every skill or agent that handles it.

| After | Run |
| --- | --- |
| A cleanup pass, or a review fix | The tests of the files it changed, and their neighbors |
| The last edit to the tree | The close-out run, once |
| A red close-out | The failures alone while fixing them. Once every one is fixed, the close-out run again, once |
| Any other edit after the close-out run | The close-out run again |

An edit is anything a test can read, so a formatter's rewrite and a translated
locale file count: finish those first. A note under `lore/` or `docs/` doesn't.

So a red close-out on a slow suite costs a second full run, and only one: collect
every failure from the first, and fix them all before starting the second. If the
user chooses not to wait for it, no run has covered the final tree in full, and
the report says exactly that: "Full suite: 3 failed; fixed, and those and the
affected packages rerun green. Not repeated in full."

Past the baseline, a cached pass from Nx or Turborepo is a real result when the
cache key covers everything the test reads. Where the test depends on something
outside it, such as a database, a running service, or an undeclared file, rerun
it without the cache.

## Running something long

- **Run it in the background where the host has that,** and give it a time limit
  well above the expected duration. A foreground call has a ceiling, often ten
  minutes, and a suite killed there has produced no result. Where the host
  can't, run the scope in pieces that fit.
- **Save the output to a file outside the repository, and keep the exit status.**
  Use `$TMPDIR`, since a file inside the tree counts as a change. Piping into
  `tail` or `grep` replaces the suite's status with theirs, so redirect to the
  file, record `$?`, then read the file. A second run to see output you threw
  away is the most expensive read there is.
- **Leave the tree alone while it runs.** An edit under a running suite makes the
  result describe neither version. Do read-only work, or wait as the host
  prescribes, never in a polling loop.
- **Quiet is not hung.** When it is well past its expected time, look once at
  whether the output file is still growing. Stop the run only when it has failed
  or hung, and never start a second beside it.
- **Two runs must not share a database, a port, or a scratch directory.** That
  includes agents in separate worktrees, which usually share one test database.
  Use the project's parallel setup when it has one, since that gives each worker
  its own database, and keep the worker count below the machine's cores. Without
  one, run them one after the other.
- **Don't fail fast on a baseline or a close-out.** Both need the complete list
  of failures, and some tools stop early by default. pnpm stops at the first
  failing package, and with `--no-bail` alone, recent versions still skip every
  package that depends on the failed one, hence `--no-sort`. Turborepo cancels the
  rest unless given `--continue`, and Cargo stops at the first failing test binary
  without `--no-fail-fast`. When the project's own script stops early, run the
  command inside it with the flag added.
- **Don't let the run install anything.** pnpm can install first when dependencies
  are out of date. Where installing isn't yours to do, add
  `--config.verify-deps-before-run=error` and it stops with a message instead.
- **Rerun only the failures while fixing them:** `rspec --only-failures` (needs
  `example_status_persistence_file_path` configured), `mix test --failed`,
  `pytest --lf`, `playwright test --last-failed`.

## Reporting it

Name each scope, its command, and its result, then what didn't run. For example:

> Affected scope (`orders`, `checkout`): 412 passed. Full suite: not run here,
> since it needs CI's services. It will run when the pull request opens.

A full suite left to CI is an open item for the user until CI has run it on this
commit. Pushing is their decision, so say it's waiting rather than push to find
out. When CI's result arrives and it's red, that is a failure of this work until
the baseline shows otherwise.
