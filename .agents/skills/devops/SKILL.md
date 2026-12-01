---
name: devops
description: Work on infrastructure, CI/CD pipelines, containers and orchestration, infrastructure as code, and system observability. Use for infrastructure changes, deployments, or operational incidents on the project's platform.
---

# DevOps Standards

These conventions cover infrastructure and operations across cloud providers and platforms. Establish the project's context first and adapt the examples to its infrastructure.

## Step 0: Establish the context

Before writing pipeline configuration, infrastructure as code, or manifests, identify:
- The cloud provider (AWS, GCP, Azure), on-premises environment, or self-managed infrastructure.
- The CI/CD tools in use, such as GitHub Actions, GitLab CI, Jenkins, or CircleCI.
- The container orchestration setup, such as Docker Compose, Kubernetes, or ECS.
- The chosen IaC tools, such as Terraform, Pulumi, Ansible, or CloudFormation.
- The observability stack, such as Prometheus and Grafana, ELK or EFK, Datadog, or CloudWatch.
- Existing configuration or pipelines in the repository. Follow their conventions and use this skill to fill gaps.

For a new project whose tooling is still undecided, ask before writing code, since that choice affects the rest of the work.

---

## 1. CI/CD Pipeline

### 1.1 Recommended minimum stages
```
1. Lint or run static analysis
2. Run unit tests
3. Build the artifact or image
4. Run integration tests (these can use the built artifact)
5. Scan dependencies and images for security issues
6. Push the artifact or image to the registry
7. Deploy to staging automatically
8. Deploy to production with manual approval, unless sufficient tests and a safe rollback are in place
```
Fail early. Run fast, inexpensive checks such as linting and unit tests before slower work such as integration tests and image builds.

### 1.2 Pipeline conventions
- Review pipeline configuration like other code. Prefer changes in version control to manual edits in the CI tool's UI.
- Keep jobs independent where possible and cache dependencies appropriately, such as `node_modules` or the pip cache, to reduce run time.
- Keep secrets out of console output and logs, including while debugging.
- Use the CI tool's environment variables or secret manager, such as GitHub Secrets or GitLab CI/CD Variables. Keep credentials out of pipeline files.
- Give each build a clear version or tag, such as a commit SHA or a semantic version. Use a specific tag for production images.
- Add a confirmation step or approval gate before applying high-risk changes to production.

### 1.3 Example structure to adapt to your CI tool
```yaml
# Illustrative structure. Adapt it to the syntax of your CI tool.
stages: [lint, test, build, scan, deploy-staging, deploy-prod]

lint:
  script: run linter

test:
  script: run unit and integration tests

build:
  script: build the image and tag it with the commit SHA
  artifacts: image reference

scan:
  script: scan the image and dependencies for vulnerabilities

deploy-staging:
  script: deploy the image to staging
  needs: [build, scan]

deploy-prod:
  script: deploy the image to production
  needs: [deploy-staging]
  when: manual   # Requires approval.
```

---

## 2. Containerization & Orchestration

### 2.1 Dockerfile
- Use a multi-stage build. Keep the build toolchain in the build stage and include only the runtime and required artifacts in the final stage to reduce image size and exposure to vulnerabilities.
- Run the application as a non-root user with the `USER` directive unless root is technically required.
- Pin a specific base image version, such as `node:20.11-slim`, instead of using `node:latest`.
- Use `.dockerignore` to exclude unnecessary files, such as `node_modules`, `.git`, tests, and local secrets.
- Define a health check with `HEALTHCHECK` so the orchestrator can tell whether the container is functioning.

### 2.2 Docker Compose for development and testing
- Set reasonable resource limits for each service if development machines have limited capacity.
- Use named volumes for data that needs to persist, such as database files. Use bind mounts for important data only where appropriate.
- Keep local `.env` files out of Git and provide a matching `.env.example`.

### 2.3 Kubernetes and Helm, when the project uses Kubernetes
- Set `resources.requests` and `resources.limits` for each Deployment so a single Pod cannot exhaust node resources.
- Define separate `readinessProbe` and `livenessProbe` checks. Use different endpoints when the checks have different meanings.
- Supply secrets through `Secret` or `ConfigMap` objects or an external secret manager such as Vault or AWS Secrets Manager. Keep secret values out of manifests committed to Git.
- Use a Horizontal Pod Autoscaler for workloads with variable demand. Base thresholds on measured CPU, memory, or custom metrics.
- Separate namespaces by environment, such as `staging` and `production`, or by team or domain. Avoid putting all workloads in the `default` namespace.
- In Helm, keep environment values in dedicated values files, such as `values-staging.yaml` and `values-prod.yaml`. Keep environment-specific values out of the templates.

---

## 3. Infrastructure as Code (IaC)

### 3.1 General conventions
- Define infrastructure in code. Keep managed resources in sync with the code when changes are made through a console or UI.
- Store state, such as Terraform state, in a remote backend with locking to prevent conflicting concurrent applies. Keep state files out of Git.
- Group infrastructure into reusable modules, such as networking, compute, and databases, where that makes the configuration easier to maintain.
- Run a plan or dry run before applying changes and review the diff. Pay particular attention to destroy and replace actions on resources that store data, such as databases or storage.

### 3.2 Environments
- Keep infrastructure state or workspaces separate for development, staging, and production. Give each environment its own state.
- Put environment-specific values, such as instance size, replica count, and domains, in variable files. Keep reusable modules independent of those values.

### 3.3 Checklist before applying to production
- [ ] Run a plan or dry run and review it, paying special attention to `destroy` and `replace` actions.
- [ ] Get the change reviewed through a pull request and apply it through the project workflow instead of directly from a personal machine.
- [ ] Confirm a recent backup or snapshot exists for any affected resources that store data.
- [ ] Know how to roll back if the apply fails, for example by reverting the code and applying again or by restoring from a backup.

---

## 4. Observability & Incident Response

### 4.1 Centralized logging
- Emit structured logs, such as JSON, to stdout and stderr so a central system such as ELK or EFK, CloudWatch, or Datadog can collect them. Prefer this to running separate log files on individual servers.
- Carry a `request_id` or `trace_id` across services so one request can be followed through the system. This is especially important in microservice architectures.
- Set a retention period that balances investigation needs and cost. A range of 30 to 90 days is common, depending on compliance requirements.

### 4.2 Monitoring and alerting
- Monitor infrastructure (CPU, memory, disk, and network), application behavior (latency, error rate, and throughput), and business metrics (such as order volume or payment success rate).
- Make each alert actionable by linking it to a concrete response. Reduce alerts that provide no useful action to avoid alert fatigue.
- Base thresholds on the system's observed baseline instead of borrowing default thresholds from another system.
- Design the main dashboard to show whether the system is healthy, whether resources are approaching capacity, and whether anything unusual happened.

### 4.3 Infrastructure incidents
When asked to handle an outage or degraded performance, work through these steps:
1. **Assess the impact.** Determine which users and services are affected and whether data is being lost.
2. **Prioritize restoring service.** Consider rolling back the latest deployment, adding capacity, restarting the failing service, or failing over to another region or instance. Investigate the root cause after recovery.
3. **Check each layer.** Start with the network, then infrastructure such as nodes and resources, application logs and metrics, and finally data.
4. **Record the timeline.** Capture when the issue was detected, what actions were taken, and when service recovered.

### 4.4 Disaster recovery
- Define the recovery time objective (RTO), how much downtime is acceptable, and the recovery point objective (RPO), how much data loss is acceptable, for each system. Use those objectives to select a backup and failover strategy.
- Test backup restoration periodically. A successful restore is the evidence that a backup works.
- Maintain runbooks for common incidents so the person on call can respond without waiting for a specialist.

### 4.5 Postmortem after a serious incident
Minimum template:
```markdown
## Incident: [short title]
- Time of occurrence, detection, and recovery
- Impact on users, services, and data
- Root cause, distinct from symptoms
- Timeline of actions taken
- Preventive actions, with an owner and due date for each
```
Keep the postmortem blameless. Focus on how the system and process contributed and what would prevent a repeat.

---

## How this skill works with backend

- Use `devops` for **infrastructure, pipelines, orchestration, and system observability**.
- Use `backend` for **application code, service conventions, and API documentation**.
- Use both when a task spans those areas. Preparing a service for Kubernetes, for example, may involve updating how the app reads environment variables and writing deployment manifests.

## Applying these standards

Use these as defaults. Follow the project's established conventions and pipelines, and apply these guidelines where the project has a gap or is starting from scratch.
