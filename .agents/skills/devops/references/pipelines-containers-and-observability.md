# Pipeline, Container, and Observability Details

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

## 3. Observability & Incident Response

### 3.1 Centralized logging
- Emit structured logs, such as JSON, to stdout and stderr so a central system such as ELK or EFK, CloudWatch, or Datadog can collect them. Prefer this to running separate log files on individual servers.
- Carry a `request_id` or `trace_id` across services so one request can be followed through the system. This is especially important in microservice architectures.
- Set a retention period that balances investigation needs and cost. A range of 30 to 90 days is common, depending on compliance requirements.

### 3.2 Monitoring and alerting
- Monitor infrastructure (CPU, memory, disk, and network), application behavior (latency, error rate, and throughput), and business metrics (such as order volume or payment success rate).
- Make each alert actionable by linking it to a concrete response. Reduce alerts that provide no useful action to avoid alert fatigue.
- Base thresholds on the system's observed baseline instead of borrowing default thresholds from another system.
- Design the main dashboard to show whether the system is healthy, whether resources are approaching capacity, and whether anything unusual happened.
