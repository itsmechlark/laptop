# Security model

Last reviewed: <YYYY-MM-DD, or "draft" until the owner has reviewed it>. Applies to this directory and everything below it.

## System and exposure

<What it does, how it is deployed, who can reach it, and what is worth attacking. Name any path this file does not cover.>

Unresolved: <who can reach it, while the owner hasn't confirmed; delete once they have>

## Actors and trust

| Actor | Can reach | Trusted to |
| --- | --- | --- |
| <unauthenticated caller> | <routes or inputs> | <nothing> |
| <signed-in customer> | <...> | <read and change their own tenant's data> |
| <internal service> | <...> | <...> |

Attacker-controlled input: <request fields, webhook payloads, uploaded files, third-party responses>.

## Invariants

- **INV-1** <A property that must always hold.> Enforced by: <`symbol` in `path/from/root`, or "unknown">. Monitored by: <a control that logs or alerts alongside the one that blocks; omit when there is none>.
- **INV-2** <...>

Retired: <INV-n and why; omit until one is>

## Finding classes

| Class | Breaks | Reportable | Severity |
| --- | --- | --- | --- |
| <reading another tenant's data> | INV-1 | Yes | <Critical> |
| <a class whose severity turns on something unconfirmed> | INV-2 | Yes | <Critical; High once the owner confirms ...> |
| <a class the owner has ruled out, and where> | — | No | <why> |
| <a class waiting on the owner> | — | Unresolved | <default applies> |

## Exclusions and accepted risks

- Excluded: <finding class> in <place>. <Why this is how it is meant to work.>
- Accepted: <a real weakness> in <place>. <Why it can wait, or a link to the ADR.> Review by <YYYY-MM-DD>.

## Limitations and compensating controls

<Owner-confirmed limits a reviewer should weigh, and what makes up for them. Never a suspected gap.>

## Overrides

<Component files only.> Overrides <path of the parent file> INV-<n>: <what changes here, and why>.
