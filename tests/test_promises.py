"""What the README and the catalog disclosure promise, checked by running the plugin."""
import json
import subprocess
import sys
import unittest

from _load import ROOT, load_plugin

P = load_plugin()

# Runs in a fresh interpreter so the audit hook sees only the plugin: import, register, every tool,
# the setup command. Prints each file opened under any folder and each network or process event.
PROBE = r"""
import json, os, sys
root = sys.argv[1]
sys.path.insert(0, os.path.join(root, "tests"))
import argparse, importlib.util, ipaddress, math, pathlib, re, shlex, urllib.parse
seen = []
def hook(event, args):
    if event == "open":
        path = str(args[0])
        if not path.endswith((".py", ".pyc")):
            seen.append(["open", os.path.relpath(path, root), str(args[1])])
    elif event.startswith(("socket.", "subprocess.", "os.system", "os.exec", "os.spawn", "os.posix_spawn",
                           "os.remove", "os.rename", "os.mkdir", "urllib.")):
        seen.append([event])
sys.addaudithook(hook)
from _load import load_plugin
P = load_plugin()
class Ctx:
    def register_tool(self, **kw): pass
    def register_skill(self, *a, **kw): pass
    def register_command(self, *a, **kw): pass
    def register_cli_command(self, **kw): pass
P.register(Ctx())
P.tools.split({"days_per_week": 3, "equipment": "full_gym"})
P.tools.macros({})
P.tools.cardio({"modality": "rower", "weight_kg": 80, "duration_minutes": 30, "intensity": "low"})
P.setup.slash("https://my-coach.example.com")
print(json.dumps(seen))
"""


class Disclosure(unittest.TestCase):
    def test_the_health_questions_are_only_promised_where_they_are_asked(self):
        for path in subprocess.run(["git", "ls-files", "*.md", "*.json", "*.yaml", "*.py"], cwd=ROOT, text=True,
                                   capture_output=True, check=True).stdout.split():
            if "tests/" in path or path == "CHANGELOG.md":
                continue
            text = (ROOT / path).read_text(encoding="utf-8")
            self.assertNotRegex(text, r"health questions asked first|the health questions first|asks five health questions first", path)

    def test_an_address_with_an_empty_login_query_or_fragment_is_refused(self):
        for raw in ("https://@coach.example.com", "https://:@coach.example.com", "https://coach.example.com?", "https://coach.example.com/#",
                    "https://coach.example.com/?"):
            self.assertIn("no login, ? or # parts", P.setup.slash(raw), raw)
        self.assertIn("--url https://coach.example.com/mcp", P.setup.slash("https://coach.example.com/some/path"))

    def test_only_its_own_skill_files_are_opened_and_nothing_goes_out(self):
        out = subprocess.run([sys.executable, "-B", "-c", PROBE, str(ROOT)], capture_output=True, text=True,
                             check=True).stdout
        events = json.loads(out)
        # urllib.parse raises no audit event; anything listed here is a real file, socket or process.
        self.assertEqual(sorted({e[1].replace("\\", "/") for e in events if e[0] == "open"}),
                         sorted(f"skills/{name}/SKILL.md" for name in P.SKILLS))
        self.assertTrue(all(e[2] in ("r", "None") for e in events if e[0] == "open"), events)
        self.assertEqual([e for e in events if e[0] != "open"], [])


class Setup(unittest.TestCase):
    def test_the_command_that_marks_the_server_untrusted_is_printed(self):
        out = P.setup.render("https://my-coach.example.com", "coach2")
        self.assertIn("hermes config set mcp_servers.coach2.trust untrusted\n", out)

    def test_blanks_or_other_scripts_anywhere_in_the_address_are_refused(self):
        for raw in ("https://my-coach.example.com/a b", "https://my-coach.example.com/\u00e9"):
            with self.assertRaisesRegex(ValueError, "does not look like a web address", msg=repr(raw)):
                P.setup.render(raw)

    def test_port_zero_is_refused_not_dropped(self):
        out = P.setup.slash("https://my-coach.example.com:0")
        self.assertIn("port number is not valid", out)
        self.assertNotIn("hermes mcp add", out)

    def test_does_not_promise_that_reads_run_unasked(self):
        # Hermes 1.1.1 asks before every call on an untrusted server, reads included.
        out = P.setup.slash("https://my-coach.example.com")
        self.assertNotIn("Reads run on their own", out)
        self.assertIn("ask before reads too", " ".join(out.split()))
        for name in ("coach-desk", "my-plan"):
            self.assertIn("reads included", (ROOT / "skills" / name / "SKILL.md").read_text(), name)
        readme = (ROOT / "README.md").read_text()
        self.assertNotIn("reads run on their own,", readme)
        self.assertNotIn("the app's server refuses it", readme)


if __name__ == "__main__":
    unittest.main()
