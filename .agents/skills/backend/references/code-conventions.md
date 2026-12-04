# Backend code conventions

## 1. Project structure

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

## 2. Naming

- Follow the language and framework, such as `user.service.ts` in NestJS, `camelCase` for TypeScript functions, or `snake_case` for Python functions.
- Prefer names that describe behavior, such as `createUser`. For booleans, names like `isActive` and `hasPermission` make conditions easy to read.
- Use familiar abbreviations where the project already uses them, such as `id` or `req`.

## 3. Errors and API compatibility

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

## 4. Logging

- Use structured events when the project supports them. Include the timestamp, level, request or trace ID, message, and context needed to diagnose the event.
- Keep passwords, tokens, payment details, and unredacted personal data out of logs and error responses.
- Use `error` for failures that need attention, `warn` for unexpected or degraded behavior, `info` for significant events, and `debug` for diagnostic detail, following the project's conventions.

## 5. Configuration and secrets

- Use the project's configuration and secret management mechanism. Environment variables, a secret store, and checked-in settings can each be appropriate for different kinds of configuration.
- Keep real credentials out of source control. Document new required settings at the project's existing location, such as `.env.example`, with safe sample values.
- Validate required settings when the application starts if the project supports startup validation. Report missing setting names without exposing secret values.

## 6. Testing

- Use the project's current test tools and fixtures. Test business rules at the smallest useful scope, and use integration tests when correctness depends on the HTTP boundary, database, or multiple components working together.
- Cover the cases the change can affect, such as valid and invalid input, missing resources, denied access, duplicate requests, or failures partway through a write.
- Keep tests independent of execution order and of data left by previous runs. Report the checks that actually ran and anything still unchecked.
