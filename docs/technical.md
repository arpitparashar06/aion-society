# AION backend · engineering decisions

Trace a request in the [project data flow](flow.md) and record contributor choices in the [decision log](decisions.md).

Read alongside [the release brief](idea.md), [the architecture](architecture.md) and [the team division](AION_Backend_Team_Division.md). The architecture defines product behavior. The division defines subsystem ownership. Use React + TypeScript from the division for the client. A separate frontend member owns its implementation. Backend acceptance uses the API directly, followed by a joint client smoke test.

## Deployment and ownership

One Python application hosts FastAPI, an asyncio scheduler and four importable subsystems. Run a separate restricted worker for approved experiments. Use Pydantic at boundaries, SQLite WAL with migrations for metadata, FTS5 for passage search, and a versioned local directory for artifact bytes. Use pytest and injected fakes for deterministic integration tests.

| Owner | Owns | Hands off |
|---|---|---|
| [Arpit](implementation-arpit.md) | core/, api/, shared contract releases | DAG dispatch, policy decisions, budget reservations, lifecycle commands, REST/SSE |
| [Ansh](implementation-ansh.md) | runtime/, provider adapters, prompts and role definitions | Typed agent results, model usage, targeted messages and action proposals |
| [Bhumi](implementation-bhumi.md) | storage/, memory/, context/, artifacts/ | Transactions, scoped reads, prompt bundles, evidence references, snapshots |
| [Haragam](implementation-haragam.md) | tools/, plugins/, execution/, validators/, domain profiles | Gateway, worker, measured outputs, validation and reproduction bundle assembly |

## Version-one boundary contracts

Use shared Pydantic models with schema version, stable IDs and scoped project/run identity. Authenticate the caller independently of submitted IDs. Consumers validate incoming payloads. Keep versioned success and failure examples alongside contracts. Additive optional fields preserve readers. Coordinate breaking changes with every consumer.

| Call or record | Required content and outcome |
|---|---|
| Kernel → runtime, execute_task(AgentRequest) | Task ID, objective, capabilities, dependency IDs, input refs, expected outputs, checks, risk, attempt limit, role, reservation and deadline. Return AgentResponse with status, outputs, proposals, model identity, usage and error. |
| Runtime → context, assemble(task, budget) | Return PromptBundle with mandatory policy/schema, exact evidence, recent relevant deltas, bounded excerpts, version refs, estimated tokens and uncertainty. Reserve output room. Split or block when mandatory inputs exceed capacity. |
| Runtime → gateway, invoke(ToolRequest) | Capability/version, scoped arguments, attempt and idempotency key. Kernel validates authority and available budget. Return ToolResult with status, execution ID, actual resources, artifact refs and error. |
| Gateway → storage, store(ArtifactCreate) | Authorize scope, stage bytes, hash and publish immutable version then commit manifest. Return ArtifactRef with project, ID, version, digest and media type. Readers resolve only committed manifests. Reconcile orphan bytes after interruption. |
| Memory service, commit(MemoryMutation) | Authorize mutation, validate references, detect conflict, append version and event together. Record kind, scope, author, time, source, status, verification refs and dependencies. Verification requires approved evidence. |
| Validator → kernel, receive_validation(ValidationResult) | Criterion ID, artifact version, measured and expected values, tolerance, pass/fail/inconclusive, evidence refs and reason. Kernel applies predeclared checks before completing or repairing a task. |
| Kernel → subscribers, RunEvent | Event ID, monotonic per-run sequence, type, task/run IDs, actor, state change, scoped recipients and refs. Commit with state mutation in an outbox. Resume SSE after Last-Event-ID and deduplicate on replay. |

Failures carry code, retryability, operation ID and bounded detail. Distinguish invalid input, denied, approval required, budget exhausted, provider failure, cancellation, timeout, resource exhaustion and uncertain external outcome. Apply one shared attempt/deadline allowance through nested calls.

## Scheduling, policy and recovery

Validate DAG acyclicity, capabilities, references and budget before activation. Tasks move from pending to ready, running, validating and succeeded. Track blocked, retryable, failed, cancelled and stale separately. Lease ready tasks atomically with a concurrency cap. Pause stops new leases. Cancel stops new work, signals running adapters and reconciles outstanding charges. Resume from graph revision, memory versions and committed artifact manifest. On lease expiry reconcile effects by operation key before retry. An unresolved effect blocks for inspection.

Reserve tokens, cost, time, tool calls and compute before dispatch in a short serialized transaction. Release unused reservations, retain actual provider counts and flag unknown usage or overages. Exhaustion preserves partial artifacts. Start with the smallest capable set of agents and explicit routing rules. Parallelize independent nodes. Enforce mandatory independent review and bounded repair. Target mailboxes by recipient and send references or deltas. Default debate limit is two rounds.

## Storage, context and execution

Separate working state, episodic observations, semantic claims, procedural recipes, immutable artifacts and audit events logically. Index exact identifiers and source locations as well as full text. Rank authorized results by relevance, freshness and evidence. Cache by scope, permissions, input versions and model/configuration. Traverse dependency links after corrections, mark descendants stale, evict derived caches and revalidate affected tasks. Preserve prior versions. Track candidate, verified, disputed, stale and revoked claims. Enforce revocation on lookup, search, cache and download.

Register trusted local plugins with version, API compatibility, capabilities, permission requirements, configuration schema and health check. Freeze resolved versions in the run manifest. Apply central policy to tools and memory writes. Sensitive writes, external uploads, network exceptions and expensive compute require expiring action-scoped approval. Treat retrieved text as data. Keep secrets out of prompts, SSE and exports.

Use a restricted non-root worker for reviewed demo code, with bounded CPU, RAM, disk and wall time, default-denied network, per-run workspace, no host secrets or Docker socket. Validate extraction destinations and file sizes. Require review before running generated code in the trusted demo environment. Untrusted public workloads require a hardened execution backend.

## API handoff

Expose GET /profiles, POST /projects, POST /projects/{id}/artifacts for uploads, POST /projects/{id}/runs, GET /runs/{id}, GET /runs/{id}/tasks, GET /runs/{id}/events, GET /runs/{id}/artifacts and GET /artifacts/{id}. Provide POST run actions approve, pause, cancel, resume and export under /runs/{id}/. Export returns a scoped artifact reference. Run creation returns a stable run ID and plan status. Snapshots include graph, approvals, budget totals, validation and terminal reason. Supply OpenAPI and recorded event fixtures including blocked, approval, partial and terminal outcomes. Test access denial for mismatched projects.

## Shared integration checkpoints

Each owner advances on local tests using the published contracts and fixtures. Hold two team integration sessions. Start each only when all four backend owners have passed the corresponding local phase gate. Record the commit, fixture version, command, expected and observed results. If an exercise fails, its owning subsystem fixes the issue and the team reruns the affected exercise. Passing the first session opens Phase 4 for everyone. Passing the second closes release acceptance.

| Session and exercise | Joint exercise and evidence |
|---|---|
| After Phase 3 · contract freeze | Round-trip one paper task and one denied action through all four owners’ fixtures. Agree error, cancellation, usage and ownership semantics. |
| After Phase 3 · foundations | Dispatch a two-step DAG through the mock model, persist a scoped result, restart and read it. Independently run an authorized worker smoke test. |
| After Phase 3 · integrated task | Real kernel, runtime, storage and gateway complete a coding fixture. Compare artifact digest and validator evidence. Reject its unauthorized variant before worker launch. Swap adapter by config. |
| After Phase 6 · flagship | Run one approved small paper through ingestion, assumptions, code, experiment, independent validation and export. Rerun the exported commands and compare within preset tolerance. |
| After Phase 6 · client handoff | Frontend member uses the real API to upload, approve, inspect events, reconnect, cancel/resume as applicable, view evidence and download export. Capture the corresponding API transcript. |
| After Phase 6 · release | Repeat both profiles, interrupt and recover an in-flight operation, exercise denial and budget exhaustion, and publish benchmark inputs, raw usage, costs, quality and failures. |

## Decisions to close during delivery

Arpit records agreed numeric limits and deployment scope during Arpit’s Phase 2. Ansh confirms a native provider, credential availability, model ID and pricing assumptions with Arpit before live integration. Haragam selects a CPU paper and coding fixture with accessible inputs, pinned dependencies, predeclared metrics, tolerances and rerun commands during Haragam’s Phase 3. Bhumi verifies input access and source locators. Set baseline workloads and quality rubrics before measuring. Compare repeated runs with identical model, tools, inputs and compute access, counting planning, review, retry and failed-call overhead. Report both matched-budget quality and matched-quality cost per profile.
