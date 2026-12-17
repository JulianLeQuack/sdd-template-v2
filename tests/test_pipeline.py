import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import flow as f


class Delivery(unittest.TestCase):
    def setUp(self):
        self.plan = f.json.loads(Path("examples/release.json").read_text())
        self.feature = self.plan["features"][0]
        self.sha = "a"*64
        self.repo = "owner/repo"
        self.ref = "sdd/books"
        self.spec = f.snapshot(self.plan, self.feature)
        self.issue = {"number": 7, "state": "open", "user": {"login": f.BOT},
                      "body": f.marker("spec", "books") + "\n\n" + self.spec}
        self.pr = dict(number=8, state="open", user={"login":f.BOT}, merged_at=None,
                       head=dict(repo=dict(full_name=self.repo), ref=self.ref, sha=self.sha),
                       base=dict(ref="main"), body="Closes #7\n\n" + f.marker("digest", f.digest(self.spec)),
                       changed_files=3)
        self.run = dict(id=45, event="pull_request", head_repository={"full_name":self.repo},
                        head_sha=self.sha, conclusion="success", path=".github/workflows/ci.yml")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for ctx in (patch.object(f, "release", return_value=self.plan),
                    patch.multiple(f, REPO=self.repo, OWNER="owner", TEMP=Path(tmp.name)),
                    patch.dict(os.environ, GITHUB_SHA="b"*64, GITHUB_RUN_ID="1",
                               GITHUB_OUTPUT=tmp.name + "/outputs")):
            ctx.start()
            self.addCleanup(ctx.stop)

    def test_partial_launch_recovery(self):
        refs = [{"ref":"refs/heads/sdd/books","object":{"sha":self.sha}}]
        child = {"parents":[{"sha":"b"*64}], "files":[{"filename":"specs/books/spec.md"}]}
        content = {"content":f.base64.b64encode(self.spec.encode()).decode()}
        with patch.object(f,"pages",side_effect=[[self.issue], []]), patch.object(
                f,"api",side_effect=[refs, child, content, self.pr, {}]) as api:
            f.launch()
            self.assertEqual([x.args[1] for x in api.call_args_list if x.args[0]=="POST"],
                             ["pulls", "issues/8/comments"])

    def test_recover_comment(self):
        with patch.object(f,"pages",side_effect=[[self.issue], [self.pr]]), patch.object(
                f,"note") as note, patch.object(f,"api",return_value=dict(self.pr,changed_files=1)):
            f.launch()
            note.assert_called_once()

    def test_duplicate_delivery(self):
        ref = {"ref":"refs/heads/sdd/books","object":{"sha":"b"*64}}
        with patch.object(f,"pages",side_effect=[[self.issue], []]), patch.object(
                f,"api",side_effect=[[ref], {"commit":{"sha":self.sha}}, self.pr, {}]) as api:
            f.launch()
            self.assertEqual([call.args[0] for call in api.call_args_list], ["GET","PUT","POST","POST"])

    def test_stale_review(self):
        (f.TEMP / "target.json").write_text(f.json.dumps([8,self.sha,True,0,"link"]))
        with patch.object(f,"current",return_value=False), patch.object(f,"status") as status:
            f.publish()
            status.assert_not_called()

    def test_review_routing(self):
        for result, kind, expected in [("PASS","review","success"), ("BLOCKED","fix","failure"),
                                       ("DECISION","decision","failure")]:
            (f.TEMP/"target.json").write_text(f.json.dumps([8,self.sha,True,0,"link"]))
            (f.TEMP/"answer.txt").write_text(result+"\nEvidence")
            with patch.object(f,"current",return_value=True), patch.object(f,"status") as status, \
                    patch.object(f,"comment") as comment:
                f.publish()
                self.assertEqual(comment.call_args.args[1], kind)
                self.assertEqual(status.call_args.args[1], expected)

    def test_prepare(self):
        files = [dict(filename=name) for name in ["specs/books/spec.md","journeys/books.json","project.mk"]]
        jobs = {"check_runs":[dict(name=c,id=i,app={"slug":"github-actions"},conclusion="success")
                              for i,c in enumerate(f.CHECKS)]}
        content = {"content":f.base64.b64encode(self.spec.encode()).decode()}
        with patch.object(f,"pages",side_effect=[[self.pr],files,[]]), patch.object(
                f,"api",side_effect=[self.pr,content,jobs,{"artifacts":[]},"diff",self.pr,{}]):
            f.prepare(self.run)
            self.assertIn("books", (f.TEMP/"request.txt").read_text())

    def test_deny_fork(self):
        self.run["head_repository"]["full_name"]="other/repo"
        with patch.object(f,"api") as api:
            f.prepare(self.run)
            api.assert_not_called()

    def test_maintenance(self):
        self.pr["mergeable_state"]="dirty"
        with patch.object(f,"note") as note:
            f.maintain(self.pr)
            self.assertEqual(note.call_args.args[1], "conflict")
        self.pr["mergeable_state"]="behind"
        with patch.object(f,"api") as api:
            f.maintain(self.pr)
            api.assert_called_with("PUT","pulls/8/update-branch",{"expected_head_sha":self.sha})

    def test_artifact_reference(self):
        with patch.object(f,"api",return_value={"artifacts":[
                {"id":22,"name":"screenshots-"+self.sha,"expired":False},
                {"id":23,"name":"screenshots-not-current","expired":False}]}):
            self.assertIn("/runs/45/artifacts/22", f.evidence(self.run))

    def test_product_checks(self):
        with tempfile.TemporaryDirectory() as root:
            with patch.object(f,"release",return_value=self.plan):
                folder=Path(root)/"specs"/"books"
                folder.mkdir(parents=True)
                (folder/"spec.md").write_text(self.spec)
                with self.assertRaises(ValueError):
                    f.product_checks(Path(root))
                (Path(root)/"project.mk").write_text("setup:\ncheck:\nserve:")
                f.product_checks(Path(root))
