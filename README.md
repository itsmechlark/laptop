Laptop
======

Laptop is a script to set up a macOS laptop for web and mobile development.

It can be run multiple times on the same machine safely.
It installs, upgrades, or skips packages
based on what is already installed on the machine.

Requirements
------------

We support:

* macOS Tahoe (26.x) on Apple Silicon and Intel
* macOS Sequoia (15.x) on Apple Silicon and Intel

Older versions may work but aren't regularly tested.
Bug reports for older versions are welcome.

Install
-------

Clone this repository to a stable location and enter it.
`mac` symlinks directories out of the checkout
(`.agents/`, `rules/`, `skills/`, `agents/`, and the client config) into your
home, so the clone has to stay put:

```sh
git clone https://github.com/itsmechlark/laptop.git
cd laptop
```

Review the script (avoid running scripts you haven't read!):

```sh
less mac
```

Execute the script:

```sh
sh mac 2>&1 | tee ~/laptop.log
```

Optionally, review the log:

```sh
less ~/laptop.log
```

That sets up everything. To leave parts out,
see [Choose what to set up](#choose-what-to-set-up).

Keep the checkout up to date with `git pull`.
Because `mac` links it rather than copying,
edits to linked rules and skills take effect immediately;
re-run `sh mac` only to pick up new packages, a newly added link,
or an edited rule (Cursor reads a generated copy that `mac` refreshes).

Optionally, [install thoughtbot/dotfiles][dotfiles].

[dotfiles]: https://github.com/thoughtbot/dotfiles#install

Choose what to set up
---------------------

`mac` sets up everything unless you tell it otherwise:

```sh
./mac --no-codex --no-cursor        # everything except these
./mac --features=claude,ruby,node   # only these, plus the core tools
./mac --features=core               # the core tools alone
./mac --list-features               # print the feature names
```

| Feature | What it covers |
| --- | --- |
| `claude` | Claude Code, its links in `~/.claude`, and `~/.mcp.json` |
| `codex` | Codex, its links in `~/.codex`, and its generated config and agents |
| `cursor` | Links in `~/.cursor`, and Cursor's generated rules and agents (`mac` does not install Cursor) |
| `ruby`, `node`, `python`, `erlang` | The latest version of each language, through asdf |
| `elixir` | Elixir, ElixirLS, and the `elixir-ls-mcp` shim; needs `erlang` |
| `databases` | Postgres and Valkey |
| `jira` | Atlassian CLI |
| `1password` | 1Password CLI |
| `gpg` | GPG Suite |

Everything else under [What it sets up](#what-it-sets-up) is always installed,
as are the shared agent files in `~/.agents`.
The exceptions are Bundler, which comes with `ruby`, and npm, which comes with Node.

To keep your choice for every run, put the same flags in `~/.laptop.conf`,
one per line:

```
# work laptop
--no-codex
--no-cursor
```

A feature flag on the command line replaces that file for the run,
so `./mac --features=all` sets up everything once.
Prefer `--no-<feature>` in the file:
a saved `--features=` list won't pick up features added to `mac` later.

Skipping a feature never uninstalls it.
A client you skip after an earlier run keeps its links,
but its generated files stop being refreshed;
`mac` warns when it skips a client that is already on the machine,
because those files carry its sandbox and permission policy.
Skipping `node` leaves out asdf's Node only:
Homebrew still installs its own, which CSpell and Agent Browser depend on.
Skipping `elixir` while keeping `claude`, `codex`, or `cursor` leaves the `elixir-ls`
MCP server in that client's configuration, where it cannot start.

Debugging
---------

Your last Laptop run will be saved to `~/laptop.log`.
Read through it to see if you can debug the issue yourself.
Keep the lines where the script failed — they're the useful part.

What it sets up
---------------

macOS tools:

* [Homebrew] for managing operating system libraries.
* [GPG Suite] for signing commits and encrypting files

[Homebrew]: http://brew.sh/
[GPG Suite]: https://gpgtools.org/

Unix tools:

* [fzf][] for better command history searching
* [Universal Ctags] for indexing files for vim tab completion
* [Git] for version control
* [OpenSSL] for Transport Layer Security (TLS)
* [RCM] for managing company and personal dotfiles
* [reattach-to-user-namespace] for using the macOS clipboard from inside tmux
* [The Silver Searcher] for finding things in files
* [Tmux] for saving project state and switching between projects
* [Vim] for editing text
* [Watchman] for watching for filesystem events
* [Zsh] as your shell

[fzf]: https://github.com/junegunn/fzf
[Universal Ctags]: https://ctags.io/
[Git]: https://git-scm.com/
[OpenSSL]: https://www.openssl.org/
[RCM]: https://github.com/thoughtbot/rcm
[reattach-to-user-namespace]: https://github.com/ChrisJohnsen/tmux-MacOSX-pasteboard
[The Silver Searcher]: https://github.com/ggreer/the_silver_searcher
[Tmux]: http://tmux.github.io/
[Vim]: https://www.vim.org/
[Watchman]: https://facebook.github.io/watchman/
[Zsh]: http://www.zsh.org/

GitHub tools:

* [GitHub CLI] for interacting with the GitHub API

[GitHub CLI]: https://cli.github.com/

Development tools:

* [Atlassian CLI] (`acli`) for driving Jira from the terminal and agent workflows
* [actionlint] for validating GitHub Actions workflow files
* [Agent Browser] for browser automation from agent workflows
* [CSpell] for spell-checking code and prose
* [ElixirLS] for Elixir language-server support in editors.
  Its built-in MCP server is bridged to Claude Code via `.mcp.json`.
  Enable it in your editor with `elixirLS.mcpEnabled: true`
  and optionally set `elixirLS.mcpPort` to a fixed port
  (the default is `3789 + hash(workspace_path)`).
  The bridge connects to that TCP port — it does not start ElixirLS itself
* [Gitleaks] for catching secrets in a diff before they are committed
* [ripgrep] for fast recursive search, and as the runtime backend `srt` needs
* [Trivy] for scanning dependencies and images for vulnerabilities
* [1Password CLI] for reading secrets without pasting them
* [Claude Code] and [Codex] for agentic coding

[Atlassian CLI]: https://developer.atlassian.com/cloud/acli/
[actionlint]: https://github.com/rhysd/actionlint
[Agent Browser]: https://agent-browser.dev
[CSpell]: https://cspell.org
[ElixirLS]: https://github.com/elixir-lsp/elixir-ls
[Gitleaks]: https://gitleaks.io/
[ripgrep]: https://github.com/BurntSushi/ripgrep
[Trivy]: https://trivy.dev/
[1Password CLI]: https://developer.1password.com/docs/cli/
[Claude Code]: https://claude.com/product/claude-code
[Codex]: https://developers.openai.com/codex/cli/

Image tools:

* [ImageMagick] for cropping and resizing images

PDF tools:

* [Poppler] for rendering and extracting text from PDFs

[Poppler]: https://poppler.freedesktop.org/

Programming languages, package managers, and configuration:

* [asdf-vm] for managing programming language versions
* [Bundler] for managing Ruby libraries
* [Coreutils] for the GNU versions of core Unix utilities
* [Erlang] and [Elixir] for building concurrent, fault-tolerant applications
* [libyaml] for parsing YAML, needed to build Ruby
* [Node.js] and [npm], for running apps and installing JavaScript packages
* [Python] for scripting and data work
* [Ruby] stable for writing general-purpose code
* [Yarn] for managing JavaScript packages
* [Rosetta 2] for running tools that are not supported in Apple silicon processors

[Bundler]: http://bundler.io/
[Coreutils]: https://www.gnu.org/software/coreutils/
[Elixir]: https://elixir-lang.org/
[Erlang]: https://www.erlang.org/
[libyaml]: https://pyyaml.org/wiki/LibYAML
[ImageMagick]: http://www.imagemagick.org/
[Node.js]: http://nodejs.org/
[npm]: https://www.npmjs.org/
[asdf-vm]: https://github.com/asdf-vm/asdf
[Python]: https://www.python.org/
[Ruby]: https://www.ruby-lang.org/en/
[Yarn]: https://yarnpkg.com/en/
[Rosetta 2]: https://developer.apple.com/documentation/apple-silicon/about-the-rosetta-translation-environment

Databases:

* [Postgres] for storing relational data
* [Valkey] for storing key-value data

[Postgres]: http://www.postgresql.org/
[Valkey]: https://valkey.io/

It should take less than 15 minutes to install (depends on your machine).
Erlang builds from source, which can add 30–60 minutes on the first run.

Customize in `~/.laptop.local`
------------------------------

Your `~/.laptop.local` is run at the end of the Laptop script.
Put your customizations there.
For example:

```sh
#!/bin/sh

brew bundle --file=- <<EOF
brew "Caskroom/cask/dockertoolbox"
brew "go"
brew "ngrok"
brew "watch"
EOF

default_docker_machine() {
  docker-machine ls | grep -Fq "default"
}

if ! default_docker_machine; then
  docker-machine create --driver virtualbox default
fi

default_docker_machine_running() {
  default_docker_machine | grep -Fq "Running"
}

if ! default_docker_machine_running; then
  docker-machine start default
fi

fancy_echo "Cleaning up old Homebrew formulae ..."
brew cleanup

if [ -r "$HOME/.rcrc" ]; then
  fancy_echo "Updating dotfiles ..."
  rcup
fi
```

Write your customizations such that they can be run safely more than once.
See the `mac` script for examples.

Laptop functions such as `fancy_echo` and
`gem_install_or_update`
can be used in your `~/.laptop.local`,
as can `feature_enabled`, for example `if feature_enabled ruby; then`.

This file is shell, and it adds to the setup.
To leave out something `mac` installs, use
[`~/.laptop.conf`](#choose-what-to-set-up) instead.

See the [wiki](https://github.com/thoughtbot/laptop/wiki)
for more customization examples.

Machine & fleet context (`.agents/CONTEXT.md`)
----------------------------------------------

Drop an optional `.agents/CONTEXT.md` to give every agent client a shared,
machine-local map of this laptop and the repos on it —
where each repo lives, its deployment URLs,
and the vocabulary that means the same thing across projects.
Copy the template to start:

```sh
cp .agents/references/CONTEXT-FORMAT.md .agents/CONTEXT.md
```

Fill it in, then run `mac` again.
The file is git-ignored — it holds names, paths, and URLs, never secrets —
and `mac` symlinks it into `~/.agents`, `~/.claude`, `~/.codex`, and `~/.cursor`
so all three clients read the same context.
Per-repo domain glossaries stay in each repo's own `GLOSSARY.md`;
this one stops at the repo boundary.

Internal skills and rules (`.agents/local/`)
--------------------------------------------

Skills and rules that belong to private codebases — for example component-library
docs exported from a private npm package — can live in `.agents/local/skills/`
and `.agents/local/rules/`. The directory is git-ignored; `mac` links each entry
into `skills/` and `rules/` and registers the name in `.git/info/exclude` so
git never tracks it. Every client sees the overlay through the existing
`~/.agents/skills` symlink; nothing else needs changing.

Populate the overlay from any project that depends on the package:

```sh
cd ~/Codespace/portal-frontend   # any project with @tablecheck/tablekit-*
npx tablekit-config skills install tablekit-css tablekit-react \
  --dir ~/Codespace/laptop/.agents/local/skills
sh ~/Codespace/laptop/mac
```

Refresh with `npx tablekit-config skills update --dir ...` and re-run `mac`.
`check-payload` skips overlay entries entirely — CI runs without the overlay
and is unaffected.

Why this structure rather than vendoring into `skills-lock.json` or a separate
dir: [ADR 0023].

[ADR 0023]: docs/adr/0023-local-overlay-for-internal-skills-and-rules.md

Subagents (`agents/`)
---------------------

Ten role subagents wrap the skills for work that is better done in a fresh
context: `reviewer` and `bug-hunter` read a diff they did not write,
`cold-reader` reads a document it did not draft, `implementer` builds one piece
of a change test-first and leaves combining and reviewing it to you,
`slice-builder` builds one whole agreed slice as its own pull request branch
and fixes what its own fresh reviewers find before it commits,
`simplifier` cleans up code it did not write without changing behavior,
`spec-writer` writes up an agreed design, `explainer` maps unfamiliar code,
`review-responder` drafts replies to PR feedback without posting them, and
`dependency-auditor` judges one Dependabot pull request for the
`dependency-updates` skill, which merges nothing until you confirm the batch
([ADR 0029]). Anything that asks you a question or needs your approval stays in
the main conversation.

`mac` links `agents/` to `~/.claude/agents` and renders a copy for each other
client: Markdown for Cursor (`scripts/gen-cursor-agents`, linked to
`~/.cursor/agents`) and TOML for Codex (`scripts/gen-codex-agents`, linked to
`~/.codex/agents`). Read-only is enforced differently in each client; the
details, and why there is no orchestrator agent, are in [ADR 0024]. Why
`simplifier` edits your working tree in place rather than a worktree is in
[ADR 0026]. Why `slice-builder` may start its own reviewers when no other
agent does is in [ADR 0028].

On Claude Code, `explainer`, `cold-reader`, `review-responder`, `spec-writer`,
and `dependency-auditor` run on Sonnet rather than your session's model. Cursor
keeps your session's model for all of them, and Codex only takes the lower
effort level `explainer` sets ([ADR 0025]).

[ADR 0024]: docs/adr/0024-subagents-wrap-skills-for-fresh-context-work.md
[ADR 0025]: docs/adr/0025-per-agent-models-are-claude-only.md
[ADR 0026]: docs/adr/0026-simplifier-edits-the-callers-tree.md
[ADR 0028]: docs/adr/0028-slice-builder-reviews-its-own-slice-before-committing.md
[ADR 0029]: docs/adr/0029-dependency-updates-merge-after-batch-confirmation.md

Sandbox troubleshooting (`~/.agents/references/SANDBOX.md`)
----------------------------------------------------------

`mac` symlinks `.agents/references/` into `~/.agents/references`,
so every client can read `SANDBOX.md` on demand.
It documents workarounds for commands that fail under the macOS Seatbelt
sandbox that Claude Code and Codex apply to each Bash command —
the `gh` CLI losing keychain access, the pipe trap where an
`excludedCommands` escape is cancelled the moment the command is piped,
pnpm's purge prompt, and `ps`/`pgrep` failing quietly so a wait loop exits early.
`.agents/AGENTS.md` points agents at it when a command hits the sandbox.
Cursor runs unsandboxed, so none of it applies there.

`DOCUMENT-STATUS.md` sits beside it. It defines the statuses that PRDs, slice
lists, specs, plans, ADRs, and the other files the skills write all carry, and
says when each may still be edited and when new work needs a new file.

Standup journal (`~/.agents/standup/`)
--------------------------------------

`mac` creates `~/.agents/standup/` as a real directory,
where the `standup` skill keeps one dated Markdown file per update.
It reads the most recent one before writing the next,
so it can point out work that has sat in "in progress" for three days
and dates promised last time that nobody has mentioned since.

Nothing to set up — the directory is created on the first `mac` run,
and the skill prunes entries older than 14 days.
It sits outside every checkout, and that matters:
the entries are client-facing status in plaintext,
and a repository that gets pushed is no place for them.
All three clients grant write access to that one path,
which is why the skill needs no per-client configuration.

Where skills put what they write (`~/.agents/…`)
------------------------------------------------

Nine more directories sit beside the journal —
`lore`, `specs`, `plans`, `prds`, `slices`,
`adr`, `handoffs`, `traces`, and `out-of-scope` —
created the same way, on the same first `mac` run.

They exist because most repositories are not yours.
A skill that needed somewhere to file a note
used to create `lore/` or `docs/specs/` in whatever repo was open,
which imposes one person's workflow on everyone who pulls the branch.
So the repository directory existing is the opt-in:
where it is already there, the file goes in the repo;
where it isn't, the file goes to the matching directory here
and records which repository it was about
in a `repo:` field in its frontmatter.
Specs, plans, PRDs, slice lists, and lore notes
are written there from the first draft, never to a temporary directory,
and shared by giving you that file's path rather than a copy,
and the skill asks when it can't tell which repository the work is about.
The skill names the path it actually wrote to, every time.

Cross-repo rejections (`~/.agents/out-of-scope/`)
-------------------------------------------------

The `triage` skill writes a file here when it rejects a request
for a reason that belongs to no single project —
a standing policy such as "no telemetry",
which would otherwise be argued again in every repository.
It sits beside `skills` and `standup` rather than under a skill
because `slice` and `draft-spec` read it too,
before they propose work that may already have been declined.

Rejections grounded in a particular codebase belong
in that repository's own `.out-of-scope/`, committed,
where a co-maintainer and the next reporter can read them —
when the repository has that directory.
When it doesn't, the entry lands here too,
marked `scope: project` and naming its repository,
so the reasoning survives without a directory nobody agreed to.
Triage checks both places before deciding anything is new.

Unlike the journal, nothing here is pruned:
the reasoning is meant to outlive the ticket that prompted it.

Running unsafe commands under a second sandbox (`srt`)
------------------------------------------------------

The agent's own sandbox is the primary, granular layer over the
commands the agent runs. `srt` ([sandbox-runtime]) is the second
line: the sanctioned way to run something you don't trust —
a downloaded installer, a `curl | sh`, an unaudited build script —
under real OS-level confinement rather than with the agent's own grants.

Run it by prefixing the command:

```sh
srt <cmd>          # e.g. srt npm install, srt ./configure
```

The `bin/srt` shim fetches `srt` on demand with `npx` — no global
install; `ripgrep` is required, and `mac` installs it.
Its confinement is governed by `~/.srt-settings.json`,
tracked here as `srt-settings.json` and symlinked by `mac`:
one machine-wide file read by every `srt` run in any project.

`srt` **asks for approval on every use** —
the agent cannot run it silently.
On approval it runs under srt's own sandbox,
bypassing the per-command destructive gates
(the inner command is never the command prefix),
so the prompt plus srt's confinement replace those gates.
Reads see everything but the secret floor
(`~/.ssh`, `.env`, `*.pem`, credentials, shell histories);
writes are confined to `~/Codespace`, tmp, and caches,
so the writable set — not the gate —
bounds what a wrapped `rm -rf` can reach;
egress stays on the allowlist.
The settings file is guarded read-only in every client.
Why, and the blast-radius tradeoff: [ADR 0015].

[sandbox-runtime]: https://github.com/anthropics/sandbox-runtime
[ADR 0015]: docs/adr/0015-second-line-sandbox-for-unsafe-commands.md

Scanning for vulnerabilities (Trivy)
------------------------------------

[Trivy] scans dependencies, images, and config for known vulnerabilities;
the Definition of Done runs it at closeout when a change touches
dependencies, lockfiles, or container images.

Trivy reads a `trivy.yaml` from the current directory but has no notion of a
machine-wide config. This repo adds one: `trivy.yaml` is tracked here and
symlinked by `mac` to `~/.config/trivy/trivy.yaml`, reached through the
`bin/trivy` shim (on `PATH` via `~/.bin`). A repo's own `./trivy.yaml` wins;
with none present, the shim applies the global config — the fallback Trivy will
not do itself. The defaults scan for `vuln`, `secret`, and `misconfig` at
`HIGH`/`CRITICAL`, ignoring unfixed findings.

Agents run `trivy` unsandboxed with an approval prompt on every use, like `srt`.
The agent sandbox intercepts both TLS and DNS, so Trivy cannot download its
vulnerability DB from inside an agent session. Seed the DB from a regular
terminal first (`trivy image --download-db-only`); subsequent agent-session
scans use the cached DB. Why, and the mechanism: [ADR 0019].

[ADR 0019]: docs/adr/0019-global-trivy-config-with-project-fallback.md

Contributing
------------

Thank you, [contributors]!

[contributors]: https://github.com/thoughtbot/laptop/graphs/contributors

By participating in this project,
you agree to abide by the thoughtbot [code of conduct].

[code of conduct]: https://thoughtbot.com/open-source-code-of-conduct

Edit the `mac` file.
Document in the `README.md` file.
Follow shell style guidelines by using [ShellCheck] and [ALE] or deprecated [Syntastic].
Prose and config are spell-checked with [CSpell], configured by `cspell.json`.
`mac` installs CSpell for you; ShellCheck it does not.

```sh
brew install shellcheck cspell
```

[ShellCheck]: http://www.shellcheck.net/about.html
[Syntastic]: https://github.com/scrooloose/syntastic
[ALE]: https://github.com/dense-analysis/ale


### Testing your changes

Two things need verifying, and which one depends on what you touched. Spelling
is checked across both.

**Changes to `mac`** are tested by running the script on a fresh install of
macOS. You can use the free and open source emulator [UTM].

Tip: Make a fresh virtual machine with the installation of macOS completed and
your user created and first launch complete. Then duplicate that machine to test
the script each time on a fresh install that's ready to go.

The feature flags have tests that need no VM.
They run `mac` from a temporary copy with `brew`, `asdf`, `sudo`,
and the other installers stubbed out, so nothing is installed.
They prove what each flag selects, not that the installs work:

```sh
python3 spec/mac_features_test.py -v
```

**Changes to the agent configuration** — anything under `skills/`, `rules/`,
`agents/`, or the per-client config directories — are tested by
`check-payload`. No VM required:

```sh
shellcheck mac -e SC2039
shellcheck scripts/check-payload scripts/gen-cursor-rules \
  scripts/gen-codex-agents scripts/gen-cursor-agents
sh scripts/check-payload
python3 spec/client_policy_test.py -v
python3 spec/check_locales_test.py -v
python3 spec/trigger_evals_test.py -v
```

All must exit zero before you open a pull request; CI runs them on every PR in
a job of their own. Warnings are advisory and may stand. Failures may not.
`check-payload` also renders the Cursor rules with `scripts/gen-cursor-rules`
into a temp dir and fails if a `.mdc`'s `globs:` drifts from its `rules/*.md`
`paths:`, so an edited rule that forgets the Cursor half is caught here.
It does the same for the agents, rendering Codex's TOML (and parsing it) and
Cursor's Markdown copy, and it checks each agent
definition: a preloaded skill that is missing or flagged, a body that never
names the `SKILL.md` it preloads, a read-only agent that Cursor would let write,
a field that grants capability on Claude Code alone, an `isolation` field
that would create a worktree outside `git-worktree`, or an
`experimental.cacheTtl` other than `5m` or `1h`. A skill or agent
`description` that YAML would not read as written fails too: in an unquoted
value ` #` starts a comment and drops the rest, `: ` starts a key, and an
opening backtick or bracket is an indicator, not text. So does a `$1` or any
other numbered placeholder in a `SKILL.md`, even inside a code block, because
Claude Code overwrites it with one of the invocation's words: use `$ARGUMENTS`,
or a named variable in shell. It also fails an
`autoCompactWindow` in `.claude/settings.json` that Claude Code would silently
drop.

The client policy tests require Python 3.11 or newer and `jq`. They feed
synthetic commands to the Codex and Cursor hooks without executing those
commands, checking multiline input, quoted text, and download-to-shell denials.
Claude's worktree hooks, its `Monitor` guard, its `gh` guard, and its
skills-path guard are tested the same way, except that the `WorktreeCreate`
hook runs `git` against a throwaway repository.
Run one regression with `python3 spec/client_policy_test.py
CodexPolicyTest.test_newline_does_not_hide_force_push`.

The locale-checker tests drive the `translate-locales` skill's
`scripts/check-locales` against small locale files written to a temp
directory, one case per defect it must catch or legitimate text it must pass.
They need `ruby`; set `RUBY=/usr/bin/ruby` to run them on the macOS system
Ruby (2.6), the oldest one the script supports.

The trigger-eval tests drive `scripts/run-trigger-evals` with a stand-in for the
`claude` CLI, so they need no login and spend no tokens. They prove which sets
it runs and which results it trusts, not that any description works.

A skill or rule adapted from someone else's work has to carry both halves of its
provenance: an entry in `skills-provenance.json` or `rules-provenance.json`, and
a matching `## Attribution` section last in the file, one bullet per recorded
source in the recorded order. `check-payload` fails when the two disagree, so
write them together rather than leaving one as a follow-up.

None of these can tell whether a skill's instructions are right. An AI agent
working here runs the `self-review` skill in `.agents/skills/` on its own changes
first; the steps are worth following by hand too.

**Spelling** is checked separately, across every file rather than just the
payload:

```sh
cspell lint --no-progress --dot "**/*"
```

`--dot` is what reaches the per-client config directories; leave it off and most
of the repo goes unchecked. CI runs this in the same job as `check-payload`, so
a misspelling fails the build. Spelling is US English — fix a British spelling in the
prose rather than adding it to `cspell.json`. A genuine project word belongs in
that file's `words` list; a deliberate fragment, like a truncated example,
belongs in a `cspell:ignore` comment beside the line it excuses.

`check-payload` reads its fixtures from `spec/`:

* `spec/rules-cases.txt` — which `rules/` files load for a given path,
  so a typo in a `paths:` glob fails loudly instead of silently never matching
* `spec/invocability-fixture/` and `spec/orphan-fixture/` — deliberate
  violations that prove the checks still fire, one for cross-skill handoffs and
  one for `references/` files nothing links plus links into headings that no
  longer exist. Their contents are assertions, not examples; leave them broken.
  The handoff check covers `rules/` too, and reads four kinds of broken handoff:
  invoking a user-invoke-only skill, calling an invocable one user-invoke-only,
  and naming a "skill" that is really a `rules/` file or does not exist at all.
  The anchor check is what catches a `#section` link left behind by a rename —
  the resource-link check only proves the *file* is there
* `spec/srt-shim-fixture/` — a `bin/srt` written with the bare `npx <pkg> srt`
  form (which hands `srt` to npx as an argument, so srt wraps itself) and no
  version pin, proving the shim check catches a regression to that form
* `spec/env-parity-fixture/` — client configs whose `.env` deny lists drift
  inside a single file and deny `.env.example`, proving the parity check
  compares every list on its own and keeps the templates readable
* `spec/transcript-privacy-fixture/` — client configs that each leave another
  client's session transcripts readable, proving the check that keeps them
  private to the client that wrote them
* `spec/trigger-evals/*.json` — query sets for whether a skill's description
  fires on the requests it should. These need a live model, so they are not part
  of CI — run them with `sh scripts/run-trigger-evals` (all sets) or
  `sh scripts/run-trigger-evals slice` (one), with a logged-in `claude` CLI.
  After changing a description, `sh scripts/run-trigger-evals --changed` runs
  only the sets whose last result is out of date, and `--list` shows which those
  are without running anything. Set `EVAL_CLAUDE` to run them through an alias
  of yours that starts `claude`. To
  iterate on a single query, set `EVAL_QUERY` to a substring of it —
  `EVAL_QUERY="party size" sh scripts/run-trigger-evals domain-modeling` runs
  only the matching queries and writes to `<skill>.subset.json`, leaving the
  full-set artifact intact

Adding a fixture adds an assertion, and `check-payload` validates the fixtures
themselves — an eval set with no negatives, duplicate queries, or a name that
matches no skill is a failure, because it could never catch anything.

[UTM]: https://mac.getutm.app

License
-------

Copyright © 2011-2025 thoughtbot, inc.
Copyright © 2020-2026 itsmechlark.
It is free software,
and may be redistributed under the terms specified in the [LICENSE] file.

[LICENSE]: LICENSE
