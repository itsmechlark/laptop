---
name: a-roadmap-document-tops-the-artifact-chain
description: Why slice lists and PRDs may point at a repository's roadmap document, and why no skill writes one.
metadata:
  status: accepted
  topic: artifact-frontmatter
---

# A roadmap document tops the artifact chain where a repository keeps one

Extends [one frontmatter shape for authored artifacts](0013-one-frontmatter-shape-for-authored-artifacts.md).

**Context:** That decision made the PRD the top of the chain. Some repositories
also keep one page per product capability, and a capability outlives any PRD or
slice list written for it. Nothing connected the two, so "what is happening with
chat, and why does it work that way?" could be answered only by guessing which
slice lists and specs belonged to the page.

**Decision:** A slice list or a PRD, or a spec written with no slice list, may
carry `metadata.part-of: roadmap/<name>`, where `<name>` is the page's
frontmatter `name`. It takes the page's `topic` as well.

- The pointer goes up only. The page doesn't list its children, so nothing on it
  goes stale when a list is added.
- It holds one value. Work that serves two capabilities points at one page and
  mentions the other in its body.
- It is optional, and applies only where pages with a `name` already exist. No
  skill here writes a roadmap page or asks a repository to start one.
- `explain` reads the chain to answer questions about the plan. It reports a
  stage in the words the repository defines, and never turns "merged" into
  "available", or a missing release record into "not released".

**Consequences:** A capability page leads to its slice lists, specs, and
decisions by search alone. A repository without such pages sees no change.
Existing lists have no pointer until someone adds it, so `explain` also joins by
`topic` and by the links in a page's body, and says when a link was inferred.

**Rejected:** Having the page list its slice lists. It is easier to read by eye,
but it is a second record of the same fact, and closeout is where such copies
get missed.
