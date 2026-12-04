# Operational reference for backend changes

Use these checks when a backend change affects a release, migration, or incident. Follow the project's runbooks and branch protection. Execute a deploy, restart, rollback, or migration against a live environment only when the request authorizes the operation and identifies the target environment.

## 1. Git and changes

Follow the repository's branch and commit conventions. For teams using Conventional Commits, examples include `feat: add an order endpoint` and `fix: prevent duplicate inventory updates`. Use the project's review and merge process for protected branches.

## 2. CI/CD

For a task that touches the pipeline, check the relevant lint, type, test, and build steps. Follow the existing staging, production, and approval rules. Verify changes using the pipeline's local checks or a dry run where available.

## 3. Deploy and rollback

Before rolling out a backend change, check whether the new schema and application can coexist with the previous version during deployment and rollback. Identify success signals and a recovery path, such as rolling back the application version or applying a corrective migration. For a risky change, account for traffic and support coverage when choosing a rollout window.

## 4. Database migrations

- Follow the framework's migration naming and ordering. Use a new migration to correct one already applied to a shared environment.
- Test with representative existing data. Check constraints, transaction boundaries, and what happens if a migration stops partway through.
- Use a down migration only if it can reverse the change safely. For changes that remove or transform data irreversibly, document what cannot be recovered and the available backup, restore, or roll-forward procedure.

## 5. Production debugging

1. Establish when the issue started, how often it occurs, and which requests or users are affected.
2. Use authorized read-only logs or traces to follow a request ID. Separate observed failures from suspected causes in code, infrastructure, or data.
3. Propose a fix and a check that can confirm it, such as a local reproduction or regression test.

## 6. Incident response

Prioritize restoring service. Propose the recovery action that best fits the observed impact and the runbook, such as rolling back a release. Record key times, actions, and outcomes. After recovery, summarize the cause, impact, and prevention work.
