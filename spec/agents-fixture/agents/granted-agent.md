---
name: granted-agent
description: Fixture for check-payload's self-test, never shipped. Review PR #412 is where YAML stops reading this line.
tools: Read, Edit
readonly: true
---

Two violations, see `broken-agent.md`:

13. `readonly: true`, yet the tools grant Edit, so Claude Code would let it
    write where Cursor would not.
17. The description is a plain value holding a hash mark after a space. YAML
    reads a comment from there, so Claude Code would route on the half before
    it while the generated copies carry the whole line.
