---
name: keep-session-transcripts-private-to-their-own-client
description: Why Claude Code may read its own session transcripts under ~/.claude/projects, and why that grant is never mirrored to Codex or Cursor.
metadata:
  status: accepted
  topic: client-parity
---

# Keep session transcripts private to their own client

Adds an exception to [ADR 0002](0002-one-policy-three-clients.md), which has
every filesystem policy change mirrored into all three clients.

**Context:** Each client records its sessions on disk, Claude Code under
`~/.claude/projects` and Codex under `~/.codex/sessions`. A transcript holds
whatever the session saw: source from any repository, command output, and any
secret that was printed. Claude's sandbox denied reads across the home
directory and did not reopen `~/.claude/projects`, so a sandboxed command could
not total the token usage recorded there, which is the evidence for tuning
the auto-compact window. Mirroring a read grant for that path, as ADR 0002
asks, would hand one vendor's agent the full history of another's.

**Decision:** A client may read its own transcripts and no other client's.

- `.claude/settings.json` lists `~/.claude/projects` and
  `~/.claude/history.jsonl`, the log of typed prompts, in
  `sandbox.filesystem.allowRead`.
- Those grants are not mirrored into Codex or Cursor. The same holds in reverse:
  a grant for Codex's or Cursor's own transcripts stays out of Claude.
- Each client denies the others' transcripts and prompt history
  (`history.jsonl`), and `srt-settings.json` denies all of them, because any
  client can run a command under `srt`.
- Every other denial still follows ADR 0002.

**Consequences:** Any sandboxed command Claude runs, in any repository, can now
read every Claude transcript and prompt on the machine, and could send it to a
host in `sandbox.network.allowedDomains`. Writes to the transcripts are
unaffected: Claude Code still protects that subtree
([ADR 0018](0018-allow-sandboxed-pruning-of-claude-auto-memory.md)).

Enforcement is only as strong as each client allows:

- Codex's template grants `~/.claude` as `"write"`, so its `"deny"` entries for
  Claude's transcripts are what keeps them unreadable.
- Cursor has no sandbox. Its `Read(…)` denials are best-effort, because `~`
  expansion in its patterns is undocumented, and an approved shell command can
  still read the files.
- The Codex and Cursor locations come from third-party write-ups, not vendor
  documentation, so a release can move them without notice. IDE chats that
  Cursor keeps under `~/Library/Application Support` are not covered.

`check-payload` fails when a client, or `srt`, does not deny another client's
transcript path. That also catches a mirrored grant, since the path must be
denied rather than merely absent.

**Rejected:**

- **Mirroring the grant for parity.** Parity exists so that a denial in one
  client is not undone by another. Copying this grant would widen all three
  for a file only one of them writes.
- **Keeping the path closed to Claude too.** That is the narrower policy, but
  usage analysis would then have to run by hand outside the sandbox.
