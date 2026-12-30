# The plan template

Two blocks: one header for the plan, one repeated structure per task. Both are
fixed, and both are written for a reader who has this document and nothing else.

## Header

Every plan opens with this. `metadata.spec` is not optional — the plan argues
from the spec, and every task brief hands the implementer the spec's absolute
path, or the cited text where they can't open it. It sits in the frontmatter
rather than the body because a reference repeated in two places is one that can
disagree with itself; the same goes for `stack`. It is a type-qualified slug,
not a path: a path carries a timestamp and breaks when the spec moves from
`~/.agents/specs/` into a repository's `docs/specs/`.

`metadata.topic` is copied from the spec unchanged. It is the join key that ties
this plan to the spec above it and the lore notes written after it, and copying
it wrong is the one frontmatter error nothing downstream will catch.

`description` is required and short: one line, under 120 characters, no
wrapping. **The output directory's existing convention wins** — read what is
already in the plans directory, and where those files carry a different shape or
none, match them and say so instead of leaving two conventions in one directory.

`metadata.status` moves through the lifecycle every planning artifact shares:
`draft` (written, not yet agreed) → `accepted` (agreed; it does not authorize
building, which waits for the user to ask) → `done` (the slice it plans has
shipped), with `superseded` for one a successor replaces.

When superseding, the successor lists each predecessor in `metadata.supersedes`
as a type-qualified slug: `plan/old-name`, `spec/old-name`, `prd/old-name`, or
`slice/old-name`. The field is a list even for a single entry — omit the key
entirely when not superseding. Cross-type entries are allowed: a plan may
supersede a spec when replanning renders the spec's approach obsolete.

On the **superseded** document, add two frontmatter fields reactively (not in
the template — they are added when the document is replaced, never upfront):

```yaml
status: superseded
superseded-by: plan/new-name   # type-qualified slug of the successor
```

The body is frozen from that point; only the frontmatter changes. The two
documents update in the same commit.

Supersede rather than edit in place once the artifact is `accepted`, or once
work has started against it. While it is still `draft`, update it in place.

A plan is written to its file from the first task, so it is born `draft`, and
becomes `accepted` when the user agrees it;
`feature-dev`, or whoever executes it once the user asks, flips it to `done`
when the slice lands.

```markdown
---
name: <what the slice builds, kebab-case, no roadmap, slice, or task number>
description: <one line, under 120 characters — when a reader should open this>
metadata:
  status: draft
  topic: <the join key, copied from the spec>
  spec: <spec/<name> — or the tracker item, or the URL>
  tickets: []   # tracker keys, when the work has any
  stack: <languages, frameworks, and libraries a task will touch>
  # supersedes: [plan/old-name]   # omit when not superseding; type-qualified slugs
  repo: <the repository's name — only in ~/.agents/plans/; delete this line in a repo's own docs/plans/>
---

# <Slice name> implementation plan

**Goal:** One sentence: what a user can do afterwards that they cannot do now.

**Approach:** Two or three sentences on how, at the level a reviewer needs to
follow the task order.

**Execution:** Tasks are independent within their stated dependencies. Steps use
`- [ ]` so progress is trackable. Follow the test-first cycle exactly as written.

## Global Constraints

Project-wide requirements, one line each, values copied verbatim from the spec.
Every task's requirements implicitly include this section.

- Ruby >= 3.2, Rails 7.1 — do not introduce 7.2-only APIs
- All new behavior ships behind `deposit_refunds_enabled`, default off
- Migrations must be backward-compatible: expand and backfill only in this slice
```

Global Constraints is the section most often left empty and most often needed.
The block goes into every task brief whole. An implementer still follows the
steps in front of them, so anything that must hold everywhere is also repeated
in the tasks where a violation is plausible.

## Task

````markdown
### T<n>: <what this task delivers>

**Depends on:** T<n-1> (or `nothing`)

**Files:**
- Create: `app/services/deposit_refund.rb`
- Modify: none — when there is one, name the method as well as the line:
  `app/models/reservation.rb`, the `#refundable?` predicate, near line 210
- Test: `spec/services/deposit_refund_spec.rb`

**Interfaces:**
- Consumes: `Reservation#refundable?` -> Boolean (T1),
  `Flags.enabled?(name)` -> Boolean (existing, `app/lib/flags.rb`)
- Produces: `DepositRefund.new(reservation:) -> DepositRefund`,
  `DepositRefund#call -> :ok | :not_refundable | :disabled`

**Constraint that applies here:** ships behind `deposit_refunds_enabled`,
default off. With the flag off, nothing is refunded.

- [ ] **Step 1: Write the failing test for the flag being off**

```ruby
RSpec.describe DepositRefund do
  subject(:result) { described_class.new(reservation:).call }

  let(:reservation) { build(:reservation, :refundable) }

  before do
    allow(Flags).to receive(:enabled?).with(:deposit_refunds_enabled).and_return(flag)
  end

  context "when the flag is off" do
    let(:flag) { false }

    it { is_expected.to eq(:disabled) }
  end
end
```

- [ ] **Step 2: Run it and watch it fail**

Run: `bundle exec rspec spec/services/deposit_refund_spec.rb`
Expected: `NameError: uninitialized constant DepositRefund`

- [ ] **Step 3: Write the minimum that passes, and run it green**

```ruby
class DepositRefund
  def initialize(reservation:) = @reservation = reservation

  def call = :disabled
end
```

Run: `bundle exec rspec spec/services/deposit_refund_spec.rb`
Expected: 1 example, 0 failures

- [ ] **Step 4: Add the test for a refundable reservation, and watch it fail**

```ruby
  context "when the flag is on" do
    let(:flag) { true }

    it { is_expected.to eq(:ok) }
  end
```

Run: `bundle exec rspec spec/services/deposit_refund_spec.rb`
Expected: `expected: :ok`, `got: :disabled`

- [ ] **Step 5: Make it pass, and run it green**

```ruby
  def call = Flags.enabled?(:deposit_refunds_enabled) ? :ok : :disabled
```

Run: `bundle exec rspec spec/services/deposit_refund_spec.rb`
Expected: 2 examples, 0 failures

- [ ] **Step 6: Add the test for a non-refundable reservation, and watch it fail**

Inside the "when the flag is on" context:

```ruby
    context "with a reservation that is not refundable" do
      let(:reservation) { build(:reservation, :non_refundable) }

      it { is_expected.to eq(:not_refundable) }
    end
```

Run: `bundle exec rspec spec/services/deposit_refund_spec.rb`
Expected: `expected: :not_refundable`, `got: :ok`

- [ ] **Step 7: Make it pass, and run it green**

```ruby
  def call
    return :disabled unless Flags.enabled?(:deposit_refunds_enabled)

    @reservation.refundable? ? :ok : :not_refundable
  end
```

Run: `bundle exec rspec spec/services/deposit_refund_spec.rb`
Expected: 3 examples, 0 failures

- [ ] **Step 8: Commit**

```sh
git add app/services/deposit_refund.rb spec/services/deposit_refund_spec.rb
git commit -m "feat(refunds): decide whether a deposit can be refunded"
```
````

One behavior per cycle, each with its own red. Every value `Produces` promises
has a test, and the flag from Global Constraints is in the steps rather than
left for the implementer to remember.

The example is Ruby because it has to be something. The structure is the
portable part — the test code, the exact command, and the expected output are
required in every language.

## What each part is doing

| Part | Why it is there |
| --- | --- |
| `T<n>` in the heading | `T` and a whole number, the same shape as a slice's `S1` or a spec's `D1`: in plan order when written, a task added later numbered after the highest ever used, no dotted sub-number, never renumbered once dispatch starts, and a dropped task's number never reused. `Depends on:` and `Consumes` cite it bare; a task citing the spec cites `spec/<name>#D2`, the slice `slice/<list-name>#S1`. A spec filed before decisions were numbered is cited by its sub-section heading instead |
| `Depends on:` | The only ordering signal a parallel dispatcher can read. `nothing` means it can start immediately |
| `Files:` with `Create`/`Modify`/`Test` | An implementer should never have to search for where the work goes. `Modify` names the method as well as the line, because line numbers rot |
| `Interfaces:` | The implementer's brief holds no other task. Consumes and Produces are how neighboring tasks agree on names without talking |
| Test before code, every task | The cycle `tdd` owns. An unattended implementer follows what is written or nothing |
| Explicit expected output | Turns "run the test" into a checkable claim. `Expected: FAIL with <message>` is what stops a step passing for the wrong reason |
| A commit per task | Keeps the blast radius one task wide and makes a bad task revertible without unwinding its neighbors |
