# Project data flow

Follow one run from a user's inputs to an exported result. The coding and paper profiles share the same path. Profile configuration supplies the task graph, tools and acceptance criteria. The service names below identify ownership boundaries within one backend. See [technical contracts](technical.md#version-one-boundary-contracts) for payload fields.

```mermaid
flowchart TD
    UI[Frontend] -->|inputs, objective, scope, budget| API[FastAPI and kernel · Arpit]
    API -->|authorized upload| S[Artifacts and repositories · Bhumi]
    API -->|AgentRequest and reservation| R[Agent runtime · Ansh]
    R -->|scoped task and context budget| C[Context and memory · Bhumi]
    C -->|PromptBundle and evidence refs| R
    R -->|bounded prompt| M[Model adapter]
    M -->|typed output and usage| R
    R -->|ToolRequest| G[Tool gateway · Haragam]
    G -->|authorize action| API
    API -->|decision bound to operation| G
    G -->|approved execution| W[Restricted worker]
    W -->|outputs and logs via gateway| S
    S -->|versioned evidence| V[Independent validator · Haragam]
    V -->|ValidationResult| API
    G -->|ToolResult and artifact refs| R
    R -->|AgentResponse and usage| API
    API -->|state and outbox transaction| S
    API -->|snapshot, SSE, export ref| UI
```

| Step | What moves | What the next owner can rely on |
|---|---|---|
| 1. Create and upload | The client creates a project, uploads the paper or coding inputs, then submits their version references with the profile, objective, scope and limits. | Bhumi stores immutable bytes and a scoped manifest. Arpit returns a stable run ID. |
| 2. Plan and admit | The kernel validates references, graph dependencies, capabilities and budgets. It records the plan and any required approval, leases a ready task and reserves resources. | Ansh receives the task, role, deadline, reservation and expected evidence. Dependent tasks wait for their prerequisites. |
| 3. Assemble and reason | Bhumi resolves exact inputs, relevant memory and state changes within the task's context budget. Ansh sends the bounded prompt to the selected adapter. | The runtime validates model output, records usage and returns a typed answer or proposes a tool action. Other agents receive targeted messages. |
| 4. Authorize and execute | Haragam checks the proposed tool schema and requests Arpit's policy and budget decision. A sensitive action waits for its scoped approval. A denial returns a structured result before worker launch. | An approved worker receives scoped inputs, resource limits and an operation key. Its exit status, actual usage and output refs return through the gateway. |
| 5. Store and validate | Bhumi stores versioned code, logs and measurements. Haragam's validator reads exact versions and compares observations with predefined criteria. | Arpit receives pass, fail or inconclusive with evidence. An authorized memory mutation can link a finding to its sources. The kernel releases dependencies, requests bounded repair or preserves partial results. |
| 6. Observe and export | Arpit reconciles reserved and actual usage. Each state change commits with its outbox event. The frontend reads snapshots, follows SSE and downloads authorized artifacts. | Users can inspect the validation evidence and retrieve an export by version. A reconnecting client resumes from its last event ID. |

## Follow one paper claim

A table cell in the uploaded paper supplies a published value and source locator. The methodology role records these in a reproduction contract alongside the metric, dataset split, seed, tolerance and material assumptions. After approval, the worker produces a measured value and logs under a pinned configuration. The verifier reads the contract and measurement artifacts independently. The report carries the comparison, deviations, claim verdict and evidence versions. The export includes the commands and inputs needed to repeat that comparison. The coding profile follows the same route with a code artifact, test fixture and test results.

## Failure and recovery paths

- **Missing inputs or budget.** The kernel records the blocking reason, preserves committed artifacts and exposes the state to the client. An approval or replenished budget is checked before new work starts.
- **Interrupted execution.** On restart the kernel loads the committed graph and leases. The gateway looks up the operation receipt. A known result can be consumed once. An uncertain external effect stays blocked for reconciliation.
- **Corrected evidence.** Bhumi appends the corrected version, follows dependency links and invalidates affected cache entries. Arpit schedules the stale descendants for revalidation. Prior versions remain traceable.
- **Decision history.** Runtime approvals and usage decisions are recorded under their run and project scope. Contributors record choices that change the project in the [decision log](decisions.md).
