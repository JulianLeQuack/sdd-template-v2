import os
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import flow as f
from scripts import bootstrap as b


class Contracts(unittest.TestCase):
    def setUp(self):
        self.release = json.loads(Path("examples/release.json").read_text())
        self.feature = self.release["features"][0]

    def test_release(self):
        f.validate(self.release)
        for key in ["criteria", "failure", "scope", "title"]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                f.validate(dict(self.release, features=[dict(self.feature, **{key: ""})]))
        for slug in ["../secret", "a;ls", "a/b", ""]:
            with self.assertRaises(ValueError):
                f.validate(dict(self.release, features=[dict(self.feature, id=slug)]))
        with self.assertRaises(ValueError):
            f.validate(dict(self.release, features=[self.feature] * 2))
        with self.assertRaises(ValueError):
            f.validate(dict(self.release, features=[dict(self.feature, size="M", plan=[])]))

    def test_identity(self):
        self.assertEqual(f.digest(self.feature), f.digest(dict(reversed(list(self.feature.items())))))
        self.assertNotEqual(f.digest(self.feature), f.digest(dict(self.feature, title="Changed")))

    def test_ci(self):
        def run(name, result="success", app="github-actions", idx=1):
            return dict(name=name, conclusion=result, app=dict(slug=app), id=idx)
        green = [run(name) for name in f.CHECKS]
        self.assertEqual(f.ci(green), "review")
        self.assertEqual(f.ci(green[:-1]), "wait")
        self.assertEqual(f.ci([run(n, app="other") for n in f.CHECKS]), "wait")
        for value in [None, "skipped", "cancelled"]:
            self.assertEqual(f.ci(green + [run("check", value, idx=2)]), "wait")
        self.assertEqual(f.ci(green + [run("check", "failure", idx=2)]), "fix")

    def test_protected(self):
        for path in [".github/workflows/test.yml", "scripts/flow.py", "AGENTS.md",
                     ".gitmodules", ".codex/config.toml", "specs/x/spec.md", "release.json",
                     "Makefile", "prompts/REVIEW.md", ".env", "tests/test_flow.py"]:
            self.assertTrue(f.protected(path), path)
        self.assertFalse(f.protected("src/main.py"))

    def test_review(self):
        self.assertEqual(f.verdict("PASS\nA1 tested"), "PASS")
        for bad in ["", "PASS but", "APPROVE", "please PASS", "PASS" + "x"*5000]:
            with self.assertRaises(ValueError):
                f.verdict(bad)

    def test_replay(self):
        comments = [{"user":{"login":f.REVIEWER}, "body":f.marker("fix","abc")}]
        self.assertTrue(f.seen(comments, "fix", "abc"))
        self.assertFalse(f.seen(comments, "fix", "def"))
        comments[0]["user"]["login"]="outsider"
        self.assertFalse(f.seen(comments, "fix", "abc"))

    @patch.dict(os.environ, SDD_REVIEW_APP_ID="76543")
    def test_bootstrap(self):
        rules = b.rules()
        self.assertEqual(rules["conditions"]["ref_name"]["include"], ["~DEFAULT_BRANCH"])
        checks = next(r["parameters"] for r in rules["rules"] if r["type"] == "required_status_checks")
        self.assertEqual({c["context"] for c in checks["required_status_checks"]},
                         set(f.CHECKS) | {"claude-review"})
        with patch.object(b, "api", return_value={"permissions": {"admin": False}}) as api:
            with self.assertRaises(RuntimeError):
                b.setup("me/project", True)
            self.assertEqual(api.call_count, 1)
        with patch.object(b, "api", side_effect=[{"permissions": {"admin": True}}, []]) as api:
            b.setup("me/project", False)
            self.assertTrue(all(call.args[0] == "GET" for call in api.call_args_list))

    def test_handoff(self):
        for path in ["CLAUDE.md", "AGENTS.md", "prompts/CODEX_HANDOFF.md",
                     "prompts/REVIEW.md", "docs/CLAUDE_BRIEFING.md", "README.md"]:
            self.assertGreater(len(Path(path).read_text()), 250)
        workflow = Path(".github/workflows/ci.yml").read_text()
        self.assertNotIn("secrets.", workflow)
        for path in Path(".github/workflows").glob("*.yml"):
            for line in path.read_text().splitlines():
                if line.strip().startswith(("uses:", "- uses:")):
                    self.assertRegex(line, r"@[a-f0-9]{40}\b")

    def test_cloud_only(self):
        w = Path(".github/workflows/ci.yml").read_text()
        for word in ["ubuntu-24.04", "upload-artifact@", "if: always()", "screenshots", "browser"]:
            self.assertIn(word, w)
        ui = Path("scripts/browser.mjs").read_text()
        for word in ["desktop", "mobile", "screenshot", "GITHUB_ACTIONS"]:
            self.assertIn(word, ui)
        self.assertNotIn("self-hosted", w)

    def test_loop(self):
        for state, result in [("failure", "fix"), ("success", "review"),
                              ("cancelled", "wait"), ("timed_out", "wait")]:
            self.assertEqual(f.next_step(state, False, 0), result)
        self.assertEqual(f.next_step("success", True, 0), "wait")
        self.assertEqual(f.next_step("failure", False, 3), "stop")

    def test_pr_identity(self):
        pr = dict(head=dict(repo=dict(full_name="a/b"), ref="sdd/demo", sha="ab"),
                  base=dict(ref="main"), state="open", user=dict(login="github-actions[bot]"))
        self.assertTrue(f.trusted(pr, "a/b", "ab"))
        self.assertFalse(f.trusted(pr, "a/b", "ac"))
        self.assertFalse(f.trusted(pr, "x/b", "ab"))
        self.assertFalse(f.trusted(dict(pr, state="closed"), "a/b", "ab"))

    def test_pinned_source(self):
        for bad in ("", "0", "abc", "-1"):
            with patch.dict(os.environ, SDD_REVIEW_APP_ID=bad), self.assertRaises(ValueError):
                b.rules()
        with patch.dict(os.environ, SDD_REVIEW_APP_ID="76543"):
            rules = b.rules()["rules"]
            checks = rules[1]["parameters"]["required_status_checks"]
            self.assertIn({"context":"claude-review","integration_id":76543}, checks)
            self.assertTrue(rules[0]["parameters"]["require_code_owner_review"])

    def test_separate_apps(self):
        queue = Path(".github/workflows/control.yml").read_text()
        review = Path(".github/workflows/review.yml").read_text()
        for content in [queue,review]:
            self.assertIn("actions/create-github-app-token@", content)
            self.assertNotIn("statuses: write\n  ",content.replace("permission-statuses: write",""))
            self.assertNotIn("permission-workflows:",content)
        self.assertNotIn("SDD_REVIEW_PRIVATE_KEY",queue)
        self.assertNotIn("SDD_QUEUE_PRIVATE_KEY",review)
        self.assertIn("anthropics/claude-code-action@",review)
        self.assertNotIn("npm install",review)
        for pattern in ["/.github/", "/scripts/", "/prompts/"]:
            self.assertIn(pattern, Path(".github/CODEOWNERS").read_text())

    def test_no_forged_marker(self):
        comment = dict(user=dict(login="github-actions[bot]"),body=f.marker("fix","abc"))
        self.assertFalse(f.seen([comment],"fix","abc"))
        comment["user"]["login"]=f.BOT
        self.assertFalse(f.seen([comment],"fix","abc"))
        self.assertTrue(f.seen([dict(comment,body=f.marker("build","abc"))],"build","abc"))

    def test_pilot_spec(self):
        plan = json.loads(Path("examples/pilot.json").read_text())
        f.validate(plan)
        self.assertEqual(len(plan["features"]), 1)
        self.assertEqual(plan["features"][0]["id"], "handoff-probe")

    def test_no_setup_writes_on_identity_collision(self):
        with patch.dict(os.environ, SDD_REVIEW_APP_ID="200", SDD_QUEUE_APP_ID="200"), \
                patch.object(b,"api",side_effect=[{"permissions":{"admin":True}},[]]) as api:
            with self.assertRaises(ValueError):
                b.setup("me/project",True)
            self.assertTrue(all(call.args[0]=="GET" for call in api.call_args_list))

    def test_signing_token_scope(self):
        with patch.dict(os.environ, GH_TOKEN="read",SDD_WRITE_TOKEN="signer"), \
                patch.object(f.subprocess,"check_output",return_value="{}") as call:
            f.api("GET","pulls/1")
            self.assertNotIn("SDD_WRITE_TOKEN",call.call_args.kwargs["env"])
            self.assertEqual(call.call_args.kwargs["env"]["GH_TOKEN"],"read")
            f.api("POST","statuses/abc",{"state":"pending"})
            self.assertEqual(call.call_args.kwargs["env"]["GH_TOKEN"],"signer")
