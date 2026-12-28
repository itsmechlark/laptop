"""Regression tests for `scripts/run-trigger-evals`, without a live model.

Each case runs the real script and engine from a throwaway repository, under a
temporary HOME, with `claude` replaced by a stub that answers from the query
text and logs its calls. No tokens are spent. Stdlib only, plus `jq`.

    python3 spec/trigger_evals_test.py -v
"""
# cspell:ignore killpg preexec

import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# What the stub does is decided by a word in the query: "fire" calls the skill
# named after it, "broken" fails the way a logged-out CLI does, "crash" exits
# with no output, "hang" never answers, "edit" rewrites alpha's description, "unterminated" ends
# without a newline and leaves a child holding the pipe, and anything else is
# answered in prose. STUB_MODE sets that word for every query.
CLAUDE_STUB = f"""#!{sys.executable}
import json, os, sys, time
from pathlib import Path

args = sys.argv[1:]
if args[:2] == ["auth", "status"]:
    print(json.dumps({{"loggedIn": True}}))
    sys.exit()
query = args[args.index("-p") + 1]
if query.startswith("reply with exactly"):
    print(json.dumps({{"result": "OK"}}))
    sys.exit()
with open(os.environ["STUB_LOG"], "a") as log:
    log.write(query + "\\n")

def emit(event):
    print(json.dumps(event), flush=True)

def stream(event):
    emit({{"type": "stream_event", "event": event}})

words = query.split()
mode = os.environ.get("STUB_MODE")
if mode:
    words = [mode]
if "edit" in words:
    skill = Path(os.environ["HOME"], ".claude", "skills", "alpha", "SKILL.md")
    skill.write_text(skill.read_text().replace("Handles", "Answers"))
if "crash" in words:
    sys.exit(1)
if "unterminated" in words:
    print(json.dumps({{"type": "result", "is_error": False, "result": "done"}}), end="", flush=True)
    os.system("sleep 5 &")
    sys.exit()
if "hang" in words:
    time.sleep(30)
if "broken" in words:
    emit({{"type": "assistant", "message": {{"content": [{{"type": "text", "text": "Not logged in"}}]}}}})
    emit({{"type": "result", "subtype": "success", "is_error": True, "result": "Not logged in"}})
    sys.exit(1)
if "fire" in words:
    stream({{"type": "content_block_start", "content_block": {{"type": "tool_use", "name": "Skill"}}}})
    skill = json.dumps({{"skill": words[words.index("fire") + 1]}})
    stream({{"type": "content_block_delta", "delta": {{"type": "input_json_delta", "partial_json": skill}}}})
    stream({{"type": "content_block_stop"}})
stream({{"type": "message_stop"}})
emit({{"type": "result", "subtype": "success", "is_error": False, "result": "done"}})
"""


class TriggerEvalsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.repo = base / "repo"
        self.results = self.repo / "artifacts" / "trigger-evals"
        self.stub_log = base / "claude.log"
        for path in ("run-trigger-evals", "lib/run_eval_local.py"):
            target = self.repo / "scripts" / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / "scripts" / path, target)
        (self.repo / "spec" / "trigger-evals").mkdir(parents=True)
        for name in ("alpha", "beta"):
            self.write_skill(name, f"Handles {name} requests.")
            self.write_set(name, {f"fire {name}": True, f"ignore {name}": False})

        home = base / "home"
        (home / ".claude").mkdir(parents=True)
        self.installed = home / ".claude" / "skills"
        self.installed.symlink_to(self.repo / "skills")

        stubs = base / "bin"
        stubs.mkdir()
        (stubs / "claude").write_text(CLAUDE_STUB)
        (stubs / "claude").chmod(0o755)
        self.env = {
            **{k: v for k, v in os.environ.items() if k != "CLAUDE_CONFIG_DIR"},
            "HOME": str(home),
            "PATH": f"{stubs}{os.pathsep}{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}",
            "STUB_LOG": str(self.stub_log),
            "RUNS_PER_QUERY": "1",
        }

    def write_skill(self, name, description, body="Body.", root=None):
        path = (root or self.repo / "skills") / name / "SKILL.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"---\nname: {name}\ndescription: {description}\n---\n\n{body}\n")

    def write_set(self, name, labels):
        path = self.repo / "spec" / "trigger-evals" / f"{name}.json"
        path.write_text(
            json.dumps([{"query": q, "should_trigger": t} for q, t in labels.items()])
        )

    def run_evals(self, *args, status=0, **env):
        result = subprocess.run(
            ["sh", str(self.repo / "scripts" / "run-trigger-evals"), *args],
            env={**self.env, **env},
            capture_output=True,
            text=True,
            timeout=60,
        )
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, status, output)
        return output

    def queries_sent(self):
        """The queries the stub answered since the last call."""
        if not self.stub_log.exists():
            return []
        queries = sorted(self.stub_log.read_text().splitlines())
        self.stub_log.unlink()
        return queries

    def measure_everything(self):
        self.run_evals()
        self.queries_sent()

    # ---- what --changed runs

    def test_without_the_option_every_set_runs_each_time(self):
        self.run_evals()
        self.assertEqual(len(self.queries_sent()), 4)
        self.run_evals()
        self.assertEqual(len(self.queries_sent()), 4)

    def test_changed_runs_a_set_that_was_never_measured(self):
        self.run_evals("alpha")
        self.queries_sent()
        self.run_evals("--changed")
        self.assertEqual(self.queries_sent(), ["fire beta", "ignore beta"])

    def test_changed_runs_nothing_when_every_result_is_current(self):
        self.measure_everything()
        self.assertIn("Nothing to run", self.run_evals("--changed"))
        self.assertEqual(self.queries_sent(), [])

    def test_changed_runs_a_set_once_after_its_description_changes(self):
        self.measure_everything()
        self.write_skill("alpha", "Handles alpha requests, and only those.")
        self.assertIn("description changed", self.run_evals("--changed"))
        self.assertEqual(self.queries_sent(), ["fire alpha", "ignore alpha"])
        self.run_evals("--changed")
        self.assertEqual(self.queries_sent(), [])

    def test_changed_ignores_an_edit_to_the_skill_body(self):
        self.measure_everything()
        self.write_skill("alpha", "Handles alpha requests.", body="A new body.")
        self.run_evals("--changed")
        self.assertEqual(self.queries_sent(), [])

    def test_changed_ignores_the_order_of_the_queries(self):
        self.measure_everything()
        self.write_set("alpha", {"ignore alpha": False, "fire alpha": True})
        self.run_evals("--changed")
        self.assertEqual(self.queries_sent(), [])

    def test_changed_runs_a_set_whose_queries_or_labels_changed(self):
        for labels in (
            {"fire alpha": True, "ignore alpha": False, "ignore this too": False},
            {"fire alpha": True},
            {"fire alpha": False, "ignore alpha": True},
        ):
            with self.subTest(labels=labels):
                self.write_set("alpha", {"fire alpha": True, "ignore alpha": False})
                self.measure_everything()
                self.write_set("alpha", labels)
                self.assertIn("queries changed", self.run_evals("--changed"))
                self.assertEqual(self.queries_sent(), sorted(labels))

    def test_changed_looks_only_at_the_named_sets(self):
        self.run_evals("--changed", "beta")
        self.assertEqual(self.queries_sent(), ["fire beta", "ignore beta"])

    # ---- which results count as measured

    def test_a_cheaper_run_does_not_count(self):
        self.run_evals("alpha", EVAL_MODEL="haiku")
        self.assertIn("measured with haiku", self.run_evals("--list", "alpha"))
        self.run_evals("alpha")
        self.assertIn("1 run", self.run_evals("--list", "alpha", RUNS_PER_QUERY="3"))

    def test_more_runs_than_asked_for_count(self):
        self.run_evals("alpha", RUNS_PER_QUERY="2")
        self.assertIn("Nothing to run", self.run_evals("--list", "alpha"))

    def test_a_result_from_an_older_runner_does_not_count(self):
        self.measure_everything()
        path = self.results / "alpha.json"
        saved = json.loads(path.read_text())
        del saved["mechanism"], saved["summary"]["errors"]
        path.write_text(json.dumps(saved))
        self.assertIn("older runner", self.run_evals("--list"))

    def test_an_unreadable_result_does_not_count(self):
        self.measure_everything()
        for text in ("", "{", "[]", '{"mechanism": "installed-skill", "summary": null}'):
            with self.subTest(text=text):
                (self.results / "alpha.json").write_text(text)
                self.assertRegex(self.run_evals("--list"), r"alpha +last result")

    def test_failed_calls_are_reported_and_leave_the_set_due(self):
        for failure in ("broken", "crash", "hang"):
            with self.subTest(failure=failure):
                self.write_set("alpha", {"fire alpha": True, f"{failure} alpha": False})
                output = self.run_evals("alpha", status=1, QUERY_TIMEOUT="2")
                self.assertIn("1 of 2 calls failed", output)
                self.assertIn("1 call failed", self.run_evals("--list", "alpha"))

    def test_a_failed_call_leaves_its_reason_in_the_log(self):
        self.write_set("alpha", {"fire alpha": True, "broken alpha": False})
        self.run_evals("alpha", status=1)
        self.assertIn("Not logged in", (self.results / "alpha.stderr.log").read_text())

    def test_a_set_where_nothing_fired_does_not_count(self):
        self.write_set("alpha", {"say hello": True, "ignore alpha": False})
        self.assertIn("NULL RESULT", self.run_evals("alpha", status=1))
        self.assertIn("nothing fired last time", self.run_evals("--list", "alpha"))
        # Another set firing in the same run doesn't vouch for this one.
        self.run_evals()
        self.assertIn("nothing fired last time", self.run_evals("--list"))

    def test_a_result_that_stands_is_not_replaced_by_one_that_does_not(self):
        labels = {"fire alpha": True, "ignore alpha": False}
        self.write_set("alpha", labels)
        self.env["RUNS_PER_QUERY"] = "3"
        self.run_evals("alpha")
        good = (self.results / "alpha.json").read_text()
        for name, status, env in (
            ("another model", 0, {"EVAL_MODEL": "haiku"}),
            ("fewer runs", 0, {"RUNS_PER_QUERY": "1"}),
            ("failed calls", 1, {"STUB_MODE": "crash"}),
            ("nothing fired", 1, {"STUB_MODE": "silent"}),
        ):
            with self.subTest(name):
                self.assertIn("kept the last result", self.run_evals("alpha", status=status, **env))
                self.assertEqual((self.results / "alpha.json").read_text(), good)
                self.assertTrue((self.results / "alpha.other.json").exists())
                self.assertIn("Nothing to run", self.run_evals("--list", "alpha"))

    def test_a_newer_result_replaces_one_that_stands(self):
        self.env["RUNS_PER_QUERY"] = "3"
        self.run_evals("alpha")
        self.run_evals("alpha", RUNS_PER_QUERY="4")
        saved = json.loads((self.results / "alpha.json").read_text())
        self.assertEqual(saved["runs_per_query"], 4)

    def test_a_description_edited_during_the_run_is_refused(self):
        self.write_set("alpha", {"fire alpha": True, "edit alpha": False})
        self.assertIn("changed during the run", self.run_evals("alpha", status=1))
        self.assertIn("never measured", self.run_evals("--list", "alpha"))

    def test_changed_sees_an_edit_anywhere_in_a_multi_line_description(self):
        for form in (
            "Handles alpha\n  requests, {}.",
            "\n  Handles alpha requests, {}.",
            '"Handles alpha\n  requests, {}."',
            ">\n  Handles alpha.\n\n  And {}.",
            "|+\n  Handles alpha, {}.",
            ">2\n  Handles alpha, {}.",
            "> # why\n  Handles alpha, {}.",
            "|\n Handles alpha, {}.",
        ):
            with self.subTest(form=form):
                self.write_skill("alpha", form.format("today"))
                self.measure_everything()
                self.write_skill("alpha", form.format("tomorrow"))
                self.assertIn("description changed", self.run_evals("--list"))

    def test_a_set_that_cannot_run_keeps_its_last_result(self):
        self.measure_everything()
        before = (self.results / "alpha.json").read_text()
        self.installed.unlink()
        self.assertIn("not installed", self.run_evals("alpha", status=1))
        self.assertEqual((self.results / "alpha.json").read_text(), before)

    def test_an_interrupted_run_stops_at_once_and_resumes_at_the_unfinished_set(self):
        self.write_set("beta", {"fire beta": True, "hang beta": False})
        with subprocess.Popen(
            ["sh", str(self.repo / "scripts" / "run-trigger-evals"), "--changed"],
            env={**self.env, "RUNS_PER_QUERY": "20"},
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
            # A shell starts background jobs with SIGINT ignored, and that is inherited.
            preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL),
        ) as process:
            deadline = time.time() + 30
            while "hang beta" not in (self.stub_log.read_text() if self.stub_log.exists() else ""):
                self.assertLess(time.time(), deadline, "beta never started")
                time.sleep(0.1)
            os.killpg(process.pid, signal.SIGINT)
            try:
                process.wait(timeout=10)
            finally:
                if process.poll() is None:
                    os.killpg(process.pid, signal.SIGKILL)
        output = self.run_evals("--list", RUNS_PER_QUERY="20")
        self.assertRegex(output, r"beta +never measured")
        self.assertNotIn("alpha", output)

    def test_a_description_that_is_not_the_installed_one_is_refused(self):
        self.installed.unlink()
        self.write_skill("alpha", "What main still says.", root=self.installed)
        self.assertIn("differs from the installed", self.run_evals("alpha", status=1))
        self.assertEqual(self.queries_sent(), [])

    def test_an_answer_with_no_final_newline_is_not_a_failed_call(self):
        self.write_set("alpha", {"fire alpha": True, "unterminated alpha": False})
        self.run_evals("alpha")
        self.assertIn("Nothing to run", self.run_evals("--list", "alpha"))

    # ---- --list, and arguments

    def test_list_names_each_due_set_and_runs_nothing(self):
        self.run_evals("alpha")
        self.queries_sent()
        no_claude = self.env["PATH"].split(os.pathsep, 1)[1]
        output = self.run_evals("--list", PATH=no_claude, RUNS_PER_QUERY="1")
        self.assertRegex(output, r"beta +never measured")
        self.assertNotIn("alpha", output)
        self.assertIn("2 calls", output)
        self.assertEqual(self.queries_sent(), [])

    def test_a_query_filter_cannot_be_combined_with_changed(self):
        for option in ("--changed", "--list"):
            with self.subTest(option=option):
                self.assertIn("EVAL_QUERY", self.run_evals(option, status=1, EVAL_QUERY="fire"))

    def test_a_filtered_run_leaves_the_full_result_alone(self):
        self.run_evals("alpha", EVAL_QUERY="fire")
        self.assertIn("never measured", self.run_evals("--list", "alpha"))

    def test_a_mistyped_option_or_name_stops_before_any_call(self):
        self.assertIn("unknown option", self.run_evals("--change", status=1))
        self.assertIn("no eval set", self.run_evals("alpha", "gamma", status=1))
        self.assertIn("empty set name", self.run_evals("", status=1))
        self.assertIn("empty set name", self.run_evals("--changed", "", status=1))
        self.assertEqual(self.queries_sent(), [])


if __name__ == "__main__":
    unittest.main()
