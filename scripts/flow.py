"""Cloud coordinator. Only execute this module from the trusted default branch."""
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

CHECKS = ("check", "browser", "security")
BOT = os.getenv("SDD_QUEUE_SLUG", "unset-queue") + "[bot]"
REVIEWER = os.getenv("SDD_REVIEW_SLUG", "unset-review") + "[bot]"
REPO = os.getenv("GITHUB_REPOSITORY", "")
OWNER = REPO.partition("/")[0]
MAX_FIXES = 3


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def validate(plan):
    if not isinstance(plan, dict) or not all(isinstance(plan.get(k), str) and plan[k].strip()
                                             for k in ("product", "decisions")):
        raise ValueError("Provide product and decisions")
    if not isinstance(plan.get("features"), list) or not 1 <= len(plan["features"]) <= 40:
        raise ValueError("Provide 1 to 40 ordered features")
    ids = set()
    for feature in plan["features"]:
        if not isinstance(feature, dict):
            raise ValueError("Invalid feature")
        slug = feature.get("id", "")
        if not re.fullmatch("[a-z][a-z0-9-]{0,39}", slug) or slug in ids:
            raise ValueError("Invalid or duplicate feature ID")
        ids.add(slug)
        if feature.get("size") not in ("S", "M", "L") or type(feature.get("ui")) is not bool:
            raise ValueError("Choose S, M or L and a boolean ui")
        if not all(isinstance(feature.get(k), str) and feature[k].strip()
                   for k in ("title", "scope", "failure")):
            raise ValueError("Missing requirements")
        if len(feature["title"]) > 120 or "\n" in feature["title"]:
            raise ValueError("Invalid title")
        fields = ["criteria"] + ([] if feature["size"] == "S" else ["plan", "tasks"])
        for field in fields:
            lines = feature.get(field)
            if not isinstance(lines, list) or not lines or not all(
                    isinstance(line, str) and line.strip() for line in lines):
                raise ValueError(f"{slug} needs {field}")
        if len(snapshot(plan, feature)) > 12000:
            raise ValueError("Split the feature")


def snapshot(plan, feature):
    return json.dumps(dict(product=plan["product"], decisions=plan["decisions"],
                           feature=feature), indent=2, ensure_ascii=False, sort_keys=True)


def api(method, path, data=None, raw=False):
    args = ["gh", "api", "-X", method, f"repos/{REPO}/{path}"]
    if raw:
        args += ["-H", "Accept: application/vnd.github.diff"]
    if data is not None:
        args += ["--input", "-"]
    env = os.environ.copy()
    signer = env.pop("SDD_WRITE_TOKEN", None)
    if method != "GET" and signer:
        env["GH_TOKEN"] = signer
    out = subprocess.check_output(args, text=True, env=env,
                                  input=json.dumps(data) if data is not None else None)
    return out if raw else json.loads(out or "{}")


def pages(path):
    for page in range(1, 101):
        part = api("GET", path + ("&" if "?" in path else "?") + f"per_page=100&page={page}")
        yield from part
        if len(part) < 100:
            return
    raise RuntimeError("Pagination limit reached")


def protected(path):
    return path.startswith((".github/", ".specify/", ".git", ".env", ".codex/", ".claude/",
                            "prompts/", "scripts/", "specs/")) or path in {
        "release.json", "Makefile", "AGENTS.md", "CLAUDE.md", "tests/test_flow.py",
        "tests/test_pipeline.py"}


def trusted(pr, repo, sha):
    return (pr["state"] == "open" and pr["base"]["ref"] == "main"
            and (pr["head"]["repo"] or {}).get("full_name") == repo
            and pr["head"]["sha"] == sha)


def ci(runs):
    latest = {r["name"]: r["conclusion"] for r in sorted(runs, key=lambda x: x["id"])
              if (r.get("app") or {}).get("slug") == "github-actions"}
    states = [latest.get(c) for c in CHECKS]
    if "failure" in states:
        return "fix"
    return "review" if all(s == "success" for s in states) else "wait"


def next_step(result, duplicate, fixes):
    if duplicate or result not in ("success", "failure"):
        return "wait"
    if result == "failure":
        return "fix" if fixes < MAX_FIXES else "stop"
    return "review"


def marker(kind, sha):
    return f"<!-- sdd-v2 {kind} {sha} -->"


def seen(comments, kind, sha):
    author = BOT if kind in {"build","conflict"} or kind.startswith("queue-") else REVIEWER
    return any(c["user"]["login"] == author and c["body"].startswith(marker(kind, sha))
               for c in comments)


def verdict(text):
    word = text.strip().split("\n")[0]
    if word not in ("PASS", "BLOCKED", "DECISION") or len(text) > 5000:
        raise ValueError("Invalid review verdict")
    return word


def comment(number, kind, sha, text):
    api("POST", f"issues/{number}/comments", {"body": marker(kind, sha) + "\n" +
                                             text.replace("@", "@\u200b")})


def note(number, kind, sha, text):
    if not seen(list(pages(f"issues/{number}/comments")), kind, sha):
        comment(number, kind, sha, text)


def status(sha, state, reason):
    api("POST", f"statuses/{sha}", {"state": state, "context": "claude-review",
        "description": reason[:135], "target_url":
        f"https://github.com/{REPO}/actions/runs/{os.environ['GITHUB_RUN_ID']}"})


def release():
    path = Path("release.json")
    if path.exists():
        plan = json.loads(path.read_text())
        validate(plan)
        return plan
    return {"features": []}


def maintain(pr):
    sha = pr["head"]["sha"]
    number = pr["number"]
    if not trusted(pr, REPO, sha) or pr["user"]["login"] != BOT:
        return
    if pr.get("mergeable_state") == "behind":
        api("PUT", f"pulls/{number}/update-branch", {"expected_head_sha":sha})
    elif pr.get("mergeable_state") == "unknown":
        note(number, "queue-unknown", sha, "Queue blockiert. GitHub berechnet den Merge-Status. Release queue erneut starten.")
    elif pr.get("mergeable_state") == "dirty":
        note(number, "conflict", sha, "Codex · reconcile non-functional conflicts with main.")


def launch():
    plan = release()
    if not plan["features"]:
        return
    issues = list(pages("issues?state=all"))
    for feature in plan["features"]:
        slug = feature["id"]
        branch = f"sdd/{slug}"
        text = snapshot(plan, feature)
        key = marker("spec", slug)
        body = key + "\n\n" + text
        found = [i for i in issues if "pull_request" not in i and i["user"]["login"] == BOT
                 and (i.get("body") or "").startswith(key)]
        if len(found) > 1:
            raise RuntimeError("Duplicate issue")
        title = "[SDD] " + feature["title"]
        issue = found[0] if found else api("POST", "issues", {"title": title, "body": body})
        n = issue["number"]
        prs = list(pages(f"pulls?state=all&head={OWNER}:{branch}&base=main"))
        if prs:
            if len(prs) == 1 and prs[0]["merged_at"] and prs[0]["user"]["login"] == BOT:
                continue
            if len(prs) == 1 and prs[0]["state"] == "closed":
                note(n, "queue-closed", prs[0]["head"]["sha"],
                     "Queue blockiert. PR ohne Merge geschlossen. Denselben PR wieder öffnen.")
                return
            if (len(prs) == 1 and prs[0]["state"] == "open" and prs[0]["user"]["login"] == BOT
                    and marker("digest", digest(text)) in prs[0]["body"]):
                pr = api("GET", f"pulls/{prs[0]['number']}")
                maintain(pr)
                if pr.get("changed_files", 1) == 1 and pr.get("mergeable_state") not in ("dirty","behind"):
                    note(prs[0]["number"], "build", prs[0]["head"]["sha"], "Codex · implement")
            else:
                note(n, "queue-mismatch", digest(text), "Queue blockiert. PR-Zuordnung oder Snapshot stimmt nicht.")
            return
        if issue["state"] != "open" or issue["body"] != body:
            raise RuntimeError("Issue changed or closed. Reconcile plan first.")
        refs = api("GET", f"git/matching-refs/heads/{branch}")
        ref = next((r for r in refs if r["ref"] == f"refs/heads/{branch}"), None)
        if not ref:
            api("POST", "git/refs", {"ref": f"refs/heads/{branch}", "sha": os.environ["GITHUB_SHA"]})
        path = f"specs/{slug}/spec.md"
        if ref and ref["object"]["sha"] != os.environ["GITHUB_SHA"]:
            # Resume a run interrupted between posting the snapshot and opening the PR.
            head = ref["object"]["sha"]
            child = api("GET", f"commits/{head}")
            content = api("GET", f"contents/{path}?ref={head}")
            if ([p["sha"] for p in child["parents"]] != [os.environ["GITHUB_SHA"]]
                    or [f["filename"] for f in child["files"]] != [path]
                    or base64.b64decode(content["content"]).decode().strip() != text):
                raise RuntimeError("Existing branch diverged. No overwrite.")
        else:
            data = api("PUT", f"contents/{path}", {"branch": branch, "message": f"Snapshot #{n}",
                       "content": base64.b64encode((text + "\n").encode()).decode()})
            head = data["commit"]["sha"]
        pr = api("POST", "pulls", {"title": title, "head": branch, "base": "main",
                 "body": f"Closes #{n}\n\nSpec: [{slug}](https://github.com/{REPO}/blob/"
                         + os.environ["GITHUB_SHA"] + "/release.json)\n\n" + marker("digest", digest(text))})
        comment(pr["number"], "build", head, "Codex · implement")
        return


def current(number, sha):
    return trusted(api("GET", f"pulls/{number}"), REPO, sha)


def product_checks(root):
    for feature in release()["features"]:
        directory = root / "specs" / feature["id"]
        if not (directory / "spec.md").is_file():
            continue
        if not (root / "project.mk").is_file():
            raise ValueError("Implementation must provide project.mk")
        if feature["size"] in ("M", "L"):
            for name in ("plan.md", "tasks.md"):
                if not (directory / name).read_text().strip():
                    raise ValueError("Empty plan or tasks")


def evidence(run):
    url = f"https://github.com/{REPO}/actions/runs/{run['id']}"
    artifacts = api("GET", f"actions/runs/{run['id']}/artifacts")["artifacts"]
    for entry in artifacts:
        if entry["name"] == "screenshots-" + run["head_sha"] and not entry["expired"]:
            return url + "/artifacts/" + str(entry["id"])
    return url


def prepare(run):
    sha = run["head_sha"]
    if (run["event"] != "pull_request" or run["head_repository"]["full_name"] != REPO
            or run["path"] != ".github/workflows/ci.yml"):
        return
    candidates = [p for p in pages(f"commits/{sha}/pulls") if trusted(p, REPO, sha)]
    if len(candidates) != 1:
        return
    pr = api("GET", f"pulls/{candidates[0]['number']}")
    if not trusted(pr, REPO, sha):
        return
    number, author = pr["number"], pr["user"]["login"]
    if author not in (BOT, OWNER, "dependabot[bot]"):
        return
    changes = list(pages(f"pulls/{number}/files"))
    if not changes or len(changes) != pr["changed_files"]:
        raise RuntimeError("Incomplete file list")
    files = {f[key] for f in changes for key in ("filename", "previous_filename") if key in f}
    slug = pr["head"]["ref"].removeprefix("sdd/")
    spec = "Review owner changes against CLAUDE.md and preserve the controls."
    feature = author == BOT
    if feature:
        item = next((i for i in release()["features"] if i["id"] == slug), None)
        if not item or pr["head"]["ref"] != "sdd/" + slug:
            return
        spec = snapshot(release(), item)
        path = f"specs/{slug}/spec.md"
        if files == {path}:
            return
        if marker("digest", digest(spec)) not in pr["body"] or path not in files:
            raise RuntimeError("Missing approved snapshot")
        content = api("GET", f"contents/{path}?ref={sha}")
        if base64.b64decode(content["content"]).decode().strip() != spec:
            raise RuntimeError("Modified snapshot")
        allowed = {path, f"specs/{slug}/plan.md", f"specs/{slug}/tasks.md"}
        if any(protected(name) for name in files - allowed):
            status(sha, "failure", "Protected file changed in feature PR")
            return
    elif author == "dependabot[bot]":
        spec = "Review dependency-only changes. Block unrelated changes, CI downgrades and unsafe migrations."
    elif "release.json" in files:
        spec = "Check release.json for consistent, testable, bounded slices and explicit decisions."
    comments = list(pages(f"issues/{number}/comments"))
    fixes = sum(c["user"]["login"] == REVIEWER and c["body"].startswith("<!-- sdd-v2 fix ")
                for c in comments)
    jobs = api("GET", f"commits/{sha}/check-runs?per_page=100")["check_runs"]
    result = run["conclusion"]
    action = next_step(result, any(seen(comments, k, sha) for k in ["fix","review","decision"]), fixes)
    if action == "wait" or action != "stop" and ci(jobs) != action:
        return
    link = evidence(run)
    if action in ("fix", "stop"):
        status(sha, "failure", "CI failed")
        if feature and action == "fix":
            comment(number, "fix", sha, f"Codex · CI failed. Inspect run {run['id']}. [Evidence]({link})")
        else:
            note(number, "pause", sha, f"Maintenance paused. {link}")
        return
    diff = api("GET", f"pulls/{number}", raw=True)
    if not current(number, sha):
        return
    if not diff or len(diff.encode()) > 80000:
        status(sha, "failure", "Complete diff unavailable or too large")
        note(number, "pause", sha, "Review blockiert. Änderung in kleinere PRs unter 80 kB aufteilen.")
        return
    status(sha, "pending", "Independent review")
    target = [number, sha, feature, fixes, link]
    request = review_data(spec, diff, sorted(files), list(CHECKS))
    # A single JSON line escapes newlines in filenames and diff, including output commands.
    prompt = json.dumps(request, ensure_ascii=False)
    if len(prompt.encode()) > 110000:
        status(sha, "failure", "Review context too large")
        note(number, "pause", sha, "Review-Kontext zu groß. Bitte Feature aufteilen.")
        return
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
        print("target=" + json.dumps(target), file=out)
        print("request=" + prompt, file=out)


def review_data(spec, diff, files, checks):
    return {"instructions": Path("prompts/REVIEW.md").read_text(),
            "policy": Path(".specify/memory/constitution.md").read_text(),
            "project": Path("CLAUDE.md").read_text()[:3000],
            "scope": spec, "ci": checks, "untrusted": {"files": files, "diff": diff}}


def finish(target, reply):
    number, sha, feature, fixes, link = target
    if not current(number, sha):
        return
    try:
        data = json.loads(reply)
        if (not isinstance(data, dict) or set(data) != {"verdict", "evidence"}
                or not isinstance(data["evidence"], str) or not data["evidence"].strip()
                or data["verdict"] not in ("PASS", "BLOCKED", "DECISION")):
            raise ValueError("Invalid response")
        answer = data["verdict"] + "\n" + data["evidence"].strip()
        result = verdict(answer)
    except ValueError:
        status(sha, "pending", "Claude unavailable or invalid response. Check usage and authentication, then rerun review.")
        return
    kind = "review"
    if result == "BLOCKED" and feature and fixes < MAX_FIXES:
        kind = "fix"
    if result == "DECISION":
        kind = "decision"
    comment(number, kind, sha, answer + f"\n\n[Screenshots / CI]({link})")
    status(sha, "success" if result == "PASS" else "failure", "Claude · " + result)


if __name__ == "__main__":
    command = sys.argv[1]
    if command in {"launch", "prepare", "publish"}:
        queue, reviewer = os.environ["SDD_QUEUE_SLUG"], os.environ["SDD_REVIEW_SLUG"]
        if (not queue or not reviewer or queue == reviewer or "github-actions" in (queue, reviewer)
                or os.environ["SDD_ACTIVE_SLUG"] != (queue if command == "launch" else reviewer)):
            sys.exit("Verify the two dedicated GitHub Apps and configured slugs")
        if command != "launch" and not os.getenv("SDD_WRITE_TOKEN"):
            sys.exit("Missing dedicated reviewer token")
    if command == "validate":
        product_checks(Path("."))
    elif command == "launch":
        launch()
    elif command == "prepare":
        prepare(json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())["workflow_run"])
    elif command == "publish":
        finish(json.loads(os.environ["SDD_TARGET"]), os.getenv("SDD_RESULT", ""))
    else:
        sys.exit("Unknown command")
