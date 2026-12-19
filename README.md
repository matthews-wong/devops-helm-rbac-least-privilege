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
