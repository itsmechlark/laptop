---
name: security-models-live-in-their-own-file
description: Why reviews read SECURITY_MODEL.md, only from the base, and why it has no copy under ~/.agents.
metadata:
  status: accepted
  topic: security-model
---

# Security models live in their own file, and reviews read them from the base

**Context:** `find-bugs` and `code-review` both drop "a risk the repo documents
as accepted". Neither said where that is written or which revision to believe,
so a pull request could document its own exemption. Two published skills write
such a policy: OpenAI's `define-security-policy`, into `SECURITY.md`, and
Sentry's `security-model`, adapted from it, into `SECURITY_MODEL.md`.

**Decision:** A first-party `security-model` skill, adapted from Sentry's,
writes `SECURITY_MODEL.md`.

- Reviews take it from the base of the change, and an edit to it is something to
  review. An ADR or a document that accepts a risk is held to the same tests.
- It has no fallback under `~/.agents/`, unlike the artifacts in
  [fall back to a global home](0014-fall-back-to-a-global-home-when-the-repo-has-not-opted-in.md).
  This file can hide a finding, and a private copy would hide it from people who
  never agreed to that. With nowhere to put it, the draft stays in the
  conversation.
- Nothing that suppresses or downgrades a finding is written without the owner's
  answer.

**Consequences:** Reviews can cite a numbered invariant, and the report lists
every finding the model suppressed. A repository without a model is reviewed as
before, except that a risk accepted in the same change no longer counts. Codex
Security reads `SECURITY.md` and won't see this file.

**Rejected:**

- `SECURITY.md`. GitHub shows it as the vulnerability disclosure policy, which
  is what this repository already uses it for.
- Folding it into `domain-modeling`. That skill writes a settled term or an ADR
  without asking, and keeps implementation out of the glossary. This file needs
  approval, and has to name the code that enforces each property.
- Folding it into `find-bugs`. It reports and never writes, and a hunter
  shouldn't author its own exclusions.
- Sentry's Python resolver. Git and a short shell loop cover what it does here.
