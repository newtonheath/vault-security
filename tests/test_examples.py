"""Test the runnable examples and guides without real credentials."""

import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import unquote, urlsplit
import warnings


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = {
    "token_reader.py": ROOT / "demo/scripts/token_reader.py",
    "bw_run.py": ROOT / "demo/config/tokens/bw_run.py",
}


def load_example(name):
    """Load the actual demo file without running its command-line entry point."""
    return runpy.run_path(str(EXAMPLES[name]), run_name="guide_example")


class TokenReaderTests(unittest.TestCase):
    def setUp(self):
        self.reader = load_example("token_reader.py")["get_token"]
        environment = patch.dict(os.environ, {}, clear=True)
        environment.start()
        self.addCleanup(environment.stop)

    def test_environment_fallback_warns_without_disclosing_token(self):
        os.environ["JIRA_TOKEN"] = "fake-env-token"
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            self.assertEqual(self.reader("JIRA_TOKEN"), "fake-env-token")
        self.assertEqual(len(caught), 1)
        self.assertNotIn("fake-env-token", str(caught[0].message))

    def test_missing_secret_fails(self):
        with self.assertRaises(RuntimeError):
            self.reader("JIRA_TOKEN")

    def test_missing_cli_falls_back(self):
        os.environ.update(JIRA_TOKEN="fake-env-token", JIRA_TOKEN_OP_REF="op://v/i/f")
        with patch("shutil.which", return_value=None), self.assertWarns(UserWarning):
            self.assertEqual(self.reader("JIRA_TOKEN"), "fake-env-token")

    def test_each_provider_precedes_environment(self):
        for suffix, executable, reference in (
            ("BW_ITEM", "bw", "11111111-1111-4111-8111-111111111111"),
            ("OP_REF", "op", "op://v/i/f"),
        ):
            with self.subTest(provider=executable), patch.dict(
                os.environ,
                {"JIRA_TOKEN": "fake-env-token", f"JIRA_TOKEN_{suffix}": reference},
                clear=True,
            ), patch("shutil.which", return_value=f"/fake/{executable}"), patch(
                "subprocess.run",
                return_value=subprocess.CompletedProcess([], 0, "fake-vault-token\n"),
            ) as run:
                self.assertEqual(self.reader("JIRA_TOKEN"), "fake-vault-token")
                self.assertEqual(run.call_args.args[0][0], f"/fake/{executable}")
                self.assertNotIn("fake-env-token", run.call_args.args[0])

    def test_auth_failure_never_falls_back(self):
        os.environ.update(JIRA_TOKEN="fake-env-token", JIRA_TOKEN_OP_REF="op://v/i/f")
        with patch("shutil.which", return_value="/fake/op"), patch(
            "subprocess.run", side_effect=subprocess.CalledProcessError(1, ["op"])
        ), self.assertRaises(RuntimeError):
            self.reader("JIRA_TOKEN")

    def test_empty_vault_value_fails(self):
        os.environ.update(JIRA_TOKEN="fake-env-token", JIRA_TOKEN_OP_REF="op://v/i/f")
        with patch("shutil.which", return_value="/fake/op"), patch(
            "subprocess.run", return_value=subprocess.CompletedProcess([], 0, "\n")
        ), self.assertRaises(RuntimeError):
            self.reader("JIRA_TOKEN")

    def test_two_configured_providers_fail(self):
        os.environ.update(JIRA_TOKEN_BW_ITEM="id", JIRA_TOKEN_OP_REF="op://v/i/f")
        with self.assertRaises(RuntimeError):
            self.reader("JIRA_TOKEN")

    def test_timeout_never_falls_back(self):
        os.environ.update(JIRA_TOKEN="fake-env-token", JIRA_TOKEN_OP_REF="op://v/i/f")
        with patch("shutil.which", return_value="/fake/op"), patch(
            "subprocess.run", side_effect=subprocess.TimeoutExpired(["op"], 120)
        ), self.assertRaises(RuntimeError):
            self.reader("JIRA_TOKEN")


class BitwardenLauncherTests(unittest.TestCase):
    def setUp(self):
        self.launcher = load_example("bw_run.py")
        self.item = "11111111-1111-4111-8111-111111111111"

    def test_reference_parsing(self):
        with patch("pathlib.Path.read_text", return_value=f"# comment\n\nJIRA_TOKEN={self.item}\n"):
            self.assertEqual(
                self.launcher["read_refs"]("unused"),
                {"JIRA_TOKEN": self.item},
            )

    def test_invalid_reference_files(self):
        for contents in (
            "",
            f"PATH={self.item}",
            f"JIRA_TOKEN={self.item}\nJIRA_TOKEN={self.item}",
            "JIRA_TOKEN=not-a-uuid",
            f"export JIRA_TOKEN={self.item}",
            "JIRA_TOKEN=$(touch /must-not-be-executed)",
        ):
            with self.subTest(contents=contents), patch(
                "pathlib.Path.read_text", return_value=contents
            ), self.assertRaises(ValueError):
                self.launcher["read_refs"]("unused")

    def test_launch_removes_vault_credentials_preserves_parent(self):
        credentials = {
            "BW_SESSION": "fake-session",
            "BW_CLIENTID": "fake-id",
            "BW_CLIENTSECRET": "fake-secret",
            "BW_PASSWORD": "fake-password",
        }
        with patch.dict(os.environ, {**credentials, "PATH": "/fake"}, clear=True), patch(
            "sys.argv", ["bw_run.py", "refs", "--", "app", "arg with spaces"]
        ), patch("pathlib.Path.read_text", return_value=f"JIRA_TOKEN={self.item}"), patch(
            "shutil.which", return_value="/fake/bw"
        ), patch(
            "subprocess.run",
            return_value=subprocess.CompletedProcess([], 0, "fake-token\n"),
        ), patch("os.execvpe", side_effect=SystemExit(0)) as execute:
            with self.assertRaises(SystemExit):
                self.launcher["main"]()
            command, arguments, child_env = execute.call_args.args
            self.assertEqual(command, "app")
            self.assertEqual(arguments, ["app", "arg with spaces"])
            self.assertEqual(child_env["JIRA_TOKEN"], "fake-token")
            for name, value in credentials.items():
                self.assertNotIn(name, child_env)
                self.assertEqual(os.environ[name], value)

    def test_failed_retrieval_prevents_launch(self):
        with patch.dict(os.environ, {"BW_SESSION": "fake-session"}, clear=True), patch(
            "sys.argv", ["bw_run.py", "refs", "--", "app"]
        ), patch("pathlib.Path.read_text", return_value=f"JIRA_TOKEN={self.item}"), patch(
            "shutil.which", return_value="/fake/bw"
        ), patch(
            "subprocess.run", side_effect=subprocess.CalledProcessError(1, ["bw"])
        ), patch("os.execvpe") as execute:
            with self.assertRaises(subprocess.CalledProcessError):
                self.launcher["main"]()
            execute.assert_not_called()

    def test_empty_token_prevents_launch(self):
        with patch.dict(os.environ, {"BW_SESSION": "fake-session"}, clear=True), patch(
            "sys.argv", ["bw_run.py", "refs", "--", "app"]
        ), patch("pathlib.Path.read_text", return_value=f"JIRA_TOKEN={self.item}"), patch(
            "shutil.which", return_value="/fake/bw"
        ), patch(
            "subprocess.run", return_value=subprocess.CompletedProcess([], 0, "\n")
        ), patch("os.execvpe") as execute:
            with self.assertRaises(ValueError):
                self.launcher["main"]()
            execute.assert_not_called()


class GuideSyntaxTests(unittest.TestCase):
    def test_shell_blocks_parse(self):
        # Syntax-check only: never execute installation or credential commands.
        blocks = []
        for guide in ROOT.rglob("*.md"):
            blocks.extend(re.findall(
                r"^```(sh|bash|zsh)\n(.*?)^```", guide.read_text(), re.M | re.S
            ))
        for script in ROOT.rglob("*.sh"):
            blocks.append(("sh", script.read_text()))
        self.assertTrue(blocks)
        for number, (language, code) in enumerate(blocks, 1):
            shells = ("bash", "zsh") if language == "sh" else (language,)
            for shell in shells:
                if not shutil.which(shell):
                    self.skipTest(f"{shell} is not installed")
                with self.subTest(block=number, shell=shell):
                    checked = subprocess.run(
                        [shell, "-n"], input=code, text=True, capture_output=True
                    )
                    self.assertEqual(checked.returncode, 0, checked.stderr)

    def test_python_blocks_compile(self):
        blocks = []
        for guide in ROOT.rglob("*.md"):
            blocks.extend(re.findall(r"^```python\n(.*?)^```", guide.read_text(), re.M | re.S))
        self.assertTrue(blocks)
        for number, code in enumerate(blocks, 1):
            with self.subTest(block=number):
                compile(code, f"python block {number}", "exec")

    def test_no_trailing_whitespace_or_unclosed_fences(self):
        for guide in ROOT.rglob("*.md"):
            text = guide.read_text()
            self.assertEqual(len(re.findall(r"^```", text, re.M)) % 2, 0, str(guide))
            for number, line in enumerate(text.splitlines(), 1):
                self.assertEqual(line, line.rstrip(), f"{guide}:{number}: trailing whitespace")

    def test_local_links_exist(self):
        for guide in ROOT.rglob("*.md"):
            for destination in re.findall(r"\[[^\]]*\]\(([^)]+)\)", guide.read_text()):
                target = urlsplit(destination)
                if target.scheme:
                    continue
                with self.subTest(guide=guide, destination=destination):
                    linked = guide.parent / unquote(target.path) if target.path else guide
                    self.assertTrue(linked.exists())
                    if target.fragment and linked.suffix == ".md":
                        headings = re.findall(r"^#+ (.+)$", linked.read_text(), re.M)
                        anchors = {
                            re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")
                            for heading in headings
                        }
                        self.assertIn(unquote(target.fragment), anchors)

    def test_entry_points_exist(self):
        for path in (
            "docs/vault-setup.md", "docs/vaults/bitwarden.md",
            "docs/vaults/1password.md", "docs/ssh.md", "docs/api-tokens.md",
            "docs/using-tokens.md", "docs/python.md", "docs/security-checklist.md",
            "demo/README.md", "demo/scripts/report_env.py", "demo/scripts/report_direct.py",
            "demo/config/tokens/functions.sh",
        ):
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).is_file())


class DemoTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.environment = {"PATH": str(self.directory), "HOME": str(self.directory)}

    def run_demo(self, script, **variables):
        # An isolated PATH prevents tests from reaching installed vault CLIs.
        return subprocess.run(
            [sys.executable, "-B", str(ROOT / "demo/scripts" / script)],
            env={**self.environment, **variables}, text=True, capture_output=True,
        )

    def fake_cli(self, name, exit_code=0):
        script = self.directory / name
        script.write_text(f"#!/bin/sh\nprintf '%s\\n' 'fake-vault-token'\nexit {exit_code}\n")
        script.chmod(0o700)

    def test_environment_demo_never_prints_value(self):
        response = self.run_demo("report_env.py", DEMO_TOKEN="fake-env-token")
        self.assertEqual(response.returncode, 0, response.stderr)
        self.assertIn("DEMO_TOKEN: present", response.stdout)
        self.assertNotIn("fake-env-token", response.stdout + response.stderr)

    def test_missing_environment_token_fails(self):
        response = self.run_demo("report_env.py")
        self.assertNotEqual(response.returncode, 0)
        self.assertIn("DEMO_TOKEN: missing", response.stdout)

    def test_direct_demo_warns_on_environment(self):
        response = self.run_demo("report_direct.py", DEMO_TOKEN="fake-env-token")
        self.assertEqual(response.returncode, 0, response.stderr)
        self.assertIn("from the environment", response.stderr)
        self.assertNotIn("fake-env-token", response.stdout + response.stderr)

    def test_direct_demo_uses_each_fake_vault(self):
        for cli, suffix, reference in (
            ("bw", "BW_ITEM", "11111111-1111-4111-8111-111111111111"),
            ("op", "OP_REF", "op://Demo/demo-token/credential"),
        ):
            self.fake_cli(cli)
            response = self.run_demo("report_direct.py", **{f"DEMO_TOKEN_{suffix}": reference})
            with self.subTest(cli=cli):
                self.assertEqual(response.returncode, 0, response.stderr)
                self.assertNotIn("fake-vault-token", response.stdout + response.stderr)
                self.assertNotIn("from the environment", response.stderr)

    def test_vault_failure_does_not_use_environment(self):
        self.fake_cli("op", exit_code=1)
        response = self.run_demo(
            "report_direct.py", DEMO_TOKEN="fake-env-token",
            DEMO_TOKEN_OP_REF="op://Demo/demo-token/credential",
        )
        self.assertNotEqual(response.returncode, 0)
        self.assertIn("Vault retrieval failed for DEMO_TOKEN", response.stderr)
        self.assertNotIn("fake-env-token", response.stdout + response.stderr)
        self.assertNotIn("fake-vault-token", response.stdout + response.stderr)

    def test_bitwarden_injection_end_to_end(self):
        self.fake_cli("bw")
        for file, extra in (("report", "missing"), ("reporting", "present")):
            response = subprocess.run(
                [
                    sys.executable, "-B", str(EXAMPLES["bw_run.py"]),
                    str(ROOT / f"demo/config/tokens/{file}.bw.env"), "--",
                    sys.executable, "-B", str(ROOT / "demo/scripts/report_env.py"),
                ],
                env={**self.environment, "BW_SESSION": "fake-session"},
                text=True, capture_output=True,
            )
            with self.subTest(file=file):
                self.assertEqual(response.returncode, 0, response.stderr)
                self.assertIn("DEMO_TOKEN: present", response.stdout)
                self.assertIn(f"DEMO_EXTRA_TOKEN: {extra}", response.stdout)
                self.assertNotIn("fake-vault-token", response.stdout + response.stderr)

    def test_cleanup_preserves_parent_and_removes_child_tokens(self):
        helper = ROOT / "demo/config/tokens/functions.sh"
        probe = (
            'import os; assert "DEMO_TOKEN" not in os.environ; '
            'assert "DEMO_EXTRA_TOKEN" not in os.environ'
        )
        code = (
            'source "$1"\nwithout_tokens "$2" -c "$3"\n'
            '[ "$?" -eq 0 ] || exit 1\n[ "$DEMO_TOKEN" = "fake-parent-token" ]\n'
        )
        for shell in ("bash", "zsh"):
            executable = shutil.which(shell)
            if not executable:
                continue
            response = subprocess.run(
                [executable, "-c", code, "test", str(helper), sys.executable, probe],
                env={
                    **self.environment, "PATH": "/usr/bin:/bin",
                    "DEMO_TOKEN": "fake-parent-token", "DEMO_EXTRA_TOKEN": "fake-extra",
                },
                text=True, capture_output=True,
            )
            with self.subTest(shell=shell):
                self.assertEqual(response.returncode, 0, response.stderr)


if __name__ == "__main__":
    unittest.main()
