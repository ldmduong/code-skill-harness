# Capacity and Failure

## Estimate what could change the design

- Convert request volume over a known time window into requests per second. Estimate reads and writes separately when their costs differ. Use measured peak rates when available, or state a burst assumption and show how the decision changes across plausible values.
- For storage, multiply writes per day by stored bytes per write and days retained. State whether the result includes replicas, indexes, or backups. Estimate bandwidth from request rate and bytes transferred only when it affects the decision.
- Compare demand with measured or documented capacity for the relevant workload and latency target. If capacity is unknown, state what to measure before making a hard sizing claim.

Example: 864,000 requests per day average 10 requests per second. A stated burst assumption of five times the average gives a scenario of 50 requests per second. If 86,400 of the daily requests each store 2,000 bytes for 30 days, logical storage is about 5.2 GB before other storage costs. Decide which of these quantities could change the design before sizing components.

## Check how the system behaves when stressed

For each failure that could change the design, identify the affected user flow, the first dependency or resource to fail, the user-visible result, the recovery path, and a signal that would verify it. Check the following cases when relevant:

- A slow dependency consumes the request's time budget. Decide how the caller stops waiting and what the user sees.
- A write succeeds but its response is lost. Check whether repeating the operation would duplicate side effects before proposing a retry.
- Incoming work outpaces processing. Identify where the backlog grows, how the system limits it, and how long recovery might take after the peak.

Start with the failure or capacity limit that matters most. Record the assumption, the proposed mitigation, and the smallest measurement or test that can validate it.

Background references from Proyecto 26: [rough capacity estimation](https://github.com/proyecto26/system-design-skills/blob/main/skills/back-of-the-envelope/SKILL.md) and [resilience and failure](https://github.com/proyecto26/system-design-skills/blob/main/skills/resilience-failure/SKILL.md).
