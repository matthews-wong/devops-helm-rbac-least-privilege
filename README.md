# devops-helm-rbac-least-privilege

A small Helm chart for a workload that reads ConfigMaps in its own
namespace and nothing else. It shows how to give a pod exactly that access:

- a dedicated ServiceAccount (the `default` one is never used)
- a namespaced `Role` limited to named resources and read verbs
- a `RoleBinding` to that ServiceAccount only
- a service account token that is mounted only because the app needs the API

A checker script renders the chart and rejects wildcard verbs, wildcard
resources, `ClusterRole` objects and write access to Secrets.

## Layout

```
charts/rbac-reader/   the chart
scripts/              rendered-manifest checker
tests/                unit tests that render the chart with helm
```

## Usage

```
helm install rr charts/rbac-reader -n demo -f charts/rbac-reader/values-prod.yaml
```

Extend access by adding rules under `rbac.rules` in a values file. Keep one
rule per API group, list resources by name and grant only the verbs needed.

## Validate

```
make validate
```

Needs `helm`, `kubeconform` and Python 3 with PyYAML. It runs `helm lint`,
renders each environment, validates it with `kubeconform -strict` against
Kubernetes 1.33.0, runs `scripts/check_rbac.py` on the output and then the
unit tests.

## Design notes

- The ServiceAccount sets `automountServiceAccountToken: false`; the pod
  decides via `serviceAccount.automountToken`, so turning the token off for
  an app that never calls the API is one value.
- A `Role` rather than a `ClusterRole`: access ends at the release namespace.
- `escalate`, `bind` and `impersonate` are rejected because they let a
  subject grant itself more than the Role says.
