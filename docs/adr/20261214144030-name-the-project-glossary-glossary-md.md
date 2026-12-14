---
name: name-the-project-glossary-glossary-md
description: Why the project glossary is GLOSSARY.md, and why a repo's older CONTEXT.md is read but never renamed unasked.
metadata:
  status: accepted
  topic: domain-modeling
  supersedes: 0020-local-overlay-for-the-project-glossary.md
---

# Name the project glossary `GLOSSARY.md`

**Context:** [ADR 0020](0020-local-overlay-for-the-project-glossary.md) put a
reader's own terms in a git-ignored `CONTEXT.local.md` beside the tracked
`CONTEXT.md`. That filename was shared with the machine map at
`~/.agents/CONTEXT.md`, which is linked into every client's config directory,
so two unrelated files answered to one name and `domain-modeling` carried a
gotcha just to keep agents from writing terms into the wrong one. Upstream
`mattpocock/skills`, which `domain-modeling` is adapted from, renamed its
convention to `GLOSSARY.md` and `GLOSSARY-MAP.md`, removing the same collision.

**Decision:** A repository's glossary is `GLOSSARY.md`, its multi-context index
`GLOSSARY-MAP.md`, and the overlays `GLOSSARY.local.md` and
`GLOSSARY-MAP.local.md`. Everything else ADR 0020 decided carries over under the
new names: the overlay sits beside the tracked file in the same format and
layers over it, is excluded in `.git/info/exclude` rather than `.gitignore`, is
linked into worktrees, and is promoted only when asked. The machine map keeps
`~/.agents/CONTEXT.md`. A repository whose glossary predates this keeps
`CONTEXT.md`: agents read and write it under that name, never create a
`GLOSSARY.md` beside it, and offer the rename as the repository's call rather
than making it. The worktree setup (the Claude `WorktreeCreate` hook and
`git-worktree` step 3) links both overlay names.

**Consequences:** "Glossary" now means one file name, and "context" is left to
the DDD concept and the machine map. Every skill that reads a glossary names
both filenames, because repositories that predate this keep the old one
indefinitely, so the old name stays in the payload for as long as one such
repository exists. An overlay renamed from `CONTEXT.local.md` needs a new
exclude entry, or it becomes untracked-but-not-ignored and one `git add .` from
being committed.

**Rejected:** Keeping `CONTEXT.md`, the convention ADR 0020 recorded — it
needed a standing gotcha to separate the glossary from the machine map, and
diverged further from the upstream the skill tracks. Renaming the machine map
instead: it is linked into three client directories by `mac` and named in the
global standards, and the collision would only move. Renaming existing
repositories' glossaries automatically: the file is the team's, and a rename in
a shared repository is a convention change only that team can make.

**Evidence:** `skills/domain-modeling/references/GLOSSARY-FORMAT.md`,
`skills/domain-modeling/SKILL.md`, `skills/git-worktree/SKILL.md`,
`.agents/AGENTS.md`, `.claude/settings.json` (`hooks.WorktreeCreate`)
