"""Run only on workflow_dispatch on main. Never expose admin credentials to PR jobs."""
import json
import os
import subprocess

from scripts.flow import CHECKS


def api(method, url, data=None):
    cmd = ["gh", "api", "-X", method, url]
    if data is not None:
        cmd += ["--input", "-"]
    result = subprocess.check_output(cmd, text=True, input=json.dumps(data))
    return json.loads(result or "{}")


def rules():
    return dict(name="sdd-v2", target="branch", enforcement="active",
                conditions={"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
                rules=[
                    dict(type="pull_request", parameters=dict(required_approving_review_count=0,
                        dismiss_stale_reviews_on_push=False, require_code_owner_review=False,
                        require_last_push_approval=False, required_review_thread_resolution=False)),
                    dict(type="required_status_checks", parameters=dict(
                        strict_required_status_checks_policy=True,
                        required_status_checks=[dict(context=k) for k in (*CHECKS, "claude-review")])),
                    dict(type="non_fast_forward"), dict(type="deletion")])


def setup(repo, apply):
    url = "repos/" + repo
    info = api("GET", url)
    if not info.get("permissions", {}).get("admin") or info.get("default_branch", "main") != "main":
        raise RuntimeError("Requires repository admin and main")
    group = api("GET", url + "/rulesets?includes_parents=false&per_page=100")
    existing = [r for r in group if r["name"] == "sdd-v2"]
    if len(group) >= 100 or len(existing) > 1:
        raise RuntimeError("Ambiguous rulesets")
    writes = [("PUT", "/actions/permissions/workflow",
               dict(default_workflow_permissions="read", can_approve_pull_request_reviews=True)),
              ("PUT", "/vulnerability-alerts", None), ("PUT", "/automated-security-fixes", None)]
    if not info.get("private"):
        writes.append(("PATCH", "", {"security_and_analysis": {
            k: {"status": "enabled"} for k in ("secret_scanning", "secret_scanning_push_protection")}}))
    else:
        print("Private repository: check secret protection licensing separately.")
    if not existing:
        writes.append(("POST", "/rulesets", rules()))
    else:
        current = api("GET", url + "/rulesets/" + str(existing[0]["id"]))
        if any(current.get(k) != v for k, v in rules().items() if k != "rules") or not all(
                any(r["type"] == wanted["type"] and all(
                    r.get("parameters", {}).get(k) == v for k, v in wanted.get("parameters", {}).items())
                    for r in current["rules"]) for wanted in rules()["rules"]):
            raise RuntimeError("Existing sdd-v2 differs. Retained all rules.")
    for method, suffix, payload in writes:
        print(method, url + suffix, json.dumps(payload))
        if apply:
            api(method, url + suffix, payload)


if __name__ == "__main__":
    setup(os.environ["GITHUB_REPOSITORY"], os.environ.get("APPLY") == "true")
