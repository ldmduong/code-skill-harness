---
name: system-design
description: Design or evaluate software architecture across components. Use to decide system boundaries, data flow, interfaces, reliability, scaling, or how to evolve an existing system safely.
---

# System Design

## Establish the decision

- Identify the user-facing goal, current design or starting point, and the decision the user needs to make. For an existing system, use the [read-code workflow](../read-code/SKILL.md) to verify the relevant components, interfaces, and constraints.
- Separate requirements from assumptions. Identify the constraints that drive this decision, such as expected traffic, latency, availability, data sensitivity, budget, or team capacity. If a missing fact would change the recommendation, ask for it or give a conditional recommendation. Label estimates and show the assumptions that drive them.
- For a full design, state the core user flows and what is outside the current scope. Define measurable targets for the flows whose performance or reliability drives the decision.

## Design around the important flows

- Start with the smallest architecture that meets the requirements. Describe the main components, their responsibilities, where data enters and moves, and which component owns each important decision or record. Use a small diagram when it clarifies the flow.
- Compare credible options using the constraints that matter. For each major choice, explain what it improves, what it costs, and the observable signal that would justify revisiting it.
- Walk through the failure cases that affect the design, such as a dependency timing out, a write failing partway through, or traffic exceeding capacity. State what the user sees, how the system recovers, and what needs to be observed to confirm that it works. Cover access and data boundaries where they affect the design.
- When load or failure behavior could change the architecture, use the [capacity and failure reference](references/capacity-and-failure.md). Identify the first likely bottleneck or point of failure and the smallest check that would test it.
- For a change to a deployed system, describe the transition, compatibility needs, and a safe recovery path. Propose the smallest test, measurement, or prototype that would validate the riskiest assumption.

## Hand off the decision

Present the recommended design, its rationale, and the unresolved decisions or checks. If the user asks for an implementation plan, use the existing plan and conventions or the [Skill-harness plan template](../implement-task/templates/plan.md). Express the work as tasks with stable IDs, dependencies, and acceptance criteria `implement-task` can verify. When a project already has a linked source plan, use that plan as the reference.
