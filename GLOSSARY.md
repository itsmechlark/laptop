# Laptop

Provisions a macOS machine, and ships the maintainer's AI-agent configuration to
every machine that has run it.

This is the project's glossary. The root context map at `.agents/CONTEXT.md`
is a different file — see **Root context map** below.

## Language

### What ships, and what installs it

**Payload**:
The agent configuration this repo ships to a machine — everything the
provisioner links into `~/.agents`, `~/.claude`, `~/.codex`, and `~/.cursor`.
_Avoid_: cargo

**Published payload**:
The part of the payload `check-payload` takes as its subject: `skills/`,
`rules/`, `agents/`, and the client configs. Narrower than the payload, because a
project-only skill is reachable from neither.

**Global standards**:
`.agents/AGENTS.md` — the maintainer's engineering standards, shipped to every
project on the machine as `~/.claude/CLAUDE.md`. Not this repo's own
`AGENTS.md`, which instructs work *on* the repo and ships nowhere.

**Provisioner**:
`mac` — the POSIX `sh` script that installs packages and runtimes and creates
the symlinks. Idempotent by contract: re-running it is a no-op.

**Client**:
One of the AI coding front-ends this repo configures — Claude Code, Codex,
Cursor. Each owns a dotdir under `$HOME` and expresses the shared policy in its
own schema.

**Parity**:
The invariant that a change to one client's permission, sandbox, hook, env, or
network/filesystem policy is mirrored into every other client's config in the
same commit. Security parity, not identical behavior: the three approval models
differ by design.

### Skills and rules

**Skill**:
A directory under `skills/` with a `SKILL.md`, loaded when invoked — by the
user, or by the model when the description matches.

**Rule**:
A file `rules/<lang>.md` that loads on its own when an open path matches one of
its frontmatter globs. Never invoked.
_Avoid_: skill

**Vendored skill**:
A third-party skill whose body lives in `.agents/skills/<name>/`, is recorded in
`skills-lock.json` with its source and content hash, and reaches `skills/<name>`
by symlink. Not hand-editable: an edit desynchronizes the hash.

**First-party skill**:
A skill authored in this repo, its directory sitting directly under `skills/`
rather than reaching it by symlink. Says who wrote it, not whether it ships — a
project-only skill is first-party too.

**Derived skill**:
A first-party skill authored from outside material, its sources listed in
`skills-provenance.json` and mirrored in the skill's own `## Attribution`. A
subset of first-party, not an alternative to it.

**Derived rule**:
The same for a rule, recorded in `rules-provenance.json` and mirrored in the
rule's own `## Attribution`. There is no vendored tier for rules, so a rule is
either derived or written from scratch — never a verbatim copy under a lock
file.

**Relationship**:
How a derived skill or rule tracks one of its sources in its provenance record:
`adapted` (forked then diverged, pinned to a `ref`, updated by 3-way reconcile),
`spec` (conforms to an external spec, watch its version), or `inspired-by`
(ideas and terminology only, never synced). One per source, not one per subject.

**Project-only skill**:
A skill that maintains this repo and is deliberately not linked from `skills/`,
so it never ships. Its body sits in `.agents/skills/<name>/` where a vendored
body sits; the missing link is the whole difference.

**Local overlay**:
Machine-local, git-ignored skills and rules stored in `.agents/local/skills/`
and `.agents/local/rules/` and linked into `skills/` and `rules/` by `mac`.
Their content never reaches the repo or CI. Individual linked names are excluded
via `.git/info/exclude`; the store root is excluded via `.gitignore`.
_See_: [ADR 0023](docs/adr/0023-local-overlay-for-internal-skills-and-rules.md)

**Handoff**:
One skill naming another to route work it shouldn't do itself, written
`` `X` skill `` or `` skill `X` ``. Not the file `agent-handoff` writes — that
is a **handoff file**, and the two senses share nothing but the word.

**Item number**:
A letter and a whole number that the planning skills put on an item so another
document can cite it: `S` slice, `P` PRD requirement, `D` decision, `Q` open
question, `U` user story, `C` discovery check, `T` plan task. Written bare where
it can mean only one thing, otherwise qualified as `<type>/<name>#S2`. Fixed
once its document is accepted, never reused, and never part of a file name. Not
an ADR number. A list filed under an older letter keeps it.
_Avoid_: decision ID, task N

**Subagent**:
A role definition under `agents/` that wraps one or more skills for work done in
a fresh context. Never interviews the user; it returns questions instead. The
only approved action it takes is a commit its caller's brief authorizes.
_Avoid_: agent (alone — it also means the client, and `.agents/`)

**Flagged skill**:
A skill carrying `disable-model-invocation: true`; the complement is
model-invocable. The key is Claude-only — Codex and Cursor ignore it, so a
flagged skill still auto-fires there.
_Avoid_: user-invoked skill

### Verification

**Fixture**:
A file under `spec/` that `check-payload` reads rather than derives. Most carry
deliberate violations, and there the violation is the assertion: a detection
count that changes fails the run.

**Trigger eval**:
A query set at `spec/trigger-evals/<skill>.json` measuring whether a skill's
description fires on the queries it should and stays quiet on the rest. Run from
a terminal, never in CI. Measures the skill as installed
([ADR 0011](docs/adr/0011-trigger-evals-measure-installed-skills.md)).

**Probe skill**:
A throwaway skill carrying a candidate description, written into a temp project
so an unshipped rewrite can be measured against the incumbent. Only
`--description` creates one; each artifact records which way it ran under
`mechanism`, as `probe-skill` or `installed-skill`.
_Avoid_: temp skill.

**Exempt**:
Named on `evals_exempt` or `parity_exempt` in `check-payload` — deliberately
uncovered, not overlooked. A skill leaves `evals_exempt` the first time it
misfires; a `parity_exempt` subject keeps its recorded reason rather than being
dropped.

### Machine-local state

**Root context map**:
`.agents/CONTEXT.md` — a git-ignored, machine-local map of the laptop and its
repos, reached by the `CONTEXT.md` links in `~/.agents` and each enabled client. Not a glossary: no domain term
belongs in it, and no machine path belongs here.

**Journal**:
`~/.agents/standup/` — one dated Markdown file per `standup` update, so the next
run can see what was promised. Pruned to 14 days. It sits outside every checkout,
which is what keeps client-facing status out of a published history; the repo's
`.agents/standup` ignore rule survives only as a guard against accidental
creation ([ADR 0008](docs/adr/0008-provision-agent-state-as-real-directories.md)).

**Cross-repo rejection**:
A declined request belonging to no single codebase — a standing policy that
would otherwise be re-argued in every repo. Kept in `~/.agents/out-of-scope/` and
never pruned. A rejection grounded in one codebase goes in that repository's own
`.out-of-scope/` instead.

**Roadmap document**:
A repository's own page for one product capability, carrying a frontmatter
`name` that slice lists and PRDs point at with `part-of: roadmap/<name>`. It is
the top of the artifact chain where one exists. `explain` reads it, and no skill
here writes one
([a roadmap document tops the chain](docs/adr/20261226193420-a-roadmap-document-tops-the-artifact-chain.md)).
_Avoid_: PRD, epic

**Handoff file**:
The dated record of where a session stopped and what the next one should pick
up, written by `agent-handoff` to `docs/handoffs/` or to the `handoffs` global
root. Superseded rather than overwritten, so the chain survives a previous
agent having been wrong
([ADR 0016](docs/adr/0016-handoffs-are-a-dated-artifact.md)).

**Trace**:
The dated record of what one scenario did on one development run, every step
marked `ran`, `read`, or `stubbed`, written by `trace` to `docs/traces/` or to
the `traces` global root. A re-run supersedes the earlier trace rather than
overwriting it, so two runs can be compared
([traces fall back to a global root](docs/adr/20261215182109-traces-fall-back-to-a-global-root.md)).

**Published**:
Of an authored file: present on the default branch of the repository its pull
requests merge into. The status recorded there is the one that counts, and some
statuses freeze the file from then on. A file under `~/.agents/` counts as
published once its status is set
([documents freeze when finished work rests on them](docs/adr/20261230170628-documents-freeze-when-finished-work-rests-on-them.md)).

**Frozen**:
Of an authored file, or one slice in a list: closed to every edit except its
status and the link to its replacement. New work goes in a new file or a new
slice.
_Avoid_: locked, archived

**Opt-in directory**:
The repository directory an authored artifact needs — `lore/`, `docs/specs/`,
`docs/adr/`, `docs/traces/`, `.out-of-scope/`. Its existence is the
repository's consent to hold that artifact; a skill never creates one unasked,
and writes to the matching global root under `~/.agents/` instead. Creating it on the user's say-so is a
different act, and a fine one
([ADR 0014](docs/adr/0014-fall-back-to-a-global-home-when-the-repo-has-not-opted-in.md)).

**Global root**:
The per-artifact fallback directory under `~/.agents/` — `lore`, `specs`,
`plans`, `prds`, `slices`, `adr`, `handoffs`, `traces`, and `out-of-scope` —
holding what a repository that has not opted in would otherwise have taken.
Flat and shared across projects, so each artifact records `metadata.repo`: the
repository's name, never a path. `~/.agents/standup/` sits beside them but is not one: the
journal has no repository directory to fall back from.
