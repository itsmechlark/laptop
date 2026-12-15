---
name: {scenario slug, stable across re-runs, not the timestamped filename}
description: {one line, under 120 characters, saying when to open this trace}
metadata:
  status: current
  topic: {the spec or slice topic this scenario belongs to, else the slug}
  commit: {git rev-parse --short HEAD}
  supersedes: []
  repo: {the repository's name; only in ~/.agents/traces/, delete this line in a repo's own docs/traces/}
---

# Trace: {scenario, in the user's words}

{One line: how it ran (the script or request, development environment) and the commit from `git rev-parse --short HEAD`, plus "with uncommitted changes" when the tree was dirty. If nothing executed, say that here instead.}

**Starting state:** {who is acting and what already exists, with ids}
**Input:** {the real params, command, or job arguments}

## What happened

```
{the sequence drawing, under about seventy columns}
```

## Ledger

| # | Step | Where | Seen |
| --- | --- | --- | --- |
| 1 | {what happened, with real values} | `{file:line}` | ran / read / stubbed |

## Outside calls

| # | Call | Destination | Seen | Body notes |
| --- | --- | --- | --- | --- |
| 1 | {method and path} | {host, or the provider's name} | ran / stubbed | {anything malformed, or "as intended"} |

## Surprises

- {what someone reading the code would miss, or "none"}

## Holes

- {what was stubbed, only read, switched off for the script, or where the chain stopped, and why}

## Left behind

- {rows this run created in the development database, by table and id}
