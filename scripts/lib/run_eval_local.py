#!/usr/bin/env python3
"""Run a trigger evaluation for a skill description using a REAL skill.

This is the replacement for the skill-creator harness (scripts/run_eval.py),
which measured triggering by dropping a *command* file into
`.claude/commands/<name>.md`. Command files are `/slash` commands: they are
never listed among the model-invocable skills and the `Skill` tool cannot call
them, so on Claude Code v2.1.236+ that harness produced a universal null result
(0 triggers across everything).

This helper measures an actual, model-invocable skill instead. It runs
`claude -p` from an empty temp project and watches the stream for the `Skill`
tool firing on the skill under test — on the streamed `tool_use` block, before
execution, which is the model's decision point.

By default it measures the skill *where it is already installed*: `skills/` is
`~/.claude/skills` via mac's symlink, so the shipped description is live, and
its adjacent siblings load and compete exactly as they would in real use. Only
`--description` installs a temporary probe skill, because a candidate rewrite
has nowhere else to live.

Do not reintroduce CLAUDE_CONFIG_DIR isolation here; see run_single_query.

Self-contained on purpose: it does NOT import from the external skill-creator
package, so the check no longer depends on a harness that has drifted out from
under it.

Output is the same JSON shape the old harness emitted, plus what `--due-against`
needs to tell whether a saved result still stands: `mechanism`, `model`,
`runs_per_query`, and `summary.errors`. It also names the `stderr_log`.
"""

import argparse
import json
import os
import re
import select
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


# How a result was measured, when it was the shipped description that ran.
INSTALLED = "installed-skill"


# Set on Ctrl-C. A call that starts just as the signal lands never receives it,
# so each one checks this and stops itself.
interrupted = threading.Event()


class QueryError(Exception):
    """A `claude -p` call that ended without an answer, so it measured nothing."""


def parse_skill_md(skill_path: Path) -> tuple[str, str, str]:
    """Return (name, description, full_content) for a SKILL.md.

    Inlined rather than imported from the skill-creator package: the whole point
    of this rewrite is to stop depending on that harness. A description may run
    over several lines in any YAML form; its lines are joined with spaces, which
    is close enough to compare one version with another.
    """
    content = (skill_path / "SKILL.md").read_text()
    lines = content.split("\n")
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{skill_path}/SKILL.md missing opening frontmatter ---")

    end_idx = None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        raise ValueError(f"{skill_path}/SKILL.md missing closing frontmatter ---")

    name = ""
    description = ""
    fm = lines[1:end_idx]
    i = 0
    while i < len(fm):
        line = fm[i]
        if line.startswith("name:"):
            name = line[len("name:"):].strip().strip('"').strip("'")
        elif line.startswith("description:"):
            parts = [line[len("description:"):].strip()]
            while i + 1 < len(fm) and (not fm[i + 1].strip() or fm[i + 1][0] in " \t"):
                i += 1
                parts.append(fm[i].strip())
            if re.fullmatch(r"[>|][-+0-9]*(\s+#.*)?", parts[0]):
                del parts[0]
            description = " ".join(filter(None, parts)).strip('"').strip("'")
        i += 1

    return name, description, content


def _write_probe_skill(root: Path, probe_name: str, description: str) -> Path:
    """Install a probe skill under <root>/.claude/skills/<probe_name>/.

    A YAML block scalar carries the description verbatim so quotes, colons, and
    newlines in it can never break the frontmatter.
    """
    skill_dir = root / ".claude" / "skills" / probe_name
    skill_dir.mkdir(parents=True, exist_ok=True)

    # An empty settings.json marks the folder as a project and is where a live
    # run would add `permissions`/trust settings if the folder-trust prompt
    # turns out to block headless invocation (see DESIGN.md, open questions).
    (root / ".claude" / "settings.json").write_text("{}\n")

    indented = "\n  ".join(description.split("\n"))
    (skill_dir / "SKILL.md").write_text(
        "---\n"
        f"name: {probe_name}\n"
        "description: |\n"
        f"  {indented}\n"
        "---\n\n"
        f"# {probe_name}\n\n"
        "Probe skill installed by run_eval_local.py to measure whether the "
        "description above causes autonomous invocation. Body intentionally "
        "inert.\n"
    )
    return skill_dir


def _stream_events(process: subprocess.Popen, timeout: int):
    """Yield each stream-json event until `claude` closes its output."""
    fd = process.stdout.fileno()
    deadline = time.time() + timeout
    buffer = b""
    while True:
        if interrupted.is_set():
            raise QueryError("interrupted")
        remaining = deadline - time.time()
        if remaining <= 0:
            raise QueryError(f"no answer within {timeout}s")
        ready, _, _ = select.select([fd], [], [], min(1.0, remaining))
        if not ready:
            if process.poll() is None:
                continue
            # A child that outlives claude can hold the pipe open forever.
            chunk = b""
        else:
            chunk = os.read(fd, 8192)
        *lines, buffer = (buffer + chunk).split(b"\n")
        if not chunk:
            lines.append(buffer)
        for line in lines:
            try:
                yield json.loads(line.decode("utf-8", errors="replace"))
            except json.JSONDecodeError:
                continue
        if not chunk:
            return


def run_single_query(
    query: str,
    skill_name: str,
    skill_description: str,
    timeout: int,
    extra_flags: list[str],
    stderr_log: str | None = None,
    model: str | None = None,
    use_probe: bool = False,
    claude: str = "claude",
) -> bool:
    """Run one query and report whether the skill under test fired.

    Raises QueryError when the call failed or timed out: that is no evidence
    about the description, and must not be mistaken for a miss.

    Runs against the DEFAULT config dir. An earlier version pointed
    CLAUDE_CONFIG_DIR at a throwaway directory to keep the maintainer's
    installed skills from competing; that silently broke every run, because
    credential discovery is scoped to the config dir — `claude -p` under a fresh
    one exits "Not logged in · Please run /login" even with a valid keychain
    grant. Seeding the throwaway dir with the account state from ~/.claude.json
    is not enough, so the only way to keep it would be copying the live OAuth
    token into every temp dir, once per query. Not worth it.

    Letting the installed skills load is the better measurement anyway. `skills/`
    IS `~/.claude/skills` (mac symlinks it), so the skill under test is already
    live and model-invocable, and the eval sets deliberately share queries
    between adjacent skills — `git-commit`/`pull-request` and friends — to prove
    exactly one of the pair fires. Under isolation the sibling was not loaded to
    win the query, so every negative label passed for free.

    Default mode installs nothing and detects the real skill by name. Passing
    `use_probe` (which --description does) installs a probe carrying the
    candidate text, and detects only the probe, so a rewrite is measured against
    the incumbent description rather than in place of it.
    """
    project_root = Path(tempfile.mkdtemp(prefix="trigger-eval-"))

    try:
        if use_probe:
            target_name = f"{skill_name}-eval-{uuid.uuid4().hex[:8]}"
            _write_probe_skill(project_root, target_name, skill_description)
        else:
            # Neutral cwd: an empty project so the *repo's* CLAUDE.md and
            # settings cannot color the run. The skill itself comes from
            # ~/.claude/skills, already installed.
            target_name = skill_name
            (project_root / ".claude").mkdir(parents=True, exist_ok=True)
            (project_root / ".claude" / "settings.json").write_text("{}\n")

        # The `Read` fallback catches a skill discovered by reading its SKILL.md
        # when no partial stream arrives. It is only safe for a probe, whose
        # `<name>-eval-<uuid>` cannot appear unless the skill was found. A real
        # name can appear because the *query* said it — "review the codex-config
        # SKILL.md" makes the model read that path, which is the user's request
        # being answered, not the skill triggering. So watch Skill alone there.
        watched_tools = ("Skill", "Read") if use_probe else ("Skill",)

        cmd = [
            claude,
            "-p", query,
            "--output-format", "stream-json",
            "--verbose",
            "--include-partial-messages",
            *extra_flags,
        ]
        if model:
            cmd.extend(["--model", model])

        # Drop CLAUDECODE so a nested `claude -p` is allowed; the guard only
        # protects interactive terminals, not programmatic subprocesses.
        env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}

        # Surface stderr instead of discarding it. The old harness sent it to
        # /dev/null, which is exactly how a run where every `claude -p` errored
        # could masquerade as "0% triggers" — a description problem it was not.
        err_dst = open(stderr_log, "a") if stderr_log else subprocess.DEVNULL
        try:
            if stderr_log:
                err_dst.write(f"\n===== {target_name} :: {query[:80]!r} =====\n")
                err_dst.flush()

            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=err_dst,
                cwd=str(project_root),
                env=env,
            )

            pending_tool_name = None
            accumulated_json = ""

            try:
                for event in _stream_events(process, timeout):
                    # Early detection from partial stream events: the model
                    # emits the tool_use block before the tool executes.
                    if event.get("type") == "stream_event":
                        se = event.get("event", {})
                        se_type = se.get("type", "")

                        if se_type == "content_block_start":
                            cb = se.get("content_block", {})
                            if cb.get("type") == "tool_use":
                                tool_name = cb.get("name", "")
                                if tool_name in watched_tools:
                                    pending_tool_name = tool_name
                                    accumulated_json = ""
                                else:
                                    # An allowed non-Skill tool (Glob/Grep)
                                    # can precede the Skill call; ignore it
                                    # and keep watching rather than scoring a
                                    # false miss on the first tool. The run
                                    # ends as "not triggered" only at
                                    # message_stop/result below.
                                    pending_tool_name = None

                        elif se_type == "content_block_delta" and pending_tool_name:
                            delta = se.get("delta", {})
                            if delta.get("type") == "input_json_delta":
                                accumulated_json += delta.get("partial_json", "")
                                # Substring match on the whole input JSON
                                # covers both Skill (`skill`: name) and Read
                                # (`file_path`: .../<target_name>/SKILL.md).
                                # Safe as a substring test: no skill name in
                                # skills/ is a substring of another.
                                if target_name in accumulated_json:
                                    return True

                        elif se_type in ("content_block_stop", "message_stop"):
                            if pending_tool_name:
                                return target_name in accumulated_json
                            if se_type == "message_stop":
                                return False

                    # Fallback: full assistant message (no partial stream).
                    elif event.get("type") == "assistant":
                        message = event.get("message", {})
                        for content_item in message.get("content", []):
                            if content_item.get("type") != "tool_use":
                                continue
                            tool_name = content_item.get("name", "")
                            tool_input = content_item.get("input", {})
                            if tool_name == "Skill":
                                return target_name in tool_input.get("skill", "")
                            return "Read" in watched_tools and tool_name == "Read" \
                                and target_name in tool_input.get("file_path", "")

                    elif event.get("type") == "result":
                        if event.get("is_error"):
                            raise QueryError(event.get("result") or "claude reported an error")
                        return False
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait()

            raise QueryError("claude ended without a result")
        finally:
            if stderr_log and err_dst is not subprocess.DEVNULL:
                err_dst.close()
    finally:
        shutil.rmtree(project_root, ignore_errors=True)


def run_eval(
    eval_set: list[dict],
    skill_name: str,
    description: str,
    num_workers: int,
    timeout: int,
    extra_flags: list[str],
    stderr_log: str | None,
    runs_per_query: int = 1,
    trigger_threshold: float = 0.5,
    model: str | None = None,
    use_probe: bool = False,
    claude: str = "claude",
) -> dict:
    """Run the full eval set and return results in the harness's JSON shape."""
    results = []

    # Threads, not processes: every worker does nothing but spawn `claude -p` and
    # parse its stream, so the GIL is released on the I/O anyway and a process
    # pool buys no parallelism. It also costs: ProcessPoolExecutor's
    # _check_system_limits() calls sysconf("SC_SEM_NSEMS_MAX"), which a seatbelt
    # sandbox denies, so constructing one raises PermissionError and the eval
    # cannot run from inside an agent session at all. run_single_query keeps no
    # shared state — its env dict, temp dirs, and probe name are all per-call.
    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        future_to_info = {}
        query_triggers: dict[str, list[bool]] = {}
        query_items: dict[str, dict] = {}
        errors = 0
        try:
            for item in eval_set:
                for run_idx in range(runs_per_query):
                    future = executor.submit(
                        run_single_query,
                        item["query"],
                        skill_name,
                        description,
                        timeout,
                        extra_flags,
                        stderr_log,
                        model,
                        use_probe,
                        claude,
                    )
                    future_to_info[future] = (item, run_idx)

            for future in as_completed(future_to_info):
                item, _ = future_to_info[future]
                query = item["query"]
                query_items[query] = item
                query_triggers.setdefault(query, [])
                try:
                    query_triggers[query].append(future.result())
                except Exception as e:  # noqa: BLE001 - surface, never swallow
                    print(f"Warning: query failed: {e}", file=sys.stderr)
                    if stderr_log:
                        with open(stderr_log, "a") as log:
                            log.write(f"\nquery failed: {e} :: {query[:80]!r}\n")
                    errors += 1
                    query_triggers[query].append(False)
        except KeyboardInterrupt:
            # Leaving the `with` block waits for every queued call, so without
            # this Ctrl-C would go on spending tokens.
            interrupted.set()
            executor.shutdown(wait=False, cancel_futures=True)
            raise

    for query, triggers in query_triggers.items():
        item = query_items[query]
        trigger_rate = sum(triggers) / len(triggers)
        should_trigger = item["should_trigger"]
        if should_trigger:
            did_pass = trigger_rate >= trigger_threshold
        else:
            did_pass = trigger_rate < trigger_threshold
        results.append({
            "query": query,
            "should_trigger": should_trigger,
            "trigger_rate": trigger_rate,
            "triggers": sum(triggers),
            "runs": len(triggers),
            "pass": did_pass,
        })

    passed = sum(1 for r in results if r["pass"])
    total = len(results)

    return {
        "skill_name": skill_name,
        "description": description,
        "mechanism": "probe-skill" if use_probe else INSTALLED,
        "model": model,
        "runs_per_query": runs_per_query,
        "stderr_log": stderr_log,
        "results": results,
        "summary": {
            "total": total,
            "passed": passed,
            "failed": total - passed,
            "errors": errors,
        },
    }


def installed_mismatch(skill_name: str, description: str) -> str | None:
    """Say why the installed skill is not the one described, if it isn't.

    The default mode measures whatever `~/.claude/skills` holds. From a second
    checkout or a worktree that can be another version of the skill, and the
    result would be recorded against a description that never ran.
    """
    config_dir = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    installed = config_dir / "skills" / skill_name
    try:
        _, installed_description, _ = parse_skill_md(installed)
    except FileNotFoundError:
        return f"{skill_name} is not installed at {installed}"
    except (OSError, ValueError) as e:
        return f"cannot read the installed {skill_name}: {e}"
    if installed_description != description:
        return f"this description differs from the installed one at {installed}"
    return None


def due_reason(
    saved_path: Path, eval_set: list[dict], description: str, model: str | None, runs_per_query: int
) -> str | None:
    """Say why a saved result no longer stands for this skill, or None if it does."""
    if not saved_path.exists():
        return "never measured"
    try:
        saved = json.loads(saved_path.read_text())
        summary = saved["summary"]
        if saved.get("mechanism") != INSTALLED or "errors" not in summary:
            return "last result came from an older runner"
        saved_labels = {r["query"]: r["should_trigger"] for r in saved["results"]}
        fired = sum(r["triggers"] for r in saved["results"])
        saved_description, saved_model = saved["description"], saved["model"]
        saved_runs, errors = saved["runs_per_query"], summary["errors"]
    except (ValueError, KeyError, TypeError, AttributeError):
        return "last result is unreadable"

    if saved_description != description:
        return "description changed"
    if saved_labels != {item["query"]: item["should_trigger"] for item in eval_set}:
        return "queries changed"
    if errors:
        return f"{errors} call{'' if errors == 1 else 's'} failed last time"
    if not fired:
        # Either the description never works or the skill never loaded, and the
        # result can't say which.
        return "nothing fired last time"
    if saved_model != model:
        return f"last measured with {saved_model or 'the default model'}"
    if saved_runs < runs_per_query:
        return f"last measured with {saved_runs} run{'' if saved_runs == 1 else 's'} per query"
    return None


def main():
    parser = argparse.ArgumentParser(description="Run a trigger eval against a real skill")
    parser.add_argument("--eval-set", required=True, help="Path to eval set JSON file")
    parser.add_argument("--skill-path", required=True, help="Path to the skill directory under test")
    parser.add_argument(
        "--query",
        action="append",
        default=None,
        metavar="SUBSTRING",
        help="Only run queries whose text contains this substring (case-insensitive). "
             "Repeatable. The set's queries are unique (check-payload enforces it), so "
             "a specific enough substring selects exactly one — use it to iterate on a "
             "single query without re-running the whole set.",
    )
    parser.add_argument("--description", default=None, help="Override description to test")
    parser.add_argument("--num-workers", type=int, default=10, help="Parallel workers")
    parser.add_argument("--timeout", type=int, default=30, help="Per-query timeout (s)")
    parser.add_argument("--runs-per-query", type=int, default=3, help="Runs per query")
    parser.add_argument("--trigger-threshold", type=float, default=0.5, help="Trigger-rate threshold")
    parser.add_argument("--model", default=None, help="Model for claude -p (default: user's configured model)")
    parser.add_argument("--claude", default="claude", help="The claude executable to run")
    parser.add_argument("--stderr-log", default=None, help="File to append every claude -p stderr to")
    parser.add_argument(
        "--claude-flags",
        default="--disallowedTools|Bash Edit Write MultiEdit NotebookEdit Task",
        help="Pipe-separated extra flags passed to claude -p. Default forbids "
             "the doing-tools so the model must reach for a skill instead of "
             "executing the task directly (headless Claude otherwise just runs "
             "Bash and never invokes the Skill tool).",
    )
    parser.add_argument(
        "--due-against",
        type=Path,
        default=None,
        metavar="RESULT",
        help="Run nothing. Print why the saved RESULT no longer stands for this skill, "
             "or nothing when it does.",
    )
    parser.add_argument("--verbose", action="store_true", help="Print progress to stderr")
    args = parser.parse_args()

    eval_set = json.loads(Path(args.eval_set).read_text())

    # Optional query subset. Filter here, where the set is loaded, so the JSON
    # artifact records exactly which queries ran rather than implying the whole
    # set did. A no-match is an error, not an empty run: a typo'd substring must
    # not read as a clean pass over zero queries.
    if args.query:
        needles = [q.lower() for q in args.query]
        eval_set = [
            it for it in eval_set
            if any(n in it.get("query", "").lower() for n in needles)
        ]
        if not eval_set:
            print(
                f"Error: no queries in {args.eval_set} match {args.query!r}",
                file=sys.stderr,
            )
            sys.exit(1)

    skill_path = Path(args.skill_path)
    if not (skill_path / "SKILL.md").exists():
        print(f"Error: No SKILL.md found at {skill_path}", file=sys.stderr)
        sys.exit(1)

    name, original_description, _ = parse_skill_md(skill_path)
    description = args.description or original_description
    extra_flags = [f for f in args.claude_flags.split("|") if f != ""]

    if args.due_against:
        reason = due_reason(
            args.due_against, eval_set, description, args.model, args.runs_per_query
        )
        if reason:
            print(reason)
        return

    # An override is measured through its own probe, so only the shipped text
    # has to match what is installed.
    if args.description is None:
        mismatch = installed_mismatch(name, description)
        if mismatch:
            print(f"Error: {mismatch}", file=sys.stderr)
            sys.exit(1)

    if args.verbose:
        print(f"Evaluating (real skill): {description[:100]}", file=sys.stderr)

    output = run_eval(
        eval_set=eval_set,
        skill_name=name,
        description=description,
        num_workers=args.num_workers,
        timeout=args.timeout,
        extra_flags=extra_flags,
        stderr_log=args.stderr_log,
        runs_per_query=args.runs_per_query,
        trigger_threshold=args.trigger_threshold,
        model=args.model,
        # Only a description override needs a probe: the shipped text is already
        # live in ~/.claude/skills and can be measured where it sits.
        use_probe=args.description is not None,
        claude=args.claude,
    )

    if args.description is None:
        mismatch = installed_mismatch(name, description)
        if mismatch:
            print(f"Error: the skill changed during the run: {mismatch}", file=sys.stderr)
            sys.exit(1)

    if args.verbose:
        summary = output["summary"]
        print(f"Results: {summary['passed']}/{summary['total']} passed", file=sys.stderr)
        for r in output["results"]:
            status = "PASS" if r["pass"] else "FAIL"
            rate_str = f"{r['triggers']}/{r['runs']}"
            print(f"  [{status}] rate={rate_str} expected={r['should_trigger']}: {r['query'][:70]}", file=sys.stderr)

    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
