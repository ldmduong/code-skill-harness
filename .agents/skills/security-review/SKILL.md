---
name: security-review
description: Perform a dedicated security audit when requested, especially for a release candidate. Inspect code, configuration, and dependencies for weaknesses and recommend defensive fixes.
---

# Security Review

## Establish the scope

Identify the target repository, revision or diff, and relevant security requirements. For a pre-release audit, use the intended release candidate and inspect its exposed entry points, effective deployment configuration, and dependencies. For a requested task audit, use the submitted commit range or file snapshot as defined in the [review contract](../implement-task/references/review-contract.md).

Use the [read-code workflow](../read-code/SKILL.md) to trace the relevant entry points, trust boundaries, and security decisions. Check which code and configuration are actually active before reporting a finding.

## Inspect the affected controls

- **Identity and access:** Check where identity is established and where authorization is enforced. Verify that the operation checks permission for the affected resource and keeps users or tenants isolated.
- **Untrusted input and side effects:** Trace input to the operation that uses it. Check validation, safe API use, file and network boundaries, and whether a failed check prevents the sensitive action.
- **Sensitive data and secrets:** Check what enters and leaves responses, logs, storage, build artifacts, and external services. Report suspected exposed credentials by location and type. Redact values and personal data from evidence.
- **Configuration and dependencies:** Check the effective settings, privileges, and locked dependency versions. When citing an advisory, verify the affected versions and whether it applies to the project before assigning severity.

Base conclusions on the reviewed source, configuration, and existing defensive checks you can run safely in an authorized local environment. Distinguish a confirmed weakness from a suspicion, scanner signal, or check that could not run. Keep live systems and credentials untouched.

## Report and hand off

- Put confirmed findings in impact order. For each, record the affected file and line, the missing or ineffective control, any conditions required, the impact, and the smallest defensive fix. Suggest a check that would confirm the control after the fix.
- State the reviewed scope and revision, checks actually run, and material gaps. When no weakness is confirmed, report that result for the inspected scope.
- For an `implement-task` candidate, give [review-code](../review-code/SKILL.md) the findings and pending security checks with the same commit range or snapshot ID. The reviewer records the task verdict and finding states. For a standalone review, return the report in chat and use the project's standalone review section if asked to save it.
