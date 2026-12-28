# Trigger-accuracy eval sets

20-query eval sets, one JSON array per skill:
`[{"query": "...", "should_trigger": true}, …]`.

The engine that reads them is this repo's own `scripts/lib/run_eval_local.py`,
driven by `scripts/run-trigger-evals`. It replaced the `skill-creator` skill's
`run_eval.py`, which measured triggering by dropping a `/slash` *command* file
into `.claude/commands/`. Commands are never offered to the `Skill` tool, so on
Claude Code 2.1.236+ that harness reported 0 triggers for everything. Nothing
here depends on skill-creator any more.

| Set | Why it exists |
| --- | --- |
| `draft-spec`, `slice`, `explain` | `disable-model-invocation` was removed, so these can now fire on their own for the first time |
| `git-commit` + `pull-request` | The highest description overlap in the repo when the set was written (0.188). `pull-request` also owns upkeep on an open PR — updating it from its base and fixing its checks — so the pool plants the line between that and the same work with no PR in the request: "rebase this onto main" and "why is CI failing on this branch?" stay negatives, while the versions that name a PR are positives. `root-cause.json` carries the CI pair as well, since a failing check on a PR is `pull-request`'s to route and a red default branch is `root-cause`'s to explain |
| `code-review` + `find-bugs` | Second highest when the set was written (0.118; 0.188 since both descriptions grew), and the boundary between them — verdict vs evidence — has never been tested. The agent-artifact queries carry that boundary onto diffs of skills, rules, subagents, and client policy, and add the one beside it: a merge verdict on such a change is `code-review`'s, a bypass proof is `find-bugs`', reviewing one skill or rule on its own is `agent-skills`' or `agent-rules`', and adding guardrails to an agent is `agent-safety`'s |
| `tdd`, `fan-out` | A wrong trigger is expensive: one hijacks an implementation turn into red-green-refactor, the other spawns parallel agents |
| `codebase-design` + `domain-modeling` | Both are design-time skills that fire on "this code is the wrong shape" requests, and `domain-modeling` hands work to `codebase-design` explicitly. The boundary — where the seam goes vs. what the words mean — had never been tested. The waitlist query asks what to refactor before a feature is built: `codebase-design`'s preparatory pass, which replaced a second placement positive when it folded in |
| `grilling` + `review-response` | Both fire on "push back on this technical judgment" requests. `grilling` is also an interview primitive that four siblings route into — `triage`, `find-bugs`, `draft-spec`, and `brainstorming` — which changes what a bad result costs: the expensive failure is a *missed* trigger, where the agent improvises an interview instead of loading this one, and term overlap cannot see that |
| `agent-skills` + `agent-rules` | Third highest overlap (0.122), above the `code-review` pair. They share every word that matters — frontmatter, description, glob, "never loads" — and differ only in which artifact is being written. `agent-skills` came off `evals_exempt` when `agent-rules` landed: low overlap was the reason it was exempt, and that reason expired |
| `draft-plan`, cross-labeled into `fan-out`, `slice` and `draft-spec` | Contested from three directions, and no single pairing covers it. `fan-out` is where the *expensive* mistake is — picking it spawns agents against briefs nobody wrote, picking `draft-plan` writes a document when the work was ready to dispatch. `slice` and `draft-spec` are where the *lexical* mistake is: `--collisions` puts `draft-plan <-> slice` at 0.163 and `draft-plan <-> draft-spec` at 0.094, while `draft-plan <-> fan-out` is off the board entirely. Term overlap could not have predicted the first, expense could not have predicted the other two. Read the `slice` score as a *result*, not a warning — it rose from 0.115 when `slice`'s exclusion was made to name draft-plan's artifact, which is overlap bought deliberately to reduce confusion. Not a shared pool — see below |
| `rspec` | Competes with `tdd` on "write specs for this": `tdd` owns the *order* (a failing example first), `rspec` owns the *shape and spec type*, service objects included. Standalone rather than a shared pool — like `tdd`/`fan-out` — because `tdd.json` already carries the RSpec-mechanics negatives that prove the reverse direction |
| `lore` | A wrong trigger writes a file into a shared repository, which is the expense. Standalone by necessity rather than preference: its two nearest neighbors — `agent-handoff` and `standup` — both carry `disable-model-invocation`, so a shared pool with either would measure a skill the runner can never see fire. The measurable contest is with `pull-request`, `domain-modeling` and `draft-plan`, whose artifacts a note must not duplicate, so those supply the negatives here. The reverse direction is deliberately one-sided for now: no `lore` positive is planted in `domain-modeling.json`, because that set is a shared pool with `codebase-design` and a third member would change what the pair asserts |
| `cold-read` | A wrong trigger spawns an agent, and the skill sits on two expensive boundaries: `grilling` ("poke holes in this plan") interviews the user where this reads the page, and `code-review` reviews a diff where this reads a document. Standalone for the reason `lore` gives second — `grilling.json` is already a shared pool with `review-response`, and a third member would change what that pair asserts. So the negatives come from the neighbors' own territory — `grilling`, `code-review`, `find-bugs`, `draft-spec`, `draft-plan`, `review-response`, `sharpen-prose`, `explain`, and `brainstorming`'s no-approach-yet case — plus two document chores no skill owns (updating a drifted spec, proofreading a README), and no `cold-read` positive is planted back in their sets. Its positives must say *who* reads — fresh, cold, no context, someone who wasn't there — because a bare "review this spec" is genuinely ambiguous between a cold read and a self-review |
| `simplify-code` | A wrong trigger edits code where the user asked for a report: "review this" handed to a skill that rewrites is the expensive mistake, and `code-review`'s Standards axis uses the same vocabulary of naming, duplication, and smells. `--collisions` puts the pair at 0.132; read that as a result, like `draft-plan <-> slice`, since much of it is the description's own exclusions naming the review boundary. On Claude it also competes with the built-in `/simplify`, whose lenses it folds in and which loads in every run because the runner uses the default config dir. The runner scores only the skill under test, so a miss cannot tell the built-in winning from nothing firing; read that query's stream in `artifacts/trigger-evals/` to tell. The "duplicated helpers and wasted queries" positive is the one phrased the way a `/simplify` request reads. Only the inline-ternary positive carries its own code; the rest name files the empty eval project lacks, so read a miss on those as weak evidence. Standalone for the reason `cold-read` gives: `code-review.json` is already a shared pool with `find-bugs`. The negatives come from `code-review`, `find-bugs`, `codebase-design`, `explain`, `tdd`, and `review-response`, plus a formatter run and a feature request no skill owns. No positive is planted back in their sets |
| `agents-md` | Competes with `agent-rules`, which claims "split an oversized CLAUDE.md into rules": that request names the rule as the artifact, so it is `agent-rules`' and a negative here, while "trim this AGENTS.md" names the instruction file and is this skill's. `--collisions` ranks `schema-reference` closer still (0.138): both restructure a drifted Markdown document and decide what moves out of it, so a schema-doc cleanup is planted as a negative. Standalone for the reason `cold-read` gives: `agent-rules.json` is already a shared pool with `agent-skills`. The negatives come from `agent-rules`, `agent-skills`, `schema-reference`, `domain-modeling`, `lore`, and `codex-config`, plus two human-facing docs no skill owns (`README.md`, `CONTRIBUTING.md`). No positive is planted back in their sets |
| `security-model` | Shares its vocabulary (threat model, vulnerability, trust boundary) with `find-bugs`, and the deliverable is what separates them: `find-bugs` hunts code for defects, this skill writes down what counts as one. Stealing a hunt costs the user the audit they asked for. Two `find-bugs` positives are negatives here, and two of this set's positives are negatives in `find-bugs.json`. The other negatives come from `code-review`, `agent-safety`, `domain-modeling`, `github-actions`, `grilling`, and `root-cause`, plus the `SECURITY.md` disclosure policy, which no skill owns |
| `translate-locales` | A wrong trigger is expensive: it edits every locale file and fans out one worker per language. The near misses share its vocabulary without asking for a translation: moving a hardcoded string into `t()`, translating a prose document, explaining fallback behavior, setting up an i18n library, rewording an English source string, and repairing a locale file that won't parse. Each is planted as a negative, alongside `code-review`, `git-commit`, and an unrelated "convert" request. Standalone: no neighbor's set carries a positive for it. Two `team-message` positives are planted here as negatives, because "translate" and "Japanese" are all that a colleague's reply and a locale file have in common |
| `root-cause` | Sits between `tdd` and `find-bugs`, and the boundary with each is which deliverable the request wants: a known cause to fix test-first is `tdd`'s, an unreported defect hunted in a diff is `find-bugs`', and an unexplained failure — including "fix this" when nobody knows the cause — is this skill's, which then hands its reproduction to `tdd`. That last query is planted as a negative in `tdd.json` too, the one place the split is asserted from both sides. The flaky-spec positive is identical to a `find-bugs.json` negative; the Sentry positive is a variant of one, so `find-bugs` does not assert it back. The lore query that names a root cause analysis is the strongest lexical collision, since it carries this skill's name, and is a negative here. The other negatives come from `code-review`, `explain`, `simplify-code`, `fan-out` (several unrelated failures dispatched in parallel), `codebase-design`, and writing a benchmark suite, which `rules/performance-testing.md` governs. Most positives name endpoints and specs the empty eval project lacks, so read a miss on those as weak evidence, as for `simplify-code`. Standalone for the reason `cold-read` gives: `find-bugs.json` is already a shared pool with `code-review` |
| `rubber-duck` | Talks about the same things as three neighbors and differs only in who leads: `grilling` drives the interview, `explain` hands over an account of the code, `code-review` hands down a verdict, and this skill follows while the user reasons. The expensive mistake runs both ways. Stealing "is this safe to merge?" withholds the verdict the user asked for, and losing "let me think out loud" to `explain` or `code-review` installs the agent's conclusions before the user has formed theirs. Positives say "rubber duck", "think out loud", "sounding board", or "talk this through" without asking for an answer; negatives are each neighbor's plainest request, plus `root-cause`, `find-bugs`, `tdd`, `pull-request`, and `slice`. Standalone for the reason `cold-read` gives: `grilling.json` is already a shared pool with `review-response` |
| `team-message` | Shares "translate" and "Japanese" with `translate-locales`, where the wrong pick is expensive: that skill edits every locale file when the user wanted one Slack reply. Two of its positives are therefore negatives in `translate-locales.json`, and two locale-file requests are negatives here. The other negatives are the drafting neighbors that can fire on their own (`pull-request`, `review-response`, `git-commit`, `draft-prd`), `domain-modeling` and `explain` on product vocabulary, a README translation no skill owns, and a request to build a Slack integration, which names Slack without asking for a message. `standup`, `triage`, and `sharpen-prose` are its nearest neighbors by purpose, but all three carry `disable-model-invocation`, so a query against them would measure nothing |

The five pairs share a single query pool, labeled independently per skill, so
a query establishes which of the two should win rather than testing each in
isolation. `check-payload` fails if any shared query is labeled should-trigger
in both — that would make the pair unfalsifiable.

`draft-plan` is the one set built the other way, and the asymmetry is
deliberate. A full pool across three neighbors would put slice's eleven
epic-cutting positives, draft-spec's ten write-it-up positives and fan-out's
six parallelism positives in every file, and most of them share no vocabulary
at all with "write the implementation plan" — quadruple the run cost to assert
something nobody doubts. So only the direction that can actually fail is
exhaustive: **every `draft-plan` positive appears as a negative in `fan-out`,
`slice` and `draft-spec`**, because a neighbor swallowing a cold-handoff
request is the failure this skill introduced. Coming back the other way,
`draft-plan` carries only the neighbor queries whose phrasing is genuinely
contested. Read a clean run as "the neighbors don't steal it", not as "the
boundary is mapped in every direction".

`draft-spec` is the neighbor worth explaining, because it is the one directly
upstream — an approved spec is what `draft-plan` reads. The two therefore share
the audience ("someone who can't ask you") and differ only in the artifact, so
the contested queries are the ones naming that audience without naming the
artifact.

Skills with no set here are either vendored (no in-repo fix for a bad result) or
on `check-payload`'s `evals_exempt` list — deliberately uncovered because they
have low overlap and are cheap to recover from. See "Trigger-eval coverage" in
`AGENTS.md`.

A third group cannot have one at all: `check-payload` *fails* on a set named for
a skill carrying `disable-model-invocation` — `brainstorming`, `feature-dev`,
`standup`, `triage`. Note what that does and doesn't mean. The key is Claude-only,
so those four do trigger on Codex and Cursor and could misfire there; what makes
the set impossible is the runner, which drives `claude -p` and therefore can only
ever measure the client that refuses them. Their guard is the skill body, not a
query set here — and if the other clients ever need measuring, the missing piece
is a second runner, not a file in this directory.

These are fixtures, so they are tracked. What they measure is not: a trigger
rate depends on the model answering, which means credentials, network egress,
and tokens. That is why this tier is deliberately outside CI and outside the
agent sandbox — see [`docs/verification.md`](../../docs/verification.md).

## Measure first

The runner scores a description as it stands, which answers "does this fire on
the right requests?" without rewriting anything. Each query runs 3× for a stable
rate.

It measures each skill *where it is already installed*. `skills/` is
`~/.claude/skills` — mac symlinks it — so the shipped description is live and
its adjacent siblings load and compete exactly as they do in real use. That is
what makes the shared query pools above mean anything: a pool proves which of
the pair wins only if both are loaded to compete for it.

## The runner

`sh scripts/run-trigger-evals` is the way in. Its preflight covers everything
that would otherwise waste a run — `python3` 3.10+ (an asdf shim with no version
selected satisfies `command -v` and then dies), `jq`, the CLI, and one cheap
live call, because `loggedIn: true` only proves a credential parsed and a
revoked grant 401s every query while reading as 0% triggers. Results land in the
git-ignored `artifacts/trigger-evals/`:

```sh
sh scripts/run-trigger-evals            # every set
sh scripts/run-trigger-evals slice      # just one
sh scripts/run-trigger-evals --changed  # only sets whose last result is out of date
sh scripts/run-trigger-evals --list     # what --changed would run, and why
```

`--changed` is the one to run after editing a description or a query set.
`--list` runs nothing and needs no login, so it works in an agent's sandbox too.
Names narrow either one: `--changed slice explain`.

A saved result stops counting when:

- the skill's description or the set's queries or labels have changed since; an
  edit to the skill's body doesn't matter, because it has no part in triggering
- any of its calls failed or timed out
- nothing in it fired, not even on the queries that should: either the description
  never works or the skill never loaded, and the result can't say which
- it came from another model, or from fewer runs per query, than this run asks
  for, so a cheap `EVAL_MODEL=haiku` pass never stands in for the real one
- it predates these checks, or was never made

A result that still stands is never replaced by one that doesn't. A haiku pass
over a measured set, or a rerun that loses its connection, goes to
`<skill>.other.json` instead.

Results are per checkout, so on a new machine every set is due. Each set is saved
as it finishes: stop a long `--changed` run with Ctrl-C, and the next one picks up
at the set it was on. A sibling's rewrite doesn't make a set due. Where two skills
share a query pool, the sibling's own set carries the same queries, and a steal
shows up there.

`RUNS_PER_QUERY` (default 3), `EVAL_MODEL` (default `sonnet`), and
`QUERY_TIMEOUT` (default 120s per query) override the defaults. A run in which
any call failed exits non-zero.

**Through another command.** `EVAL_CLAUDE` names an alias, function, or script
from your own shell that ends up running `claude`, such as one that points it at
a gateway or a second account:

```sh
EVAL_CLAUDE=my-gateway sh scripts/run-trigger-evals --changed slice
```

It takes a name only; to add arguments, make them part of the alias. The command
has to be defined for an interactive `bash` or `zsh` (`~/.bashrc` or
`~/.zshrc`), and has to call `claude` by name: one that uses a full path, or
resets `PATH` first, starts Claude itself instead of the evals. Only its first
call to `claude` counts. The command is resolved once per run, so an alias that
asks a password manager for a key asks once and not once per call. The run
prints which model answered, because `sonnet` can be a different model there.
For the same reason its results are kept apart, in
`artifacts/trigger-evals/<command>/`, and `--changed` and `--list` compare
against those. Compare two descriptions only on results from the same command.

The runner refuses a skill whose description differs from the installed one, as
it does from a worktree: the result would be filed under text that never ran.

## Driving the engine by hand

`scripts/lib/run_eval_local.py` takes a set and a skill directly. It is
stdlib-only and builds a disposable temp project per query, so there is no
project-root rule to satisfy and nothing to put on `PYTHONPATH`:

```sh
python3 scripts/lib/run_eval_local.py \
  --eval-set spec/trigger-evals/slice.json \
  --skill-path skills/slice \
  --model sonnet --verbose
```

**Do not reach for `CLAUDE_CONFIG_DIR` to keep your installed skills out of a
run.** Credential discovery is scoped to the config dir: `claude -p` under a
fresh one exits `Not logged in · Please run /login` even with a valid keychain
grant, so every query fails. Seeding the throwaway dir with the account state
from `~/.claude.json` does not fix it; only copying the live OAuth token into
every temp dir would, which is not worth doing. The engine's `run_single_query`
docstring carries the longer version.

**Testing a description you have not shipped.** `--description` overrides the
text and installs a temporary probe skill carrying it, so a candidate is
measured against the incumbent rather than in place of it:

```sh
python3 scripts/lib/run_eval_local.py \
  --eval-set spec/trigger-evals/slice.json \
  --skill-path skills/slice \
  --description "$(cat candidate.txt)" --verbose
```

Each artifact records which way it ran, as `mechanism`: `installed-skill` for
the shipped text, `probe-skill` for an override.

**Budget.** Default is 3 runs per query at 10 workers, so a 20-query set is 60
`claude -p` invocations and the whole suite is 60 × the number of sets — on
`sonnet`. Run one set first and confirm the numbers look sane before spending
the rest. `EVAL_MODEL=haiku` is a cheaper smoke pass, but do not read a
description failure off it: haiku answers a fair share of these queries directly
instead of reaching for a skill, and scores them as misses that `sonnet` passes.

## Optimize only what scores badly

There is no automated rewrite loop here. `skill-creator`'s `run_loop.py`
proposed and tested replacement descriptions, but it drives the same command-file
evaluator `run_eval.py` used — so it would optimize against a measurement that
reports nothing, and confidently rewrite a shipped file on the strength of it.

Rewrite by hand and measure the candidate with `--description` above, leaving
the shipped text in place until a candidate beats it. A description that already
scores well earns no rewrite.

## The cheap screen, for comparison

`sh scripts/check-payload --collisions` reports term overlap between model-invocable
descriptions with no model involved. It answers a narrower question — which
descriptions compete for the same words — and cannot predict a trigger. Useful
before a run to spot a pair worth adding queries for.

## Read a miss and a steal differently

The runner gives `claude -p` one turn in an empty temp project with `Bash`,
`Edit`, `Write` and `Task` disallowed. A query that presupposes an artifact —
"the deposit-refund spec is approved", "review this branch", "read
docs/specs/waitlist.md" — has nothing to find, so the model asks a clarifying
question instead of reaching for a skill. The resulting miss is a property of
the environment and says nothing about the description.

This is not a rare edge. Across the sets in `artifacts/trigger-evals/`, twelve
of eighteen fire zero times on their own positives, `git-commit` and
`pull-request` among them — and what does fire is dominated by self-contained
queries, the ones asking to author something out of the query text alone.

So weigh the two directions differently:

- **A miss is weak evidence.** Before believing one, check whether the query
  could have been answered at all in an empty directory. Discount it if not.
- **A steal is strong evidence.** A skill firing on a query labeled
  should-not-trigger means a `Skill` call was actually observed; nothing
  environmental manufactures that. Rank findings by the false positives.

A wall of false negatives is a reason to re-read the queries, not to rewrite a
description. Reach for `--description` and a self-contained rephrasing before
concluding the shipped text is at fault.

## Queries worth a second look before trusting a score

These are deliberately contested. If the eval disagrees with the label, the
label may be what's wrong:

- **draft-spec**, "we haven't decided between webhooks and polling yet but write
  the spec anyway" — labeled should-not-trigger, because the description
  requires an already-settled decision. Genuinely contested, and more so since
  the body gained an explicit readiness test: loading the skill on this query
  produces the *right* answer — name what's still open, draft only if asked, and
  label every invented assumption. Flip the label if you'd rather it fire and
  push back than stay out of the way.
- **slice**, "app/models/reservation.rb is 800 lines, split it into modules" —
  labeled should-not-trigger. Shares "split" with the description but belongs
  to `codebase-design`. The negative most likely to fail.
- **explain**, "explain this stacktrace" — labeled should-not-trigger.
  Debugging, not code explanation, but it leads with the skill's own verb.
- **domain-modeling**, "is a 'table' the physical table or the seating
  assignment? our model treats it as both" — labeled should-trigger for
  `domain-modeling` and not for `codebase-design`. Genuinely contested: one
  fuzzy term hiding two concepts is a modeling problem, but "treats it as both"
  is also a seam in the wrong place. Whichever fires, the other is one handoff
  away — flip the pair if the eval disagrees.
- **codebase-design**, "app/models/reservation.rb is 800 lines, split it into
  smaller modules" — should-trigger here and should-not for `slice`, which is
  the same query that set already carries as its most likely failing negative.
- **grilling**, "help me think through what we should build for group bookings —
  i don't have an approach yet" — labeled should-not-trigger, and the negative
  most likely to fail in that set. The description now says "find what a plan is
  missing", and this query is the case it must repel: there is no plan yet, so
  the subject of the interview doesn't exist. It belongs to `brainstorming`,
  which carries `disable-model-invocation` and therefore cannot win it — nothing
  firing is the correct outcome, which is why the pair is `review-response` and
  not `brainstorming`.
- **tdd**, the two untested-code queries — "that class has no specs at all,
  change it safely" and "pin what DepositCalculator does today" are labeled
  should-trigger, while "backfill specs … i'm not changing its behavior" stays
  should-not. The three are deliberately adjacent: all describe code with no
  coverage, and only the intent to *change* behavior separates them. That is the
  boundary the description has to hold, and the pair exists because `tdd` gained
  an explicit characterization path — pin today's behavior, then drive the
  change red-green-refactor. If the negative starts firing, the description is
  claiming coverage work it doesn't do.
- **tdd**, "rename apply_policy to apply_fee_policy everywhere and keep the specs
  passing" — labeled should-not-trigger. A pure rename has no red available, so
  there is nothing for the cycle to drive; `domain-modeling` used to route
  renames here and no longer does, for that reason. `tdd` still carries a
  Troubleshooting row for the case, which handles the arrival without claiming
  the trigger.
- **grilling** / **review-response**, the five reviewer-feedback queries —
  labeled should-trigger for `review-response` and not for `grilling`.
  Genuinely contested: `grilling`'s body explicitly says to grill feedback from
  a demo or a reviewer before iterating on it, so the skill claims the territory
  even though its description scopes to plans and decisions. The intended line
  is the artifact — feedback on a *plan* is `grilling`, comments on *code in
  review* are `review-response`. If the eval disagrees, the fix is in the
  descriptions, not the labels.
- **agent-skills** / **agent-rules**, "should the rails conventions be a skill
  or a rule?" — labeled should-trigger for `agent-rules` and not for
  `agent-skills`. Genuinely contested: both bodies carry a routing table for
  this exact question, written from opposite sides. The label follows the
  descriptions, where only `agent-rules` claims the decision. Whichever fires,
  the answer is the same, so this is the pair's cheapest failure — read it as a
  tiebreak, not as evidence a description is wrong.
- **simplify-code**, "the reviewer left a pile of naming and duplication
  comments on my PR — go through them and deal with each one" — labeled
  should-not-trigger, and the sharpest negative in the set. It names exactly the
  findings `simplify-code` applies, but comments a reviewer left on a PR are
  `review-response`'s: each one is checked against the code before anything is
  implemented, and some are pushed back on instead of edited. Its counterpart
  positive, "you just reviewed my branch — go ahead and apply the duplication
  and naming findings", differs only in whose review it is. If both fire, the
  description is reading "duplication" rather than the source of the findings.
- **draft-plan**, "write an implementation plan for the refund feature" —
  labeled should-trigger, and the positive most likely to fail. It carries the
  skill's own words and none of its gate: no spec is named, and nothing says the
  implementer is cold. The label is deliberate — the skill's *Does this need a
  plan?* check is designed to fire on exactly this and answer "the spec already
  covers this, build from it", which is a better outcome than staying silent.
  Flip it only if you'd rather nothing fired than have the skill push back.
- **draft-plan**, "implement the deposit-refund slice, i'm right here and we're
  building it now" — labeled should-not-trigger, and the negative that matters
  most. It is the whole boundary in one query: a plan is only worth its
  staleness when the implementer can't come back and ask. If this fires, the
  description is claiming planning work in general rather than cold handoff.
- **draft-plan**, "the slice i'm building turned out to be two things. i'll
  ship the smaller half — redo the rest of the plan around that" — a `slice`
  positive carried here as a negative, and the sharpest of them: it says
  "slice" and "plan" in one breath, and what it asks for is a re-cut, not a
  document. If `draft-plan` fires on this, the description is reading the noun
  rather than the request.
- **draft-plan**, "write the task-by-task plan for the availability-caching
  slice, with the interfaces each task produces" and "i want to dispatch four
  agents on this slice but they keep picking different names for the same
  method. write the task briefs first" — the two that `slice` actually stole on
  the first run, and the only draft-plan positives self-contained enough to be
  testable at all. Both name a slice that is already cut and ask for the plan
  inside it; `slice` won on the noun. Naming the artifact in `slice`'s exclusion
  — it had covered *building* a defined slice and said nothing about *planning*
  one — freed the first. The second survived, because the exclusion says
  "implementation plan" and the query says "task briefs": same artifact under a
  name neither description claims. Having draft-plan claim it was tried and
  **backed out** — it cost a steal on the "redo the rest of the plan" negative
  below, which is the more expensive one to lose. One steal in eighteen
  negatives, on a query saying "slice" twice, is inside what a description can
  reasonably lose. Keep the pair as a matched set: one tests whether the
  exclusion holds, the other whether it holds under a synonym, and the second is
  expected to fail until something cheaper than a description rewrite fixes it.
- **draft-plan**, "can you formalize what we agreed above into something an
  agent could implement without coming back to ask me questions" — a
  `draft-spec` positive carried here as a negative, and the one query that uses
  `draft-plan`'s own justification against it. The cold implementer is stated
  outright; what's missing is the spec. "What we agreed above" is a thread, not
  an approved document, so the artifact owed is a spec. If `draft-plan` fires,
  it is matching on the audience alone.
- **draft-plan**, "i'm about halfway through implementing the fee change and
  i've lost track of what's left. write it down for me" — a `draft-spec`
  negative that reads like `draft-plan`'s cold-handoff positive with the cold
  part removed. Same verb, warm context, no handoff: the asker is the
  implementer. Neither skill owns this.
- **draft-plan**, "poke holes in this plan before i commit to it" — labeled
  should-not-trigger. The word "plan" belongs to `grilling` here: it means a
  proposed course of action to argue with, not an implementation plan to author.
  `grilling`'s exclusion list now says so from its side too.
- **agent-skills** / **agent-rules**, "codex keeps prompting me for every git
  command. fix the execpolicy rules" — labeled should-not-trigger for both. It
  is the word "rules" doing all the work: Codex `.rules` files are command
  execpolicy, an unrelated artifact that `codex-config` owns. The negative most
  likely to fail in the `agent-rules` set.
- **rspec** / **tdd**, the "write specs for the deposit-refund service" family —
  the boundary is *order* versus *shape*. A request that says test-first,
  failing-spec-first, or red-green is `tdd`; one asking what kind of spec, how to
  structure it, or how to test a service object is `rspec`. A bare "write specs
  for X" firing `tdd` is the expected default — `rspec` wins only when the ask is
  about type or structure, which is why `rspec.json`'s negatives are `tdd`'s
  own test-first phrasings.
- **code-review**, "review the rules directory before i commit it — a couple of
  these globs look way too broad" — labeled should-not-trigger, and
  should-trigger in `agent-rules.json`. `code-review`'s description claims
  "before I commit" and changes to rules, so the phrasing pulls toward it twice.
  The label rests on what is asked for: a judgment on the globs of one
  artifact, with no merge verdict.
  Flip it if you would rather a pre-commit review of rules land on the gate,
  which applies `agent-rules`' checklist anyway.

## One hypothesis these sets exist to settle

The exclusion clauses in `slice` and `explain` ("Not for building a slice once
it is defined", "never whether it's good — no review, no edits") import the
vocabulary of what they exclude, so each description now lexically resembles
the queries it means to repel — `slice`'s "build the first slice … tests first"
negative scores double any other. A model probably reads "not for X" as
exclusion rather than as a keyword, but that is a guess. Don't rewrite these
descriptions on lexical evidence alone; run the eval.
