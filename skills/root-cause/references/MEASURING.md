# Measuring before trusting a number

Vet a performance number before you narrow from it, report it, or choose between options with it: a before-and-after in a PR, a regression claim, a library or config comparison. Answer each question with evidence from a run, not a guess from the code.

For a quick ballpark the user asked for, one run is enough. Still answer questions 4 and 7, and say it was one run. A choice between options is never a ballpark.

Where the measurement becomes a committed benchmark or a cost assertion in the suite, `rules/performance-testing.md` governs where it lives and how it asserts; this file governs whether the number means what you think.

## Before running anything

- Write down the claim you expect to make, in the words you would ship: "the availability endpoint is 30% faster at p50 on the 60k-reservation fixture". The questions below test that sentence.
- Read the measurement script. Note what it times, what it counts, and what it ignores.
- Check the machine's load (`uptime`) and core count (`getconf _NPROCESSORS_ONLN`, which works on macOS and Linux and, unlike `sysctl`, inside a sandbox). If something else is running and you cannot stop it, interleave the two sides so both see the same noise, and say so in the report.

## The seven questions

1. **Why isn't it twice as fast?** Name what limits it. Profile in a run you do not report, since profilers slow the work: CPU per process, a profiler, I/O wait, query counts. Prefer a profiler that runs inside the process — `stackprof`, `node --cpu-prof` or `--heap-prof`, Python's `cProfile` — or macOS's `sample <pid>` on a process started in the same shell call; both run without root and inside a sandbox. Attaching to a process from an earlier call fails under a sandbox that hides processes the agent didn't start. `rbspy` and `py-spy` need root on macOS and `perf` is Linux-only, so on a Mac those belong in the user's own terminal. Map the hot spot to source. Watch the load generator too — if it saturates first, you measured the load generator. When a change didn't move the number, the limiter explains why; find it before calling the change useless.
2. **Was each side tuned?** Run every side the way production runs it: production builds and env, the same connection pool and batch sizes, caches as warm or cold as production sees them, the same versions and data. A limiter that is a setting — a commit per row, a debug build, a missing index — means that side is untuned. Tune it and measure again, or pick no winner from that run.
3. **Does it break a physical limit?** Do the arithmetic: bytes per second against disk and network bandwidth, operations per second times cost per operation against cores. Removing a piece that took 10% of the run can make the run at most about 11% faster. A result past a limit measured something other than the work — a cache, a no-op, or a bug.
4. **Did it error?** Count failures and non-success responses, and check that outputs are correct, not merely present. Rejections are fast; timeouts and retries are slow. If the script does not count errors, add the count.
5. **Does it reproduce?** Run each side at least five times, alternating A, B, A, B, so warmup, lazy initialization, and drift favor neither. Report the median and the range. A gap smaller than the run-to-run spread is no measurable difference; when the call is close, use the harness's own statistics or a rank-sum test.
6. **Does it matter end to end?** Next to any micro result, measure the path a user actually waits on, at realistic data sizes and concurrency, and report the micro result as a share of it. A helper that takes 1% of a request can make that request at most 1% faster.
7. **Did the work even happen?** Confirm the work ran inside the timed region: the request reached the server, the rows were written, the result was used. Lazy enumerators nobody iterates, promises nobody awaits, results a JIT can discard, and timeouts all produce numbers for work that never ran.

## Reporting

- Lead with the verdict: faster, slower, no measurable difference, or inconclusive.
- Give the number with its unit, the run count, the range, and the limiter: "p50 41 ms → 33 ms, median of 7 runs per side, range 32–35 ms after, bound by JSON serialization on one core."
- Call it inconclusive when you claim a difference but cannot name the limiter, when a side ran untuned, or when questions 4 and 7 went unanswered — and name the gap.
- A PR description carries one primary number. The runs, the range, and the limiter evidence go in a linked artifact or the PR's testing notes.
