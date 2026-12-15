#!/usr/bin/env python3
"""Dependency-free structural checks for factory templates and contracts."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "README.md",
    "docs/WORKFLOW.md",
    "docs/SECURITY.md",
    "docs/REPOSITORY_SETUP.md",
    "docs/ISSUE_CLOSURE.md",
    ".github/prompts/sync-application.prompt.md",
    "contracts/application-contract.schema.json",
    "contracts/applications/dannellysolutions.yml",
    "contracts/applications/recruiterreply.yml",
    "templates/verify.yml",
    "templates/promote.yml",
)
for filename in REQUIRED:
    file = ROOT / filename
    assert file.is_file(), f"Missing {filename}"
    assert file.stat().st_size > 50, f"Empty {filename}"

workflow = (ROOT / "docs/WORKFLOW.md").read_text()
for command in ("/feature", "/execute", "/execute test", "/execute prod"):
    assert command in workflow, f"Missing command: {command}"
promotion = (ROOT / "templates/promote.yml").read_text()
assert "workflow_dispatch" in promotion
assert "commit_sha" in promotion
assert "deploy:" not in promotion, "Example must not deploy automatically"
print("Factory templates validated")

closure = (ROOT / "docs/ISSUE_CLOSURE.md").read_text()
for marker in ("Dev-Completes:", "dev-acceptance-verified", "Test and Production", "read-only", "automatically"):
    assert marker in closure, f"Missing closure policy: {marker}"
for marker in ("optional product acceptance", "not a mandatory Dev gate", "retry signal"):
    assert marker in closure, f"Missing Dev reconciliation policy: {marker}"

schema = json.loads((ROOT / "contracts/application-contract.schema.json").read_text())
for field in ("factory_repo", "application_repo", "application_name", "environments",
              "pr_title_prefix", "approval_label", "partial_marker", "final_marker", "implementation_overrides"):
    assert field in schema["required"], f"Missing contract field: {field}"
assert "dev_reconciliation" in schema["required"]
assert "test_workflow" not in schema["required"], "Test must stay optional"
for env in ("dev", "prod"):
    assert {"contains": {"const": env}} in schema["properties"]["environments"]["allOf"], f"{env} must be mandatory"
assert any(rule.get("then", {}).get("required") == ["test_workflow"] for rule in schema.get("allOf", [])), \
    "Declaring test must require test_workflow"
prompt = (ROOT / ".github/prompts/sync-application.prompt.md").read_text()
for marker in ("implementation_overrides", "partial_marker", "final_marker", "machine-readable"):
    assert marker in prompt, f"Missing sync prompt requirement: {marker}"

for contract, prefix in (("dannellysolutions.yml", "DS"), ("recruiterreply.yml", "RR")):
    text = (ROOT / "contracts" / "applications" / contract).read_text()
    assert f"pr_title_prefix: {prefix}" in text, f"Missing PR title prefix: {prefix}"
    environments = []
    in_environments = False
    for line in text.splitlines():
        if line.startswith("environments:"):
            in_environments = True
        elif in_environments and line.startswith("  - "):
            environments.append(line[4:].strip())
        elif in_environments and line and not line.startswith(" "):
            in_environments = False
    for env in ("dev", "prod"):
        assert env in environments, f"{contract}: missing mandatory environment {env}"
    has_test_workflow = any(line.startswith("test_workflow:") for line in text.splitlines())
    assert ("test" in environments) == has_test_workflow, \
        f"{contract}: test_workflow must be present exactly when test is declared"

for marker in ("<prefix>-<issue>: <summary>", "<type>(<prefix>-<issue>): <subject>",
               "docs(DS-18): document PR title policy", "Do not pad issue numbers", "Refs #<issue>"):
    assert marker in workflow, f"Missing PR title policy: {marker}"
