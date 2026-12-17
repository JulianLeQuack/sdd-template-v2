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


def review_id():
    value = os.getenv("SDD_REVIEW_APP_ID", "")
    if not value.isascii() or not value.isdecimal() or int(value) <= 0:
        raise ValueError("Set the positive numeric SDD_REVIEW_APP_ID before setup")
    return int(value)


def rules():
    return dict(name="sdd-v2", target="branch", enforcement="active",
                conditions={"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
                rules=[
                    dict(type="pull_request", parameters=dict(required_approving_review_count=0,
                        dismiss_stale_reviews_on_push=False, require_code_owner_review=True,
                        require_last_push_approval=False, required_review_thread_resolution=False)),
                    dict(type="required_status_checks", parameters=dict(
                        strict_required_status_checks_policy=True,
                        required_status_checks=[dict(context=k) for k in CHECKS] + [
                            dict(context="claude-review", integration_id=review_id())])),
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
    writes = [("PUT", "/vulnerability-alerts", None), ("PUT", "/automated-security-fixes", None)]
    if not info.get("private"):
        writes.append(("PATCH", "", {"security_and_analysis": {
            k: {"status": "enabled"} for k in ("secret_scanning", "secret_scanning_push_protection")}}))
    else:
        print("Private repository: check secret protection licensing separately.")
    if apply:
        queue = int(os.environ["SDD_QUEUE_APP_ID"])
        if queue <= 0 or queue == review_id():
            raise ValueError("Use distinct queue and review applications")
        owners = open(".github/CODEOWNERS", encoding="utf-8").read().splitlines()
        for path in ("/.github/", "/scripts/", "/prompts/"):
            if not any(line.startswith(path+" ") and "@"+repo.split("/")[0] in line.split()
                       for line in owners):
                raise ValueError("Update CODEOWNERS for this personal repository before applying")
    if not existing:
        writes.append(("POST", "/rulesets", rules()))
    else:
        current = api("GET", url + "/rulesets/" + str(existing[0]["id"]))
        # Normalize optional REST metadata. Never mutate a pre-existing divergent rule.
        for rule in current["rules"]:
            if rule["type"] == "required_status_checks":
                contexts = rule["parameters"]["required_status_checks"]
                for context in contexts:
                    if context.get("integration_id") is None:
                        context.pop("integration_id", None)
                contexts.sort(key=lambda c: c["context"])
        expected = rules()
        expected["rules"][1]["parameters"]["required_status_checks"].sort(key=lambda c:c["context"])
        if any(current.get(k) != v for k, v in rules().items() if k != "rules") or not all(
                any(r["type"] == wanted["type"] and all(
                    r.get("parameters", {}).get(k) == v for k, v in wanted.get("parameters", {}).items())
                    for r in current["rules"]) for wanted in expected["rules"]):
            raise RuntimeError("Existing sdd-v2 differs. Retained all rules.")
    for method, suffix, payload in writes:
        print(method, url + suffix, json.dumps(payload))
        if apply:
            api(method, url + suffix, payload)


if __name__ == "__main__":
    setup(os.environ["GITHUB_REPOSITORY"], os.environ.get("APPLY") == "true")
