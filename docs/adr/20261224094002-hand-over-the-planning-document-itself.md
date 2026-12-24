---
name: hand-over-the-planning-document-itself
description: Why a request for an attachable spec or PRD is answered with the repository file's path instead of an exported copy.
metadata:
  status: accepted
  topic: artifact-frontmatter
---

# Hand over the planning document itself

Extends [draft planning documents in their destination](20261222182936-draft-planning-documents-in-their-destination.md).

**Context:** That decision covered where a draft is written, not what happens
when someone asks for it. A reviewer working in another tool asked for Markdown
files to attach, and not to be left with only uncommitted repository paths. The
agent had the spec and the brief in the right directories, but copied both to a
new folder beside the repositories and saved a note to refresh them after every
edit. The session had just been compacted, so the skill's own text may no longer
have been in context.

**Decision:** The file in the repository or the global root is the one handed
over, by absolute path. An uncommitted file can be attached like any other. A
copy is made only to a destination the user names, and the full Markdown in the
conversation is the fallback when a path is no use.

- A request not to rely on local paths, or for something attachable, names no
  destination. It asks for the content to reach the reader, which attaching the
  file does.
- A saved note or a summary of an earlier session is not the user naming one, so
  a copy an agent once made is not kept in step by the next.
- The rule is stated in the global `AGENTS.md`, which survives compaction and
  also covers lore notes, and in `draft-spec`, `draft-prd`, `draft-plan`, and
  `slice`.

**Consequences:** The global standards grow by one paragraph in every session.
The macOS file picker hides `~/.agents/`, so attaching a document from there
means pasting its path after Cmd+Shift+G, which the rule tells the agent to say.

**Rejected:** A hook that blocks new directories beside the repositories. It
would also block worktrees and new projects, which belong there.
