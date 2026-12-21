# The test list

The test list is every behavior the source document obliges, written down
before the first test, so that close-out can check each one against the test
that pins it. Acceptance criteria are the start of that list, not the whole
of it.

## What goes on it

Read the whole source, not just its checklist:

- a slice's criteria
- its spec's Acceptance Criteria, Implementation Decisions, and Testing
  Decisions
- an index spec's inherited decisions, and its Acceptance Criteria, which are
  invariants every member slice must hold at its own merge
- a ticket and its comments, where the work comes from a ticket

Write one line per obligation, citing the item it came from and, where its
source names one, the level it is tested at. Cite numbered items by number
(`D4`, `spec/<index-name>#D2`). Unnumbered items get their source and a few
words of the item: `slice AC: guest sees the hold expire`, `spec AC: refuses a
stale revision`, `TD Concurrency: two valid writes`. A spec filed before
decisions were numbered is cited by sub-section heading and a few words, and
its decisions bind exactly as numbered ones do.

A decision states behavior when it names any of these:

- a refusal
- an invariant
- an ordering
- a guard against a race or a retry
- a tenancy or authorization boundary
- a compatibility rule
- a sequence of steps

Each of those is a line, even though no criterion repeats it. A decision with
nothing observable to assert, such as a module boundary, still gets a line
reading "no behavior" with the reason, so the reader can see it was
considered. A decision that the slice list's `## Traceability` gives to another
slice gets a line naming that slice.

## Three lines the list tends to lose

- **A sequence decision covered piece by piece.** Each step has its own unit
  test, and no test runs the steps in order and asserts what must and must not
  happen across them. The sequence is the line; its steps are not.
- **A case placed at a level.** Where Testing Decisions puts a case at
  integration, concurrency, migration, or across tenants, a unit test of the
  same logic doesn't cover it. Where the repository has no harness at that
  level, the line says so and the gap goes to the user, rather than a lower
  test standing in for it silently.
- **A race.** Two valid writes that together break an invariant are a line of
  their own, covered by the guard's test ([ASYNC.md](ASYNC.md)), never by the
  single-writer happy path.

## Keeping it

The list is the plan for the work. Lines discovered while working are added to
it, not held in your head. At close-out, each line names the test that pins it,
by file and test name, or the reason it has none. Read the test rather than
trusting its name: a test named for a decision that asserts something else
pins nothing.

## A line found uncovered after the code exists

Review, or your own close-out, can find a line whose behavior the code already
has and no test pins. A test written now passes on its first run, so it hasn't
been seen to catch anything yet. Make it earn the red instead of skipping it:

1. Write the test for the line, through the public interface, at the level the
   line names, and run it.
2. If it fails, the behavior was never there. That is a Defect, not a coverage
   gap: fix it test-first like any other.
3. If it passes, break the production code it claims to pin: comment out the
   guard, reorder the step, drop the tenant scope. Run it and watch it fail for
   that reason. A test that stays green against the broken code pins nothing;
   sharpen it until it fails.
4. Restore the code, run the test green, and record the red run with the line.

This is a characterization test with a proven red, not a test written after
the code to bless it. It is allowed only for behavior the source already
required. A line no source required is new behavior and goes through the cycle
from red.
