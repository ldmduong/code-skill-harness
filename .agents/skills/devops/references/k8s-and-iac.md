# Kubernetes, Helm, and Infrastructure as Code

## 1. Kubernetes and Helm, when the project uses Kubernetes
- Set `resources.requests` and `resources.limits` for each Deployment so a single Pod cannot exhaust node resources.
- Define separate `readinessProbe` and `livenessProbe` checks. Use different endpoints when the checks have different meanings.
- Supply secrets through `Secret` or `ConfigMap` objects or an external secret manager such as Vault or AWS Secrets Manager. Keep secret values out of manifests committed to Git.
- Use a Horizontal Pod Autoscaler for workloads with variable demand. Base thresholds on measured CPU, memory, or custom metrics.
- Separate namespaces by environment, such as `staging` and `production`, or by team or domain. Avoid putting all workloads in the `default` namespace.
- In Helm, keep environment values in dedicated values files, such as `values-staging.yaml` and `values-prod.yaml`. Keep environment-specific values out of the templates.

---

## 2. Infrastructure as Code (IaC)

### 2.1 General conventions
- Define infrastructure in code. Keep managed resources in sync with the code when changes are made through a console or UI.
- Store state, such as Terraform state, in a remote backend with locking to prevent conflicting concurrent applies. Keep state files out of Git.
- Group infrastructure into reusable modules, such as networking, compute, and databases, where that makes the configuration easier to maintain.
- Run a plan or dry run before applying changes and review the diff. Pay particular attention to destroy and replace actions on resources that store data, such as databases or storage.

### 2.2 Environments
- Keep infrastructure state or workspaces separate for development, staging, and production. Give each environment its own state.
- Put environment-specific values, such as instance size, replica count, and domains, in variable files. Keep reusable modules independent of those values.

### 2.3 Checklist before applying to production
- [ ] Run a plan or dry run and review it, paying special attention to `destroy` and `replace` actions.
- [ ] Get the change reviewed through a pull request and apply it through the project workflow instead of directly from a personal machine.
- [ ] Confirm a recent backup or snapshot exists for any affected resources that store data.
- [ ] Know how to roll back if the apply fails, for example by reverting the code and applying again or by restoring from a backup.
