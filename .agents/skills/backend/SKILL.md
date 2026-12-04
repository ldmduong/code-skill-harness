---
name: backend
description: Use when changing server-side APIs, business logic, persistence, or database migrations.
---

# Backend Development Standards

Use these defaults where the project has no established convention. Follow its applicable `AGENTS.md`, style guide, architecture decisions, API contract, and operational runbooks.

## 1. Identify the project context

Before editing, identify the framework and existing lint, typecheck, and test commands. Identify the database and ORM or query builder when touching persistence. Trace the affected entry point through its callers, business rules, and data access.

## 2. Backend code conventions

- Follow the project's structure and naming. Keep HTTP details at the boundary and business rules testable.
- Preserve backward compatibility for APIs and database schemas, including existing callers and stored data, unless the task requires a breaking change.
- At trust boundaries, validate input and authorize both the action and the affected resource.
- Use the existing error handler and response format. Keep internal error details and secrets out of logs and responses. Keep credentials out of source control.
- Test the happy path and failures during writes that can leave partial state. Check retry and performance effects where relevant.

Open [code conventions](references/code-conventions.md) when you need detailed defaults or examples for structure, naming, errors, logging, configuration, or testing.

### Checklist before finishing

- [ ] Existing callers and stored data can still be used where compatibility is required.
- [ ] Untrusted input is validated, and authorization is checked for the action and affected resource.
- [ ] Errors reach the right handler, and logs are useful without exposing sensitive data.
- [ ] New or changed behavior has an appropriate test or other check.
- [ ] For changed writes or queries, relevant retry, partial failure, and performance effects were checked.
- [ ] API contract changes and new settings are documented in the project.

## 3. Internal API documentation

Open the [API documentation template](references/api-doc-template.md) only when the task requires an API docs update. Update the project's API source of truth when the contract changes.

## 4. Operational reference for backend changes

Open [operations and migrations](references/operations-and-migrations.md) only for database schema changes or production incidents.
