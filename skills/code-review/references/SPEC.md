# Grading against the spec

Read this on the Spec axis once a spec has resolved — a ticket, a spec file, or
criteria the user confirmed — before reporting anything against it. [SKILL.md](../SKILL.md#spec-axis--the-right-thing-built) covers
finding the spec and the four kinds of finding, (a) to (d); this file is how a
requirement is counted, traced to a test, and told apart from scope creep.
When the Spec axis runs as a sub-agent, give the agent this file's path.

## What counts as a requirement

**A spec's requirements are more than its Acceptance Criteria.** Where the spec has Implementation Decisions, numbered `D1`, `D2`, … or, in a spec filed before numbering, under sub-section headings, or an index spec's decisions bind the change, each decision that states behavior is a requirement: a refusal, an invariant, an ordering, a race or retry guard, a tenancy or authorization boundary, a compatibility rule, or a sequence of steps. Every case its Testing Decisions names is one too, at the level it names, and so is each of an index spec's Acceptance Criteria, since every member must hold them at its own merge. A decision with nothing observable to assert, such as a module boundary, is not a requirement here. A decision the slice list's `## Traceability` gives to another slice is that slice's, not an (a) or a (d) here.

## Trace every requirement to a test

For each requirement, find the test that pins it and read it: a test named for the requirement that asserts something else pins nothing. Where the author handed over a test list, check each line's claimed test the same way rather than trusting the claim. Three gaps pass a skim and are each a (d):

- **A sequence tested piece by piece.** Every step has a unit test, and no test runs the steps in order and asserts what must and must not happen across them.
- **A case pinned below its level.** Testing Decisions puts it at integration, concurrency, migration, or across tenants, and only a unit test of the same logic covers it.
- **A race with no guard test.** Two valid writes that together break an invariant, where every test has a single writer.

A case pinned below its level is the one (d) a repository can overrule. Where it documents a different testing bar, or has no harness at the named level, the lower test may be all the repository can run. Report it as (d) with that reason, and let it weigh as Needs discussion rather than Request changes. Standing up the missing harness is its own change. For any (d), point the author at `tdd`'s [*A line found uncovered after the code exists*](../../tdd/references/TEST-LIST.md#a-line-found-uncovered-after-the-code-exists), which covers code that already exists without blessing it.

## Scope creep

**Scope creep is a capability nobody asked for, not a detail nobody specified.** The test: remove it, and does any requirement or a test of one lose anything? A kill switch, a second endpoint, a retry layer, a whole extra branch of behavior fails that test. Which fields ride on a response the spec did ask for does not — the spec stopped at the behavior, the same way it left out the query and the file layout. Three more pass the mechanical test and still aren't creep: generated files and the dependency bump that produced them, incidental cleanup on lines the change was already touching, and code that does what its siblings already do the same way. Unasked findings are unbounded where missing ones aren't — more of them than the spec has requirements means you're applying a template, not reviewing.

## Where the spec is silent

**A spec's silence is not permission.** A spec states what the software must do; it never lists every input, environment, or condition the software will meet. Where it says nothing about a behavior the diff introduces, measure it against what a reasonable person using the software would expect: that expectation is a requirement, weighed by its effect on that person rather than by whether the spec mentions the trigger. Name the person and the situation, quote the nearest spec line, and say the requirement is inferred. Two limits keep this from becoming a wish list: code that fails outright is a Defect, so this covers behavior that works as written and still surprises the person using it; and a feature nobody would miss is not an expectation.

An inferred requirement weighs as Needs discussion, never Request changes: it is the reviewer's reading until the user or the ticket adopts it, and once one does, it binds like any other requirement.