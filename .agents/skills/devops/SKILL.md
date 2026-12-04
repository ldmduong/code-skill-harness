---
name: devops
description: Use for infrastructure, CI/CD, deployment, container, orchestration, or observability changes and incidents.
---

# DevOps Standards

## 1. Establish context

- Identify the cloud provider or hosting environment and the target environment.
- Identify the CI/CD tool and existing pipeline.
- Identify the container runtime and orchestrator in use.
- Read the relevant repository configuration and follow its conventions.

## 2. CI/CD and secrets

- Fail early. Run lint and fast tests before building.
- Cache dependencies. Tag builds with a commit SHA or semantic version.
- Inject secrets through the project's secret manager or CI secret variables. Never expose secrets in logs or configuration files.

## 3. Containers

- Use multi-stage builds. Run as a non-root `USER`.
- Pin image tags to specific versions. Use `.dockerignore` to exclude unnecessary files and local secrets.
- Define a `HEALTHCHECK`. Keep local `.env` files out of Git.

## 4. Safety gate

Before changing infrastructure or deploying:

- Run a plan or dry run. Inspect it for destructive actions, especially deletions or replacements that can cause data loss.
- Confirm a recent backup or snapshot for affected data and a viable rollback or recovery plan.
- Follow the project's production approval and deployment process.

## 5. References

- Open [pipeline, container, and observability details](references/pipelines-containers-and-observability.md) when you need a pipeline example, Docker Compose guidance, or logging and alerting conventions.
- Open [Kubernetes and IaC](references/k8s-and-iac.md) only for Kubernetes/Helm, Terraform, or Pulumi work in repos that use those tools.
- Open [incident response, disaster recovery, and postmortems](references/incidents-and-postmortem.md) when handling an incident, planning recovery, or writing a postmortem.
