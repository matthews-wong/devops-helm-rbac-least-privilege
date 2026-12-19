import copy
import subprocess
import unittest

import yaml

from scripts.check_rbac import check

CHART = "charts/rbac-reader"


def render(*args):
    cmd = ["helm", "template", "rr", CHART, *args]
    out = subprocess.run(cmd, check=True, capture_output=True, text=True).stdout
    return list(yaml.safe_load_all(out))


def role_of(docs):
    return next(doc for doc in docs if doc["kind"] == "Role")


class RenderedChartTest(unittest.TestCase):
    def test_defaults_pass(self):
        self.assertEqual(check(render()), [])

    def test_env_values_pass(self):
        for env in ("dev", "prod"):
            self.assertEqual(check(render("-f", f"{CHART}/values-{env}.yaml")), [])

    def test_deployment_uses_dedicated_account(self):
        docs = render()
        deploy = next(d for d in docs if d["kind"] == "Deployment")
        sa = next(d for d in docs if d["kind"] == "ServiceAccount")
        self.assertEqual(deploy["spec"]["template"]["spec"]["serviceAccountName"], sa["metadata"]["name"])


class MutatedRulesTest(unittest.TestCase):
    def setUp(self):
        self.docs = copy.deepcopy(render())

    def problems_after(self, rule):
        role_of(self.docs)["rules"] = [rule]
        return check(self.docs)

    def test_wildcard_verb_fails(self):
        rule = {"apiGroups": [""], "resources": ["configmaps"], "verbs": ["*"]}
        self.assertIn("rr-rbac-reader: wildcard in verbs", self.problems_after(rule))

    def test_wildcard_resource_fails(self):
        rule = {"apiGroups": [""], "resources": ["*"], "verbs": ["get"]}
        self.assertIn("rr-rbac-reader: wildcard in resources", self.problems_after(rule))

    def test_secret_write_fails(self):
        rule = {"apiGroups": [""], "resources": ["secrets"], "verbs": ["get", "patch"]}
        self.assertIn("rr-rbac-reader: write verb 'patch' on secrets", self.problems_after(rule))

    def test_escalation_verb_fails(self):
        rule = {"apiGroups": ["rbac.authorization.k8s.io"], "resources": ["roles"], "verbs": ["bind"]}
        self.assertIn("rr-rbac-reader: escalation verb 'bind'", self.problems_after(rule))

    def test_cluster_role_fails(self):
        self.docs.append({"kind": "ClusterRole", "metadata": {"name": "x"}, "rules": []})
        self.assertIn("ClusterRole is cluster-wide; use a namespaced Role", check(self.docs))

    def test_missing_role_fails(self):
        docs = [d for d in self.docs if d["kind"] != "Role"]
        self.assertIn("no Role in the rendered manifests", check(docs))


if __name__ == "__main__":
    unittest.main()
