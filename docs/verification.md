# Verifying the payload

The commands are in `AGENTS.md` under [Commands](../AGENTS.md#commands), and
what CI runs for you is under [CI](#ci) below. This file is the reference
behind them: what `scripts/check-payload` settles and what it leaves to a
person, how the fixtures under `spec/` are kept honest, which skills earn a
trigger eval, and how spelling is enforced.

Read it before adding a check, a fixture, or an eval set, and when a failure's
reason isn't obvious from the message it prints.

## What `check-payload` covers, and what it deliberately doesn't

**Scope is the published payload**: `skills/`, `rules/`, `agents/`, and the
client configs. Bodies under `.agents/skills/` are not scanned directly — what is linked from
`skills/` gets checked through that symlink, and what isn't linked is
project-only and off the checker's books. Two asymmetries exist: vendored skills
(symlinks into `.agents/skills/`, recorded in `skills-lock.json`) produce
warnings rather than failures for shape findings, because their content isn't
ours to edit; local overlay entries (symlinks into `.agents/local/`, detected by
`readlink` target) are skipped entirely, because CI runs without the overlay and
their content is machine-local. A self-test in `check-payload` verifies the
detection pattern before the loops that depend on it. Re-vendor upstream instead
of splitting a long vendored `SKILL.md` in place.

Within that scope it mechanizes the half of the `agent-skills` review checklist
a machine can settle, plus cross-file invariants this document declares:
handoff invocability, `## Attribution` ↔ provenance-record agreement for both
skills and rules,
vendored-edit discipline, secret-path parity across clients, frontmatter and
size limits, resource links in both directions, anchor fragments (`#section`
must match a heading or `<a id>`), global-standards section citations
(`AGENTS.md §N` must resolve and name the section correctly), the `bin/srt`
shim's disambiguated npx form (`--package=`, not a bare positional that makes srt
wrap itself) plus valid `srt-settings.json`, which
`rules/` load for a given path (`spec/rules-cases.txt`), that the generated
Cursor rules stay in sync with their source, and that each subagent definition
holds across the three clients that read it.

The Cursor check re-runs `scripts/gen-cursor-rules` into a temp dir — the same
generator `mac` uses to render `.cursor/rules/*.mdc` from `rules/*.md` — and, for
each rule, re-derives the expected `globs:` from that rule's `paths:` and
compares. It fails if the generator errors, if an `.mdc` is missing, or if its
`globs:` or `alwaysApply: false` line drifts from the source. `rules/*.md` is the
canonical form; the `.mdc` set is generated and git-ignored, so this is the check
that keeps the two dialects from diverging silently
([ADR 0018](adr/0018-generate-cursor-rules-from-canonical-rules.md)).

The agent check reads `agents/*.md` the way each client does
([ADR 0024](adr/0024-subagents-wrap-skills-for-fresh-context-work.md)). It fails
when `agents/` holds anything but flat `.md` files (Claude Code scans
subdirectories; the generator does not), a name differs from its filename, the
description is missing, a name or description is quoted or a block scalar (the
generator copies both verbatim), a description holds ` #` or `: ` or opens with a
YAML indicator such as a backtick or a bracket (YAML reads a comment, a key, or
a tag there, so Claude Code does not get the description the file shows), `model` is neither a Claude Code alias nor
`inherit`, `effort` is not a level Claude Code defines,
`experimental.cacheTtl` is not `5m` or `1h`, the file
sets `hooks`, `mcpServers`, or `permissionMode` (capability only Claude Code
grants), the file sets `isolation` (an `agent-<id>` worktree that skips
`git-worktree`, and one the `Agent` hook never sees), a preloaded skill is
missing or flagged (Claude Code skips it with only a debug-log line), the body
never names a preloaded skill's `SKILL.md` path (Codex and Cursor do not
preload), the write tools Claude Code grants — after
`tools` and `disallowedTools`, in either list shape — disagree with `readonly`
(Claude enforces one, Cursor the other), or the body cannot be a TOML literal
string. It then renders the Codex TOML with `scripts/gen-codex-agents`
into a temp dir and parses each file with Python's `tomllib`; without Python
3.11+ that parse is a warning, not a pass. Last, it renders Cursor's copy with
`scripts/gen-cursor-agents` and fails if a rendered `model` is not `inherit`,
an `effort` survives, or `readonly` differs from the source
([ADR 0025](adr/0025-per-agent-models-are-claude-only.md)).

The skill frontmatter check applies the same test to each `SKILL.md`
description, where a ` #` costs more: the triggers and the boundary sentence
past the cut never reach the model, and nothing errors. It follows a plain
value onto its continuation lines and onto the line after `description:`, the
form two vendored skills use. A skill may quote the value to keep the
character; an agent may not, so it is reworded. On a vendored skill the finding
is a warning. One function serves both loops and is self-tested first against
a table of inline cases, each labeled with what a YAML parser makes of it; the
agents fixture then proves the agent loop reports it. The skill loop's own call
has no fixture.

The same loop fails a first-party `SKILL.md` that holds a numbered placeholder
(`$0`, `$1`, and so on). Claude Code substitutes them across the whole body, code
blocks included, and counts from zero: invoked with `alpha beta`, an awk
`$1 > 12000` reached the model as `beta > 12000`. An escaped `\$1` fails too,
since Codex and Cursor never unescape it. A body takes its input through
`$ARGUMENTS`, and a shell example uses `"$@"` or a named variable. Files under
`references/` are read from disk, not substituted, so they are not checked, and
neither are the project-only skills in `.agents/skills/`. On a vendored skill
the finding is a warning. The pattern is self-tested against inline cases.

Claude Code's `autoCompactWindow` in `.claude/settings.json` must be absent,
`"auto"`, or a whole number of at least 100,000. Claude Code drops any other
value without a warning and compacts at the model's full window instead
([ADR 0030](adr/0030-compact-at-500k-and-cache-long-waiting-agents-for-an-hour.md)).

The vendored-edit rule is the single check that looks past `skills/`, and only
at *which paths a commit touches* — never at a body's content. A vendored skill
edited by either its real or its symlinked path desynchronizes the hash
recorded in `skills-lock.json`, so the diff has to touch both or neither.

Handoff invocability is the one check that reads `rules/` as well as `skills/`,
because a rule can name a skill exactly the way a skill can, and `rules/rspec.md`
does. It fires only on a name written as `` `X` skill `` or `` skill `X` `` — a
bare backticked word is too often a filename to read as a handoff.

The anchor check complements the resource-link check, which resolves the file
but discards the `#fragment`. Fragments resolve against heading slugs
(lowercased, punctuation dropped, spaces hyphenated) plus any explicit
`<a id="…">`. Use the explicit form when a heading opens with punctuation —
``## `## Attribution` `` slugs to `-attribution`, not `attribution`.

Seven checks self-test against fixtures carrying deliberate violations:
invocability against `spec/invocability-fixture/SKILL.md` (four kinds),
reference-reachability and anchors against `spec/orphan-fixture/` (two each),
the srt shim form against `spec/srt-shim-fixture/srt` (two), agent
definitions against `spec/agents-fixture/agents/` (seventeen), `.env`
parity against `spec/env-parity-fixture/` (four), and transcript privacy
against `spec/transcript-privacy-fixture/` (four). A
different count fails the run. Don't "fix" those fixtures; their violations are
the assertion.

Three things stay human by design: **prose judgment** (whether a description
carries WHAT and WHEN, whether a body teaches something non-obvious), **rule
applicability** (it verifies which rules load for a path, never which ought to —
`rules/ember.md` claims a deliberately broad `**/*.js` and delegates the call to
the reading agent), and **trigger behavior**. Why the line sits there:
[ADR 0005](adr/0005-verification-stops-where-judgment-starts.md).

Trigger behavior belongs to the eval sets in `spec/trigger-evals/`, which need
`claude -p` (credentials, network, tokens) — run from a terminal before
shipping a description change, never in CI. `sh scripts/run-trigger-evals`
checks `claude auth status` first, drives `scripts/lib/run_eval_local.py`
(measures the skill where it is installed, detects the `Skill` tool firing), and
writes to git-ignored `artifacts/trigger-evals/`. After a description change, run
it with `--changed`, which skips every set whose last result still stands;
`--list` says which are due without a login or a model. `EVAL_CLAUDE=<alias>`
runs either through another command that starts `claude`, and keeps its results
apart.
`check-payload --collisions` is the cheap neighbor: a vocabulary-overlap report,
not a trigger prediction.

## Reviewing your own change

The checks here settle form: a link resolves, a policy matches its counterpart,
a hook gives the expected answer. They can't tell that a skill's instructions
are wrong. The `self-review` project skill covers that part, and an agent runs
it on its own diff before reporting. It checks each stated fact at its source,
runs each command as written from the places it is likeliest to break, tries a
changed skill with a fresh agent, and compares a guard's old and new behavior
on commands that really ran against stubs.

## `spec/` — the fixtures, and how they're kept honest

`spec/` holds everything `check-payload` reads rather than derives. Fixtures are
themselves validated, because a fixture that silently stops asserting is worse
than no fixture: it reports success.

| Fixture | Asserts | Validated by |
| --- | --- | --- |
| `spec/rules-cases.txt` | `<path> <rules that load, comma-separated, or `-`>` | Every named rule must exist as `rules/<name>.md`; a missing case file is a warning |
| `spec/invocability-fixture/SKILL.md` | One deliberate violation of each invocability kind, plus a skill and an agent named on one line that must not fire | Must yield exactly 4 detections, or the run fails |
| `spec/orphan-fixture/skills/alpha/` | An unlinked reference and a fence-only one, beside a legally one-hop file | Must yield exactly 2 detections, or the run fails |
| `spec/orphan-fixture/skills/alpha/SKILL.md` | A stale intra-file anchor and a stale cross-file one, beside an anchor that resolves | Must yield exactly 2 detections, or the run fails |
| `spec/srt-shim-fixture/srt` | A bare-positional npx form (srt wraps itself) and no version pin | Must yield exactly 2 detections, or the run fails |
| `spec/agents-fixture/agents/` | At least one violation of each agent-definition kind, across three files and a nested directory, plus a quoted description holding ` #` that must not fire | Must yield exactly 17 detections, or the run fails |
| `spec/env-parity-fixture/` | A `.env` entry dropped from the second list in a Claude-shaped and an `srt`-shaped file, a blanket `.env.*` that denies both templates, and a `.env.fixture` an unguarded glob would expand to | Must yield exactly 4 detections, or the run fails |
| `spec/transcript-privacy-fixture/` | One transcript path left undenied in each of a Claude-, Codex-, Cursor-, and `srt`-shaped file, Codex's by mirroring Claude's read grant | Must yield exactly 4 detections, or the run fails |
| `spec/trigger-evals/<skill>.json` | `[{"query": …, "should_trigger": …}, …]` | Shape, labels, and target skill — see below |

An eval set fails when it is invalid JSON, empty, has missing/empty `query` or
non-boolean `should_trigger`, repeats a query, has no positives, has no
negatives, or targets a nonexistent or flagged skill. Each describes a set that
cannot catch anything. The flagged-skill rule is narrower than it sounds: such
a set is *unrunnable* because the runner is `claude -p`
([ADR 0005](adr/0005-verification-stops-where-judgment-starts.md)); on
Codex and Cursor the skill's own body is the only guard
([Skills, rules, and agents](../AGENTS.md#skills-rules-and-agents)).

Adding a fixture is adding an assertion; the shape rules stop it from being
decorative. When one blocks you, the fixture is usually wrong.

## Trigger-eval coverage

Coverage is prioritized, not uniform: a skill earns a query set when it
**competes** with a sibling for the same requests, or when a **wrong trigger is
expensive**. `check-payload` warns for any first-party invocable skill that has
neither a set nor a place on the script's `evals_exempt` list; vendored skills
are excluded structurally. The rationale, and what moves a name off the exempt
list, is in
[ADR 0007](adr/0007-trigger-eval-coverage-is-prioritized.md).

**Adjacent skills share one query pool** with labels per skill, so a query
proves exactly one fires — `git-commit`/`pull-request`,
`code-review`/`find-bugs`, `codebase-design`/`domain-modeling`,
`grilling`/`review-response`, `agent-skills`/`agent-rules`. Labeling a shared
query should-trigger in both is unfalsifiable, so `check-payload` fails on it.
Pick a partner that can win the query — pairing against a flagged skill measures
nothing on Claude. A skill contested from several directions at once cross-labels
its positives as negatives in every neighbor rather than merging their pools;
`draft-plan` does, and `spec/trigger-evals/README.md` says why.

Three checks are worth understanding before you change them:

- **Secret-path parity derives its subjects** from Claude's own `Read()`
  denials rather than a hardcoded list, so adding a deny to
  `.claude/settings.json` *forces* the Codex and Cursor mirrors instead of
  relying on a reviewer noticing. A subject with no possible counterpart goes in
  the script's `parity_exempt` with its reason — never deleted. It also fails a
  `Read(/…)` with a single leading slash: Claude resolves that against the
  settings file, which is linked into `~/.claude`, so the rule guards only that
  directory while looking mirrored.
- **`.env` patterns are compared as a set, not a substring.** `.env.example` and
  `.env.sample` must stay readable and globs cannot exclude them, so the deny
  is a list of named variants. Every list is compared on its own against
  Claude's `Read()` list, including the second list in the same file (Claude's
  `sandbox.filesystem.denyRead`, `srt`'s `denyWrite`), and the check fails when
  any pattern matches a template file. `spec/env-parity-fixture/` proves it
  fires.
- **Session transcripts are denied to every client but their owner.** The paths
  differ per client by design, so they sit in `parity_exempt` and a separate
  check requires each other client, and `srt`, to deny them
  ([ADR 20261222191637](adr/20261222191637-keep-session-transcripts-private-to-their-own-client.md)).
- **The self-tests guard the checks whose clean result is indistinguishable from
  a broken one** — invocability and reference reachability are both silent when
  the payload is fine, and the invocability bug they exist for shipped for
  months with every other check passing. The srt shim self-test is the same
  shape: a self-wrapping shim passes exactly like a correct one, which is how
  that form shipped. Their fixture violations are the
  assertion; don't tidy them
  ([ADR 0006](adr/0006-fixtures-assert-with-deliberate-violations.md)).

Warnings never fail the run. Failures always do.

## Locale checker regression tests

Run `python3 spec/check_locales_test.py -v` with `ruby` on `PATH`, or with
`RUBY` naming the interpreter; `RUBY=/usr/bin/ruby` covers the macOS system
Ruby 2.6, the oldest the checker supports. Each case writes a source and a
target locale file to a temp directory, runs
`skills/translate-locales/scripts/check-locales`, and asserts the exit code
and the findings: one case per defect the checker must catch, and cases for
text that is Latin on purpose (`a la carte`, `(a)` list markers, emails) that
it must pass. The payload CI job runs them beside the client policy tests.

## Feature flag regression tests

Run `python3 spec/mac_features_test.py -v`; it takes about a minute. Each case
copies the tracked files to a temp directory and runs the real `mac` there with
a temporary `HOME`, replacing `brew`, `asdf`, `gem`, `sudo`, and the other
commands that would change the machine with stubs that log their arguments. The
cases check which packages, languages, and links each flag selects, that
`~/.laptop.conf` is parsed and never executed, and that a bad flag stops the run
before anything changes. They say nothing about whether a real install works.
The payload CI job runs them.

## Trigger-eval runner tests

Run `python3 spec/trigger_evals_test.py -v` with Python 3.10 or newer and `jq`.
Each case runs the real runner and engine in a temporary repository, with
`claude` replaced by a stub that answers from the query text, so no tokens are
spent. They cover which sets `--changed` picks, which saved results count, and
that a failed, interrupted, or empty run is never taken for a measurement, and
that a run through an alias in `bash` or `zsh` behaves the same. They
say nothing about whether a description triggers. The payload CI job runs them.

## Client policy regression tests

Run `python3 spec/client_policy_test.py -v` with Python 3.11 or newer and `jq`.
The payload CI job runs the same tests separately from `check-payload`.
They load the tracked Codex template and Cursor hooks and pass synthetic tool
input through their command hooks. The supplied commands are never executed;
the Codex command log is isolated in a temporary home directory.

The tests also check that Codex uses the user's shell profile without replacing
PATH. With Node installed, a subprocess probe starts the configured pnpm
lifecycle shell with `-c 'exit 0'`; it does not start an application or access
credentials.

Claude's worktree hooks in `.claude/settings.json` are covered too: the Bash,
`EnterWorktree`, and `Agent` guards (worktree isolation, a named dispatch
from inside an agent, and a name on a type that can dispatch agents) get the
same synthetic input. So does the `Monitor` guard, which keeps its records
under a temporary `TMPDIR`: a duplicate description, a fourth live monitor
however it is named, parallel calls racing past the limit, expiry, a lock left
by a killed hook, and record cleanup. The guard on `gh` and network `git` is
checked in both directions: the call shapes that lose the GitHub login are
denied, while chains that keep it, public and local remotes, and text that only
mentions the commands pass. Every command it lets into a chain must also be in
`sandbox.excludedCommands`. The same hook denies a `gh api` call that would POST
without saying so. Those tests cover a write beside a safe call, text handed to
a shell, an interpreter, or a file that is then run, shell syntax a parser is
likely to misread, plain searches that only mention the call, and a `python3`
that can't start. The guard on `~/.claude/skills` and `~/.claude/rules` is
checked in both directions too: each way of spelling the path is denied, and
text that mentions it or a repository's own `.claude/skills` passes. A 200 KB
command must not stall it. A separate test keeps Wrangler's login directory denied in Claude, Codex, and `srt`. The
`WorktreeCreate` hook — the one test that runs `git` — creates real
worktrees in a throwaway repository under a temporary `HOME`, then checks which
git-ignored files it linked and that it never replaced a real one. It skips
when `git` is missing.

These tests cover multiline command boundaries, shell quoting, line
continuations, download pipelines, parse failures, and safe commands that must
remain available. They verify hook decisions, not the clients' full approval
flow or OS sandbox. Use the `codex-config` validator and `codex sandbox` for
configuration loading and runtime permission checks when changing that policy.

## Spelling

`cspell` reads `cspell.json` at the root and checks Markdown, shell, JSON, and
TOML alike. Pass `--dot` or you check almost nothing that matters: without it
the payload under `.agents/`, `.claude/`, `.codex/`, `.cursor/`, and `.github/`
is skipped. Git-ignored output stays out via `useGitignore`, and `.git/` itself
via `ignorePaths`. Vendored bodies under `.agents/skills/` stay out too. The
project-only skills there are ours, so they are checked: `ignorePaths` names each
one as an exception, and a new one is added to it.

The `payload` job runs it on every push and PR, so a misspelling fails the build
instead of landing. Run it locally first anyway — `mac` installs `cspell`, and
an editor extension pointed at the same `cspell.json` shows the findings as you
write.

**American spelling, always.** `language` is `en-US` and stays there. A British
spelling is prose to fix, never a word to add: `behavior`, `neighbor`,
`judgment`, `labeled`, `organization`.

An unknown word is one of three things, and each has its own fix:

| It is | Fix |
| --- | --- |
| A typo | Fix the prose |
| Project vocabulary or a recurring identifier | Add to `words` in `cspell.json` — lowercase, alphabetical |
| A deliberate fragment: a truncated example, a regex stem | A `cspell:ignore` directive in that file, adjacent to the line it excuses |

`ignoreWords` in the config is for fragments with no file to live in —
`iskov`, `nterface`, and `ependency` fall out of `**L**iskov`-style bold markup
in `.agents/AGENTS.md`, which ships to every project and shouldn't carry a
directive comment for a local lint.

Vendored skills invert the middle row: their words go in `cspell.json` however
one-off they are, because a directive comment inside a vendored body is a
hand-edit, and a hand-edit desynchronizes the recorded hash.

## CI

`.github/workflows/tests.yml` runs on push to `main`, every PR, and
`workflow_dispatch`, as two independent jobs.

**`payload`** — `ubuntu-latest`, a few minutes, no Homebrew. Shellchecks
`check-payload`, `run-trigger-evals`, and the three `gen-*` scripts,
byte-compiles `scripts/lib/run_eval_local.py`, runs the command-hook,
locale-checker (on the runner's preinstalled Ruby), feature-flag, and
trigger-eval runner regression tests, then runs `check-payload` (on PRs with `--since origin/<base>` for the
vendored-edit check). Closes with the spell check — `cspell` comes from npm,
pinned to the major `mac` installs from Homebrew.

**`tests`** — the matrix of `macos-26` and `macos-15` with `fail-fast: false`:

1. `brew update`
2. `brew install shellcheck`
3. `shellcheck mac -e SC2039`
4. Unlink Homebrew's preinstalled `node` if present (runner-only workaround —
   the guard is `brew list node` so it never fails on runners without it)
5. `sh mac`

CI covers the happy path on a runner, which is not the same as a clean laptop.
For changes to `mac`, the real test is a run on a fresh macOS install in a
[UTM](https://mac.getutm.app) VM: prepare one machine with macOS installed and
first launch complete, then duplicate it before each test run.
