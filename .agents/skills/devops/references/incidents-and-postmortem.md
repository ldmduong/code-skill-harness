# Incidents, Disaster Recovery, and Postmortems

## 1. Infrastructure incidents
When asked to handle an outage or degraded performance, work through these steps:
1. **Assess the impact.** Determine which users and services are affected and whether data is being lost.
2. **Prioritize restoring service.** Consider rolling back the latest deployment, adding capacity, restarting the failing service, or failing over to another region or instance. Investigate the root cause after recovery.
3. **Check each layer.** Start with the network, then infrastructure such as nodes and resources, application logs and metrics, and finally data.
4. **Record the timeline.** Capture when the issue was detected, what actions were taken, and when service recovered.

## 2. Disaster recovery
- Define the recovery time objective (RTO), how much downtime is acceptable, and the recovery point objective (RPO), how much data loss is acceptable, for each system. Use those objectives to select a backup and failover strategy.
- Test backup restoration periodically. A successful restore is the evidence that a backup works.
- Maintain runbooks for common incidents so the person on call can respond without waiting for a specialist.

## 3. Postmortem after a serious incident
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
