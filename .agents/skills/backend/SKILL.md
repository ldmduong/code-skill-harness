---
name: backend
description: Implement or change backend APIs, business rules, persistence, or database migrations. Use for backend changes that need to preserve existing contracts, protect data, or update API documentation and tests.
---

# Backend Development Standards

Use these defaults where the project has no established convention. Follow its applicable `AGENTS.md`, style guide, architecture decisions, API contract, and operational runbooks.

## 0. Identify the project context

Before changing code, check the relevant parts of the project:

- Language and framework, such as NestJS, FastAPI, or Spring.
- Database and ORM or query builder, when the change touches persistence.
- Formatter, linter, type checker, and test commands already used by the repo.
- Existing API documentation, such as OpenAPI or the project's `docs/` directory.
- Deployment environment and migration tooling, when the change depends on them.

Trace the affected entry point through its callers, business rules, and data access. Ask about the stack only when it cannot be inferred and the choice affects the work. Mention a default when it materially affects the solution.

## 1. Backend code conventions

### 1.1 Project structure

Reuse the project's organization. This layout illustrates how an app that already uses layers might divide responsibilities:

```text
src/
  controllers/   # Parse requests and return responses.
  services/      # Apply business rules.
  repositories/  # Read and write data.
  models/        # Define schemas or entities.
  middlewares/   # Handle cross-cutting request concerns.
  routes/        # Register endpoints.
  utils/         # Hold shared code with no domain dependency.
  config/        # Load and validate configuration.
tests/
  unit/
  integration/
```

Keep HTTP details at the boundary and business rules easy to test. Add a layer or directory only when the change needs one.

### 1.2 Naming

- Follow the language and framework, such as `user.service.ts` in NestJS, `camelCase` for TypeScript functions, or `snake_case` for Python functions.
- Prefer names that describe behavior, such as `createUser`. For booleans, names like `isActive` and `hasPermission` make conditions easy to read.
- Use familiar abbreviations where the project already uses them, such as `id` or `req`.

### 1.3 Errors and API compatibility

- Identify what callers rely on, including request and response shapes, status codes, and side effects. Preserve those behaviors unless the task calls for a contract change.
- Use the project's existing error translation and response format. Give expected failures actionable responses, such as a validation error, a missing resource, or a conflict.
- Let unexpected failures reach the appropriate handler with enough context to diagnose them. Give clients a safe response, keep internal details out of it, and avoid logging the same failure at every layer.
- Use tests to catch programming errors. When an unexpected failure reaches production, collect evidence before deciding on a fix.
- If the project has no error envelope, this is one example:

```json
{
  "error": {
    "code": "USER_NOT_FOUND",
    "message": "No user was found with that ID.",
    "details": null
  }
}
```

### 1.4 Logging

- Use structured events when the project supports them. Include the timestamp, level, request or trace ID, message, and context needed to diagnose the event.
- Keep passwords, tokens, payment details, and unredacted personal data out of logs and error responses.
- Use `error` for failures that need attention, `warn` for unexpected or degraded behavior, `info` for significant events, and `debug` for diagnostic detail, following the project's conventions.

### 1.5 Configuration and secrets

- Use the project's configuration and secret management mechanism. Environment variables, a secret store, and checked-in settings can each be appropriate for different kinds of configuration.
- Keep real credentials out of source control. Document new required settings at the project's existing location, such as `.env.example`, with safe sample values.
- Validate required settings when the application starts if the project supports startup validation. Report missing setting names without exposing secret values.

### 1.6 Testing

- Use the project's current test tools and fixtures. Test business rules at the smallest useful scope, and use integration tests when correctness depends on the HTTP boundary, database, or multiple components working together.
- Cover the cases the change can affect, such as valid and invalid input, missing resources, denied access, duplicate requests, or failures partway through a write.
- Keep tests independent of execution order and of data left by previous runs. Report the checks that actually ran and anything still unchecked.

### 1.7 Checklist before finishing

- [ ] Existing callers and stored data can still be used where compatibility is required.
- [ ] Untrusted input is validated, and authorization is checked for the action and affected resource.
- [ ] Errors reach the right handler, and logs are useful without exposing sensitive data.
- [ ] New or changed behavior has an appropriate test or other check.
- [ ] For changed writes or queries, relevant retry, partial failure, and performance effects were checked.
- [ ] API contract changes and new settings are documented in the project.

## 2. Internal API documentation

Update the project's source of truth when the API contract changes. Use OpenAPI or the existing documentation format when available. Include the endpoint's purpose, authentication and permissions, important request fields, success response, documented failures, and a sanitized call example.

Use this template for Markdown documentation when the project has no template:

````markdown
### POST /users

**Purpose**: Create a user.

**Authorization**: A bearer token with the `users:write` permission is required.

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `email` | string | Yes | Email address for the new user. |

**Request example**

```json
{"email": "alex@example.test"}
```

**Success response (201 Created)**

```json
{"id": "user_123", "email": "alex@example.test"}
```

| Status | When it occurs |
| --- | --- |
| 400 | The email is missing or invalid. |
| 401 | The caller is unauthenticated. |
| 403 | The caller lacks the required permission. |
| 409 | The email is already in use. |

**Call example**

```bash
curl -X POST https://api.example.test/users \
  -H "Authorization: Bearer $BACKEND_EXAMPLE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"email":"alex@example.test"}'
```
````

Use the actual statuses and fields for the endpoint being documented. Keep request and response examples consistent with the contract and with the tests.

## 3. Operational reference for backend changes

Use these checks when a backend change affects a release, migration, or incident. Follow the project's runbooks and branch protection. Execute a deploy, restart, rollback, or migration against a live environment only when the request authorizes the operation and identifies the target environment.

### 3.1 Git and changes

Follow the repository's branch and commit conventions. For teams using Conventional Commits, examples include `feat: add an order endpoint` and `fix: prevent duplicate inventory updates`. Use the project's review and merge process for protected branches.

### 3.2 CI/CD

For a task that touches the pipeline, check the relevant lint, type, test, and build steps. Follow the existing staging, production, and approval rules. Verify changes using the pipeline's local checks or a dry run where available.

### 3.3 Deploy and rollback

Before rolling out a backend change, check whether the new schema and application can coexist with the previous version during deployment and rollback. Identify success signals and a recovery path, such as rolling back the application version or applying a corrective migration. For a risky change, account for traffic and support coverage when choosing a rollout window.

### 3.4 Database migrations

- Follow the framework's migration naming and ordering. Use a new migration to correct one already applied to a shared environment.
- Test with representative existing data. Check constraints, transaction boundaries, and what happens if a migration stops partway through.
- Use a down migration only if it can reverse the change safely. For changes that remove or transform data irreversibly, document what cannot be recovered and the available backup, restore, or roll-forward procedure.

### 3.5 Production debugging

1. Establish when the issue started, how often it occurs, and which requests or users are affected.
2. Use authorized read-only logs or traces to follow a request ID. Separate observed failures from suspected causes in code, infrastructure, or data.
3. Propose a fix and a check that can confirm it, such as a local reproduction or regression test.

### 3.6 Incident response

Prioritize restoring service. Propose the recovery action that best fits the observed impact and the runbook, such as rolling back a release. Record key times, actions, and outcomes. After recovery, summarize the cause, impact, and prevention work.
