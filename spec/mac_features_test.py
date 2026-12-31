"""Regression tests for the feature flags `mac` accepts.

Each case runs the real `mac` from a throwaway copy of the tracked files, under
a temporary HOME, with every command that would change the machine replaced by a
stub that only logs its arguments. Nothing is installed. Stdlib only.

    python3 spec/mac_features_test.py -v
"""

import os
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEATURES = (
    "claude codex cursor ruby node python erlang elixir "
    "databases jira 1password gpg"
).split()

# What each feature leaves behind: Brewfile entries, asdf plugins, paths in HOME.
FOOTPRINT = {
    "claude": ['cask "claude-code@latest"', ".claude", ".mcp.json"],
    "codex": ['cask "codex"', ".codex"],
    "cursor": [".cursor"],
    "ruby": ["asdf:ruby"],
    "node": ["asdf:nodejs"],
    "python": ["asdf:python"],
    "erlang": ["asdf:erlang"],
    "elixir": ["asdf:elixir", 'brew "elixir-ls"', ".bin/elixir-ls-mcp"],
    "databases": ['brew "postgresql@17"', 'brew "valkey"'],
    "jira": ['tap "atlassian/acli"', 'brew "atlassian/acli/acli"'],
    "1password": ['cask "1password-cli"'],
    "gpg": ['cask "gpg-suite-no-mail"'],
}

LOG = 'printf "%s %s\\n" "$(basename "$0")" "$*" >> "$STUB_LOG"\n'
STUBS = {
    "brew": LOG + '[ "$1" = bundle ] && cat > "$STUB_BREWFILE"\nexit 0\n',
    "asdf": LOG + '[ "$1 $2" = "list all" ] && echo 1.2.3\nexit 0\n',
    "sysctl": "echo 8\n",
    "uname": "echo arm64\n",
    "pkgutil": "exit 0\n",
    **{name: LOG for name in ("gem", "bundle", "sudo", "curl", "softwareupdate", "zsh")},
}


class MacFeaturesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._pristine = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls._pristine.cleanup)
        cls.pristine = os.path.join(cls._pristine.name, "laptop")
        tracked = subprocess.run(
            ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.split("\0")
        for path in filter(None, tracked):
            source = os.path.join(ROOT, path)
            if not os.path.lexists(source):
                continue
            target = os.path.join(cls.pristine, path)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(source, target, follow_symlinks=False)
        subprocess.run(["git", "init", "-q", cls.pristine], check=True)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = os.path.join(tmp.name, "laptop")
        shutil.copytree(self.pristine, self.repo, symlinks=True)
        self.home = os.path.join(tmp.name, "home")
        self.stubs = os.path.join(tmp.name, "stubs")
        self.log = os.path.join(tmp.name, "log")
        self.brewfile_path = os.path.join(tmp.name, "Brewfile")
        os.mkdir(self.home)
        os.mkdir(self.stubs)
        for name, body in STUBS.items():
            self.stub(name, body)

    def stub(self, name, body="exit 0\n"):
        path = os.path.join(self.stubs, name)
        with open(path, "w") as f:
            f.write("#!/bin/sh\n" + body)
        os.chmod(path, 0o755)

    def mac(self, *args):
        return subprocess.run(
            ["sh", os.path.join(self.repo, "mac"), *args],
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,
            env={
                "HOME": self.home,
                "USER": "tester",
                "SHELL": "/bin/zsh",
                "PATH": f"{self.stubs}:/usr/bin:/bin",
                "STUB_LOG": self.log,
                "STUB_BREWFILE": self.brewfile_path,
            },
        )

    def run_ok(self, *args):
        result = self.mac(*args)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def assert_rejected(self, *args, message):
        result = self.mac(*args)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn(message, result.stderr)
        self.assertFalse(os.path.exists(self.log), "a command ran before the error")
        self.assertLessEqual(set(os.listdir(self.home)), {".laptop.conf"})

    def write_home(self, name, text):
        with open(os.path.join(self.home, name), "w") as f:
            f.write(text)

    def read(self, path):
        with open(path) as f:
            return f.read()

    def in_home(self, path):
        return os.path.lexists(os.path.join(self.home, path))

    def reset(self):
        shutil.rmtree(self.home)
        os.mkdir(self.home)
        for path in (self.log, self.brewfile_path):
            if os.path.exists(path):
                os.remove(path)

    def assert_set_up(self, expected):
        brewfile = self.read(self.brewfile_path)
        log = self.read(self.log)
        for feature, marks in FOOTPRINT.items():
            for mark in marks:
                if mark.startswith("asdf:"):
                    name = mark.removeprefix("asdf:")
                    present = f"asdf plugin add {name} " in log
                    self.assertEqual(f"asdf install {name} " in log, present, mark)
                elif mark.startswith("."):
                    present = self.in_home(mark)
                else:
                    present = mark in brewfile
                self.assertEqual(present, feature in expected, mark)
        self.assertEqual("brew tap atlassian/acli" in log, "jira" in expected)

    def installed_languages(self):
        return [
            line.split()[2]
            for line in self.read(self.log).splitlines()
            if line.startswith("asdf install ")
        ]

    def test_default_sets_up_every_feature(self):
        self.run_ok()
        brewfile = self.read(self.brewfile_path)
        for package in (
            "git", "claude-code@latest", "codex", "elixir-ls", "postgresql@17", "valkey",
            "atlassian/acli/acli", "1password-cli", "gpg-suite-no-mail",
        ):
            self.assertIn(f'"{package}"', brewfile)
        self.assertEqual(
            self.installed_languages(), ["ruby", "nodejs", "python", "erlang", "elixir"]
        )
        for path in (".claude/settings.json", ".mcp.json", ".codex/config.toml",
                     ".cursor/hooks.json", ".cursor/mcp.json", ".cursor/rules",
                     ".bin/elixir-ls-mcp"):
            self.assertTrue(self.in_home(path), path)

    def test_core_leaves_out_every_feature(self):
        self.run_ok("--features=core")
        brewfile = self.read(self.brewfile_path)
        self.assertIn('brew "git"', brewfile)
        self.assertIn('brew "ripgrep"', brewfile)
        for package in ("claude-code", "codex", "elixir-ls", "postgresql", "valkey",
                        "acli", "1password-cli", "gpg-suite"):
            self.assertNotIn(package, brewfile)
        self.assertEqual(self.installed_languages(), [])
        log = self.read(self.log)
        self.assertNotIn("acli", log)
        self.assertNotIn("gem ", log)
        for path in (".claude", ".mcp.json", ".codex", ".cursor", ".bin/elixir-ls-mcp"):
            self.assertFalse(self.in_home(path), path)
        self.assertTrue(self.in_home(".agents/skills"))
        self.assertTrue(self.in_home(".bin/srt"))

    def test_each_feature_can_be_skipped_alone(self):
        for feature in FEATURES:
            skipped = {feature, "elixir"} if feature == "erlang" else {feature}
            with self.subTest(feature=feature):
                self.reset()
                self.run_ok(*(f"--no-{name}" for name in skipped))
                self.assert_set_up(set(FEATURES) - skipped)

    def test_each_feature_can_be_set_up_alone(self):
        for feature in FEATURES:
            selected = {feature, "erlang"} if feature == "elixir" else {feature}
            with self.subTest(feature=feature):
                self.reset()
                self.run_ok("--features=" + ",".join(selected))
                self.assert_set_up(selected)

    def test_readme_documents_every_feature(self):
        readme = self.read(os.path.join(ROOT, "README.md"))
        table = readme.split("| Feature | What it covers |")[1].split("\n\n")[0]
        first_cells = "".join(row.split("|")[1] for row in table.splitlines()[2:])
        self.assertEqual(re.findall(r"`([^`]+)`", first_cells), FEATURES)

    def test_no_flag_subtracts_in_any_order(self):
        for args in (["--features=claude,codex", "--no-codex"],
                     ["--no-codex", "--features=claude,codex"]):
            with self.subTest(args=args):
                self.run_ok(*args)
                brewfile = self.read(self.brewfile_path)
                self.assertIn('cask "claude-code@latest"', brewfile)
                self.assertNotIn('cask "codex"', brewfile)

    def test_context_map_links_only_into_enabled_clients(self):
        with open(os.path.join(self.repo, ".agents", "CONTEXT.md"), "w") as f:
            f.write("# Map\n")
        self.run_ok("--features=claude")
        self.assertTrue(self.in_home(".agents/CONTEXT.md"))
        self.assertTrue(self.in_home(".claude/CONTEXT.md"))
        self.assertFalse(self.in_home(".codex"))
        self.assertFalse(self.in_home(".cursor"))

    def test_turbo_concurrency_survives_skipping_ruby(self):
        self.run_ok("--no-ruby")
        self.assertIn("TURBO_CONCURRENCY=8\n", self.read(os.path.join(self.home, ".zshrc")))

    def test_config_file_supplies_flags(self):
        self.write_home(".laptop.conf", "# work laptop\n\n  --no-codex\n--no-cursor")
        self.assertIn("from ~/.laptop.conf", self.run_ok())
        self.assertTrue(self.in_home(".claude"))
        self.assertFalse(self.in_home(".codex"))
        self.assertFalse(self.in_home(".cursor"))

    def test_command_line_replaces_config_file(self):
        self.write_home(".laptop.conf", "--no-codex\n")
        self.assertNotIn(".laptop.conf", self.run_ok("--no-cursor"))
        self.assertTrue(self.in_home(".codex"))
        self.assertFalse(self.in_home(".cursor"))

    def test_all_overrides_config_file(self):
        self.write_home(".laptop.conf", "--no-codex\n--no-ruby\n")
        self.run_ok("--features=all")
        self.assert_set_up(set(FEATURES))

    def test_config_file_allows_trailing_comments_and_crlf(self):
        self.write_home(".laptop.conf", "# work\r\n\r\n--no-codex # unused\r\n--no-cursor\r\n")
        self.run_ok()
        self.assert_set_up(set(FEATURES) - {"codex", "cursor"})

    def test_config_file_is_never_executed(self):
        self.write_home(".laptop.conf", "touch $HOME/pwned\n")
        self.assert_rejected(message="~/.laptop.conf")

    def test_config_file_takes_only_feature_flags(self):
        self.write_home(".laptop.conf", "--help\n")
        self.assert_rejected(message="--help")

    def test_local_customizations_can_ask_what_is_enabled(self):
        self.write_home(
            ".laptop.local",
            "if feature_enabled codex; then touch ~/codex-on; fi\n"
            "if feature_enabled claude; then touch ~/claude-on; fi\n"
            "if [ -L ~/.bin/trivy ]; then touch ~/ran-last; fi\n",
        )
        self.run_ok("--no-codex")
        self.assertTrue(self.in_home("ran-last"))
        self.assertTrue(self.in_home("claude-on"))
        self.assertFalse(self.in_home("codex-on"))

    def test_rejects_bad_flags_before_changing_anything(self):
        for arg, message in (
            ("--no-nope", "nope"),
            ("--no-", "Unknown feature"),
            ("--no-all", "all"),
            ("--no-core", "core"),
            ("--features=claude,nope", "nope"),
            ("--features=", "--features=core"),
            ("--features=,", "--features=core"),
            ("--features=\t", "--features=core"),
            ("--features=*", "*"),
            ("--features", "--features="),
            ("--no-codex cursor", "codex cursor"),
            ("--verbose", "--verbose"),
            ("codex", "codex"),
        ):
            with self.subTest(arg=arg):
                self.assert_rejected(arg, message=message)

    def test_elixir_needs_erlang(self):
        self.assert_rejected("--no-erlang", message="erlang")
        self.assert_rejected("--features=elixir", message="erlang")

    def test_warns_when_a_skipped_client_is_present(self):
        for client in ("claude", "codex", "cursor"):
            with self.subTest(client=client):
                self.reset()
                warning = f"policy in ~/.{client} is not set up"
                self.assertNotIn(warning, self.run_ok(f"--no-{client}"))
                os.mkdir(os.path.join(self.home, f".{client}"))
                self.assertIn(warning, self.run_ok(f"--no-{client}"))
        self.reset()
        self.stub("codex")
        self.assertIn("policy in ~/.codex", self.run_ok("--no-codex"))

    def test_skipping_keeps_what_an_earlier_run_set_up(self):
        self.run_ok()
        self.run_ok("--no-codex")
        self.assertTrue(self.in_home(".codex/config.toml"))

    def test_list_and_help_change_nothing(self):
        result = self.mac("--list-features")
        self.assertEqual((result.returncode, result.stdout.split()), (0, FEATURES))
        for flag in ("--help", "-h"):
            result = self.mac(flag)
            self.assertEqual(result.returncode, 0)
            self.assertIn("--no-", result.stdout)
        self.assertEqual(os.listdir(self.home), [])


if __name__ == "__main__":
    unittest.main()
