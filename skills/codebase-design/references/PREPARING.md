# Preparing the ground for a feature

> For each desired change, make the change easy (warning: this may be hard), then make the easy change. — Kent Beck

A **preparatory refactoring** is a behavior-preserving move, made before a feature is built, that makes *that feature's* diff smaller and more obvious. It earns its place only against the feature. A finding that stands without the feature is something else: a smell for `code-review`'s Standards axis, or a design question for [the design loop](../SKILL.md#the-design-loop).

This pass identifies moves; it never edits code. Its report has to survive being pasted into a session that saw none of this conversation, and that is the real limit on how long it can be.

## The pass

1. Get the feature.
2. Find where it lands.
3. Sketch the naive diff.
4. Name the moves that shrink it.
5. Report the ones you would defend.

### 1. Get the feature

A spec, a slice's acceptance criteria, or a sentence. You need what the code has to do, not how it will be worded. If you cannot guess which files it touches, ask one question rather than reading the whole repository hoping to find out.

### 2. Find where it lands

Three angles, and the last two depend on the first:

- **The site** — the function, module, or file where the behavior goes, and every caller of it. A spec's Evidence citations are candidates, not a verdict: they were true at the commit they name, and finding callers was never their job.
- **Prior art** — once the site's paths are known, the design loop's [step 0](../SKILL.md#0-read-the-change-history-first) narrowed to them: `git log --oneline -20 -- <site paths>`, then the file lists (`git show --stat <sha>`) of the two or three commits that *added* behavior rather than fixed it.
- **The safety net** — the tests that exercise the site, and the command that runs them.

In unfamiliar code, `explainer` agents map these read-only: the site first, then prior art and the safety net together. Ask for `path:line` over prose and the ten files most worth reading, and have them read whole files; an agent that samples its way past half the callers reports the ones it saw without saying it stopped. Then read the site's files yourself. Whether a move preserves behavior cannot be judged from a summary, and that judgment is the entire value of the report.

Both of the later angles have to be in hand before step 4. If one failed, say which in the report, and never fill in what you expect it would have found.

### 3. Sketch the naive diff

Before reading [the tells](#the-tells), write down what you would change if you started on the feature right now. One line per edit, each naming a real file, a real function, and what you would add there: `lib/highlighter.rb:12 CodeHighlighter#call — a range check inside the map block`, never "update the highlighter". Show it to the user.

The sketch comes first because a preparatory refactoring cannot be recognized without it. Without one, every finding collapses into "this method is long", which is true of the method whether or not the feature exists. A sketch edited after reading the tells is a case built backwards.

If the sketch comes out small and lands in one place, that is the answer: no preparation, just build it. Say so and stop, but not before prior art is back. A small sketch sitting over history where each similar feature touched five files is exactly the case this pass exists for.

### 4. Name the moves

Hold the sketch against prior art. Where history touched more files than the sketch does, the code fought back before and will again, and that is where a move hides. Then look for the tells.

Name zero to three moves; zero is a legitimate result. Each one has to do two things:

- **Preserve behavior.** The tests that pass now pass after it, unchanged, apart from mechanically renaming a symbol the move renamed. A move that needs an assertion added or changed is not preparation; it is the feature, and it goes to `tdd`.
- **Shrink this feature's diff**, judged by what the sketch already shows rather than by estimating code nobody has written: how many files the feature touches, how many call sites move, and whether the new behavior becomes the body of one function or edits threaded through several. "4 files down to 1, at the cost of moving 3 call sites" is checkable. A line count for unwritten code reads as a measurement and isn't one.

File count is one reading of smaller, not the only one. A seam that never leaves its method still pays when it turns edits threaded through existing lines into the body of a function that already exists. Fowler's `apply_highlights(apply_ranges(lines))` is one file, one method, and no call site moved. Score that on the shape of the feature's diff, not its address.

Score each move from 0 to 100: how sure you are that it preserves behavior *and* that the feature's diff gets smaller. Drop anything below 80 without mentioning it. What runs short is not the reader's attention but their willingness to detour before building what they sat down to build. One move whose point they can see gets made; three speculative ones get the whole report ignored.

### 5. Report

Per move, and nothing around it: no preamble, no summary, no account of which angles ran, no arithmetic behind the score.

```
{the move, one line} · confidence {N}

Today this feature lands as:
  {file}:{line} — {what you'd add}
  {file}:{line} — {what you'd add}

{The move in a sentence or two, and what the lines above collapse to.}

Covered by: {the command, and what it exercises at the site — or "nothing"}
```

The lines under *today* are the argument, so they name files and functions. They say where the feature's edits land, not how to write them: a helper's body, a guard clause, the expression that does the work all stay out. Writing them here turns a refactoring report into half an implementation plan.

`Covered by: nothing` is the most useful line in the report when it is true, and it is true only when the safety-net angle came back empty. It does not disqualify the move; it tells the next session to pin today's behavior with a test before moving anything. An angle that never reported is a different claim, so say that on its own line instead.

With no moves, the report is one line saying so, and the feature goes straight to `tdd`.

## Hand it on

The moves are behavior-preserving, so no failing test drives them, and that is why they never share a commit with the feature. Make them on a green suite, one at a time, running the `Covered by:` command after each, and where it said `nothing`, write and pass the pinning test first. Commit the moves alone, typed `refactor`, before the feature's first test. The feature then goes to `tdd`, and its diff is the small one the report promised. A move that turns out to need an assertion changed was the feature: back it out and build it with the rest.

Close a report given directly with that paragraph's first two sentences as the next step. `feature-dev` runs this pass in its Phase 3 and makes the agreed moves at the start of Phase 4.

## A restructure with no feature behind it

Sometimes the restructure is the request: split this model, move this logic behind one seam. The pass above doesn't apply, since there is no feature diff to shrink and the case comes from [the design loop](../SKILL.md#the-design-loop). The discipline for making the moves is the same, because the risk is:

1. **Start on a green suite**, and find the command that covers the code being moved.
2. **Pin what isn't covered.** Write a passing test for today's behavior, through an interface that survives the move, before touching it.
3. **Make one move at a time**, and run that command after each. When one turns red, undo the move rather than fixing forward.
4. **Change no assertion.** A test may follow the code it covers: a renamed symbol, an import path, a new file location. A merge can also delete the tests of a module that no longer exists, once step 2's tests cover the same behavior through the new interface ([DEEPENING.md](DEEPENING.md#testing-strategy-replace-dont-layer)). A test that needs a different expectation means behavior changed: take that part out and give it to `tdd`.
5. **Ship it by itself**, typed `refactor`, with no fix or feature mixed in. Run the full suite, or what `tdd`'s [SUITE-SCOPE.md](../../tdd/references/SUITE-SCOPE.md) says to run at close-out when it is too slow or needs CI, then `code-review`, and commit when the user asks.

Too many moves for one review is a sequence of changes, each leaving the code working, not one long branch.

## The tells

Read these only after the sketch is written. Three are code smells read forward — Long Method, Primitive Obsession, Feature Envy — and `code-review` reports the same code. The difference is the sketch: there, the finding is that the code costs something today; here, it is that this feature's diff gets smaller. If you cannot show the second, drop it.

- **The feature has nowhere to go.** The behavior belongs in the middle of a function that runs one thing end to end. Extract that thing, and call it through a pass-through that does nothing yet. The tests stay green, and the feature arrives as the body of a function that already exists and is already wired up. The shape is an identity slotted into a composition, `f(g(x))` where `g` returns `x` unchanged, and it has other bodies: a middleware that only calls the next handler, a filter that keeps everything, a hook that returns its input, a strategy that returns the current default, a query object with no conditions yet. It is not this when the feature has to change what the existing step already does. A seam pays only when the new behavior *composes*, as a step before or after; if the feature threads into the current logic line by line, the pass-through is dead code and nothing was prepared.
- **The feature is the third case.** An `if`/`else` on two variants, and this makes three. Turn the branch into data or dispatch first, and the feature becomes one entry instead of a third limb.
- **The feature touches only half of what the function does.** Parse-then-compute, fetch-then-format. Split the phases, and the change lands in one of them instead of threading through both.
- **The feature adds a fourth rule to a primitive.** A string or integer already carrying validation, comparison, and formatting wherever it goes. Give it a name, and the new rule has an owner.
- **The feature would deepen a reach.** The code already reads another object's data to do its job, and the feature needs more of it. Move the behavior to the data before adding to it, or the coupling widens and is paid for twice.

## Gotchas

- **Keep cleanups out of the moves.** Dead code, a stale comment, a bad name three files over: real, and not this. Listed among the moves, they dilute the one thing the report argues, which is that this feature gets easier.
- **Match the repository's shapes, not your habits.** A class where the codebase uses functions, or a module where it uses a table, is an idiom imported from somewhere else. The move itself needs no precedent, and a no-op seam has none anywhere, but whatever it creates has to look like something this codebase already holds.
- **A no-op seam reads as dead code until the feature fills it.** A linter flags it, and a reviewer reads Speculative Generality in `code-review`'s smell baseline. Land the move and the feature on the same branch, the move first; a seam committed without its feature is exactly the speculative generality it looks like. If the repository has a coverage gate, say so in the report.
- **One seam, not a framework.** The feature needs one. A framework for the next five looks like foresight and is a second diff nobody can review.
