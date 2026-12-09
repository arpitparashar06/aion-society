# AION contributor instructions

## Before starting work

1. Read the [release brief](docs/idea.md) to identify the user outcome and the scope of this release.
2. Check the [decision log](docs/decisions.md) for adopted choices, superseded entries and open questions. Keep proposed choices distinguishable from decisions the team has made.
3. Find the owner and phase below. Read that phase’s prerequisites, build tasks, local test and exit gate. Check the repository and existing test evidence before assuming a gate has passed.
4. For a change that crosses subsystems, trace the producer and consumers in the [data flow](docs/flow.md), then use the payloads, authorization rules and failure behavior in the [technical plan](docs/technical.md).

## Ownership

| Backend owner | Workstream | Individual plan |
|---|---|---|
| Arpit | Kernel, scheduling, policy, budgets, API and event stream | [Arpit’s phases and gates](docs/implementation-arpit.md) |
| Ansh | Agent runtime, model adapters, routing, messaging and usage reporting | [Ansh’s phases and gates](docs/implementation-ansh.md) |
| Bhumi | Persistence, scoped memory, context, provenance and artifact versions | [Bhumi’s phases and gates](docs/implementation-bhumi.md) |
| Haragam | Tool gateway, isolated execution, domain profiles and validation | [Haragam’s phases and gates](docs/implementation-haragam.md) |

A separate frontend member builds the React client. Arpit owns its backend contract and supplies API and event fixtures for the handoff. For the broader design rationale, consult the [product architecture](docs/architecture.md). For the original subsystem responsibilities and handoffs, consult the [backend team division](docs/AION_Backend_Team_Division.md).

## While implementing

- Work against the published contracts and use fixtures when a partner subsystem is still in development. When changing a shared contract, update its schema and examples together and request review from affected consumers.
- Keep authorization and budget admission in the kernel, execution behind the gateway, and evidence in project-scoped storage. Return versioned artifact references and validation results across subsystem boundaries.
- Record project decisions made by a person or agent in the decision log when they are made. Include the decision-maker, rationale and affected work. Update the relevant plan or data-flow description when behavior changes.

## Before advancing

Run the local test in the owner’s phase plan and record the fixture, expected result and observed result. A passing local gate opens the owner’s next phase within the same three-phase block.

Hold the first team integration check once **all four backend owners finish Phase 3**. Its joint coding, recovery and denial exercises must pass before anyone starts Phase 4. Hold the release integration check once **all four finish Phase 6**. Use the [shared integration exercises](docs/technical.md#shared-integration-checkpoints) to verify the paper workflow, frontend handoff and release evidence.
