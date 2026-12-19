"""Check that rendered RBAC stays namespaced, named and read-only for Secrets."""
import sys

import yaml

WILDCARD = "*"
CLUSTER_KINDS = {"ClusterRole", "ClusterRoleBinding"}
WRITE_VERBS = {"create", "update", "patch", "delete", "deletecollection"}
ESCALATION_VERBS = {"escalate", "bind", "impersonate"}


def check_rule(name, rule):
    problems = []
    for field in ("apiGroups", "resources", "verbs"):
        if WILDCARD in rule.get(field, []):
            problems.append(f"{name}: wildcard in {field}")
    verbs = set(rule.get("verbs", []))
    for verb in sorted(verbs & ESCALATION_VERBS):
        problems.append(f"{name}: escalation verb '{verb}'")
    if "secrets" in rule.get("resources", []):
        for verb in sorted(verbs & WRITE_VERBS):
            problems.append(f"{name}: write verb '{verb}' on secrets")
    return problems


def check(docs):
    problems = []
    kinds = [doc["kind"] for doc in docs if doc]
    for kind in sorted(set(kinds) & CLUSTER_KINDS):
        problems.append(f"{kind} is cluster-wide; use a namespaced Role")
    roles = [doc for doc in docs if doc and doc["kind"] == "Role"]
    if not roles:
        problems.append("no Role in the rendered manifests")
    for role in roles:
        for rule in role.get("rules") or []:
            problems.extend(check_rule(role["metadata"]["name"], rule))
    return problems


def main(path):
    with open(path) as handle:
        problems = check(list(yaml.safe_load_all(handle)))
    for problem in problems:
        print(f"FAIL {problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: check_rbac.py <rendered.yaml>")
    sys.exit(main(sys.argv[1]))
