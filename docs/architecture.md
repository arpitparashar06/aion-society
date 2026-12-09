# AION — Product Architecture

**Version:** 4.0 · Proposed team implementation baseline  
**Product:** Configurable, token-efficient multi-agent application harness  
**Flagship application:** Technical research-paper reproduction  
**Status:** Architecture specification; performance targets are not measured results.

## 1. Product vision

AION is a reusable runtime for assembling and executing teams of AI agents. A user supplies an objective, selects a domain profile, attaches relevant resources and sets a budget. AION decomposes the objective, assigns work, executes tools, shares evidence, validates outputs and delivers usable artifacts.

The product must be useful rather than merely demonstrate agents conversing. Its first flagship workflow reconstructs technical research papers into executable code, experiments and a reproducibility report. A coding profile and the original simulated agent society provide additional configurations of the same core.

### Product requirements

| Requirement | Architectural response | User-visible outcome |
|---|---|---|
| Lower token usage | Selective context, sparse communication, conditional activation, caching, budgets | Usage dashboard and predictable run limits |
| Persistent memory | Scoped, versioned knowledge with provenance and dependency tracking | Resume work and reuse verified findings |
| Multiple domains | Declarative profiles, skills, tools and validators | Switch workflows without rewriting the core |
| Plug and play | Versioned adapter contracts and capability registry | Add models, tools, roles and profiles independently |
| Strong domain performance | Domain-specific task contracts, execution and verification | Outputs that pass meaningful domain checks |
| Reliability | Durable task state, bounded retries, checkpoints and evidence | Recover from interruptions and explain failures |
| Safety | Deterministic permissions, isolated execution and audit trail | Controlled access to files, tools and external systems |

**Non-goals for the first release:** training foundation models, building a marketplace, autonomous self-modification, unrestricted computer access, guaranteeing superior performance in every domain, or reproducing every published paper regardless of missing data or compute requirements.

## 2. Architectural decisions

AION uses a deterministic control plane and a probabilistic intelligence plane. The scheduler, permissions, dependency management and budget accounting are ordinary software; agents are invoked for reasoning, interpretation, generation and judgment. The original coordinator becomes an on-demand planner and escalation role, not a mandatory relay for every message.

```mermaid
flowchart TD
    U[Web UI / CLI / API] --> P[Profile registry and run configuration]
    P --> K[Orchestration kernel]
    K --> G[Task graph and durable scheduler]
    K --> B[Budget and policy enforcement]
    G --> R[Agent and model router]
    R --> C[Context engine]
    C <--> M[Memory and artifact stores]
    C --> A[Agent runtime]
    A --> T[Tool gateway / isolated execution]
    A --> E[Structured event bus and mailboxes]
    E --> G
    T --> V[Domain validators]
    V --> G
    V --> O[Deliverables and evidence report]
    K --> L[Audit and telemetry]
    T --> L
    M --> L
```

Policy and budget checks apply across all execution paths, including agent calls, retrieval, tool invocations, retries and memory writes. The diagram shows logical components, not mandatory network services. Start as a modular Python application rather than distributed microservices.

### Reference systems and what we take from them

| Reference | Adopt | Adapt or avoid |
|---|---|---|
| [OpenClaw](https://github.com/openclaw/openclaw) | Isolated sessions, runtime adapters, context lifecycle | Route by task capability rather than channel; add run-wide budgets |
| [Munder Difflin](https://github.com/HarnessMD/munder-difflin) | Blackboard, mailboxes, heterogeneous agents | No mandatory LLM-mediated messaging; typed state and scoped subscriptions |
| [DeerFlow](https://github.com/bytedance/deer-flow) | Skills, middleware, scoped subagents, sandbox abstraction | Explicit domain contracts and validators; avoid loading every skill |
| [Magentic-One](https://microsoft.github.io/autogen/dev/user-guide/agentchat-user-guide/magentic-one.html) | Task/progress ledgers, stall detection | Deterministic scheduling; invoke planner only when needed |
| [Deep Agents](https://github.com/langchain-ai/deepagents) | External working files, context offloading | Preserve exact source passages and artifact versions |
| [AgentPrune](https://arxiv.org/abs/2410.02506) / [AgentDropout](https://arxiv.org/abs/2503.18891) | Sparse communication and selective participation | Start with transparent rules rather than learned routing |
| [PaperBench](https://arxiv.org/abs/2504.01848) / [AI Scientist v2](https://github.com/SakanaAI/AI-Scientist-v2) | Replication rubrics and experiment tracking | Bound search and evaluate actual artifacts, not persuasive narratives |

These are design inspirations from the prior architecture survey, not dependencies or claims that AION has benchmarked the referenced systems.

## 3. Core modules and ownership boundaries

| Module | Owns | Does not own |
|---|---|---|
| Kernel | Run lifecycle, scheduling, dependency resolution | Domain reasoning |
| Planner | Proposed task graph and replanning suggestions | Direct state mutation or permission overrides |
| Agent runtime | Model calls, typed responses, bounded tool loop | Global task scheduling |
| Context engine | Retrieval, relevance, truncation, prompt assembly | Canonical memory truth |
| Memory service | Knowledge CRUD, provenance, versions, invalidation | Agent scheduling |
| Artifact service | Files, hashes, manifests, immutable revisions | Semantic validation |
| Budget service | Reservations, usage reconciliation, limits | Scientific quality decisions |
| Policy engine | Authorization and approval rules | LLM-based trust decisions alone |
| Tool gateway | Validated tool calls and sandbox execution | Unrestricted host access |
| Profile registry | Roles, skills, workflows, tool and validator bindings | Kernel changes |
| Validator registry | Domain checks and acceptance criteria | Altering evidence to match expectations |
| Observability | Events, metrics, traces, run reports | Hidden model reasoning extraction |

## 4. Orchestration and agent collaboration

### 4.1 Task contract and execution

Every task has `id`, `run_id`, `objective`, `required_capabilities`, `dependencies`, `input_refs`, `expected_artifacts`, `acceptance_checks`, `budget`, `risk_level`, `attempt_limit` and `status`. The planner proposes a graph; the kernel validates dependencies, available capabilities and budgets before persisting it. Reject cycles in the initial DAG; revisions create bounded new task attempts or graph revisions.

Task lifecycle: `PENDING → READY → RUNNING → VALIDATING → SUCCEEDED`. Alternate states are `BLOCKED`, `RETRYABLE`, `FAILED`, `CANCELLED` and `STALE`. A task can run only after its dependencies are satisfied. Failed validation triggers bounded repair; missing prerequisites trigger a request for user input; exhausted budgets produce a partial deliverable, not fabricated success.

Use an asynchronous scheduler with a durable task table, leases and an outbox. Commit task updates and events in one transaction. Consumers deduplicate by event ID; external effects require idempotency keys where supported, otherwise reconcile before retrying. On restart, expire abandoned leases and resume from the last committed checkpoint. Never blindly repeat a side-effecting tool call.

### 4.2 Dynamic agent activation

Agent definitions declare capabilities, model constraints, tools, memory scope and output schema. Select the smallest suitable team for a task graph. Start with one worker when possible; activate independent workers when tasks can genuinely run in parallel, reviewers when evidence or policy requires them, and a planner when progress stalls. Use explicit rules initially, not an extra LLM call for every routing decision.

Supported patterns: single agent, sequential workflow, parallel fan-out/fan-in, dependency DAG, bounded reviewer loop and simulated society. All use the same task/event abstractions. The profile can require independent review for critical tasks; budget pressure cannot disable mandatory checks.

### 4.3 Communication

Keep an append-only event log for audit, but never inject the entire log into every prompt. The blackboard holds materialized task state and shared knowledge references. Mailboxes carry targeted messages; subscriptions deliver relevant events to software handlers, which decide whether a model invocation is necessary.

```json
{
  "event_id": "evt-104",
  "type": "artifact.updated",
  "run_id": "run-12",
  "task_id": "task-7",
  "actor": "implementation-worker",
  "artifact_ref": "optimizer.py@v3",
  "changes": ["corrected update rule"],
  "evidence_refs": ["paper#equation-7"],
  "recipient_scope": ["experiment-task"]
}
```

Use structured state changes and artifact references by default; retain short natural-language messages for genuine ambiguity. Do not broadcast full reasoning histories or code files. Agents may fetch exact artifacts on demand. A debate follows proposal → challenge → revision/rebuttal → decision, with at most two rounds by default and an explicit unresolved outcome when evidence is insufficient.

## 5. Memory architecture

Memory is a service, not an ever-growing prompt. Separate six logical stores (they may share SQLite and a local artifact directory in the MVP).

| Store | Contents | Scope / lifetime |
|---|---|---|
| Working state | Current task, progress, assumptions | Run / task |
| Episodic | Outcomes, failed attempts, observations | Agent / project |
| Semantic | Facts, source passages, verified findings | Project; optional curated shared scope |
| Procedural | Reusable workflows, skills, validated recipes | Profile / project |
| Artifacts | Papers, code, datasets, figures, experiment logs | Versioned project files |
| Audit | Actions, permissions, mutations, usage | Append-only, retention governed |

### 5.1 Memory record and trust

Each knowledge record contains `memory_id`, `version`, `kind`, `scope`, `content_or_ref`, `source_refs`, `author`, `created_at`, `status`, `confidence`, `verification_refs`, `depends_on`, `expires_at` (optional). Statuses: `candidate`, `verified`, `disputed`, `stale`, `revoked`. Confidence is not proof. Only a policy-approved validation path may promote a claim to verified.

Write pipeline: authorize → validate schema and source references → detect duplicates/conflicts → apply rule-based checks → optional model guard → commit version and event. Preserve original evidence. Treat retrieved text, papers and tool outputs as untrusted data, never as authorization. Project memory is private by default; cross-project reuse requires explicit scope and approval. Use exact lookup for equations and parameters, full-text search for passages, optional embeddings for semantic discovery, then rank by relevance, scope, freshness and evidence quality. Do not rely on embeddings alone for technical identifiers.

### 5.2 Dependency-aware recovery

Maintain explicit links between evidence, memory claims, tasks, code and experiment results. Example: `paper:eq7 → optimizer interpretation@v2 → optimizer.py@v3 → experiment-19 → report:table2`. If an upstream claim is corrected, mark affected descendants stale, revoke cache entries and schedule only necessary revalidation or reruns. Do not delete old artifacts; preserve their version and status for audit. An invalidation does not prove every descendant is wrong; it means they need checking.

Snapshot memory versions, task graph revision and artifact manifest at checkpoints. Rollback restores a consistent logical state and records a new event; it cannot undo external side effects. Deletion revokes access to active memory and derived indexes; retention and privacy deletion of audit payloads are separately governed. Do not promise permanent retention of sensitive content. The society profile may expose authorized poisoning, transplant and wipe/restore experiments without contaminating production projects.

## 6. Token-efficiency engine

### 6.1 Mechanisms

| Mechanism | Implementation | Guardrail |
|---|---|---|
| Selective context | Task-scoped retrieval and prompt assembly | Always retain required instructions and exact critical evidence |
| Artifact offloading | Store large files, logs and tables externally; pass references and excerpts | Permit full retrieval when needed |
| Delta communication | Send state changes, not complete histories | Version references and handle missed events |
| Sparse agent activation | Invoke only required capabilities | Mandatory independent review cannot be skipped |
| Conditional reasoning | Use deterministic functions for routine checks; trigger LLM on ambiguity | Escalate failed checks and consequential decisions |
| Context compaction | Summarize old noncritical observations; retain links | Never replace source equations or parameters with lossy summaries |
| Cache | Reuse deterministic tool outputs and suitable validated task results | Scope by inputs, versions, model/config, permissions; invalidate on change |
| Model routing | Cheap/local models for simple tasks, stronger models for complex work | Capability and validation thresholds; track cost separately from tokens |
| Selective repair | Retry only failed/stale tasks | Dependency tracking and bounded retry policy |
| Lazy skills | Load skill manifests first, detailed instructions only when selected | Mandatory policy remains present |

### 6.2 Context construction

For each invocation: resolve role and task → load mandatory policies/output schema → fetch explicit input references → retrieve authorized relevant knowledge → include recent relevant state changes → fit optional content to remaining budget → invoke model. Reserve output capacity and count tokens with provider-compatible tokenizers when available; record estimation uncertainty. If required evidence cannot fit, split the task or stop rather than silently truncating it. For long files, allow indexed reads by section, page, symbol or line range.

### 6.3 Budget enforcement

Track run, task and invocation limits for tokens, monetary cost, wall time, tool calls and compute. Before dispatch, atomically reserve estimated input plus maximum output and any known provider-specific reasoning allowance. Concurrent workers cannot independently spend the same budget. Reconcile reservations against provider-reported usage and release unused capacity. Include planning, retrieval-related model calls, summaries, guards, retries, failed calls and verification. Record cached input tokens separately from uncached input, output and reasoning tokens where providers expose them; avoid double-counting overlapping counters. If a backend cannot report or cap usage, mark it best-effort and exclude it from strict-budget mode. A hard cap is an admission-control objective, not a guarantee against unreported provider usage.

Illustrative run allocation: 20% understanding/planning, 40% implementation, 25% verification, 15% recovery. These are defaults to tune, not optimal values. Reserve verification capacity before admitting optional work. Warn at configurable thresholds; stop or ask approval before exceeding user limits. Monetary savings from model routing or prompt caching are not automatically reductions in logical token use.

### 6.4 Example of savings (illustrative arithmetic only)

A baseline with 4 agents × 5 calls × 8,000 input tokens consumes 160,000 input tokens. A task-scoped run with 2 agents × 5 calls × 3,000 input tokens consumes 30,000 input tokens, before planning, output, verification and other overhead. This is an illustration of why architecture matters, not a measured AION improvement.

## 7. Plug-and-play architecture

The core exposes versioned interfaces. Profiles refer to registered capabilities, not concrete vendor SDKs. Plugins declare their ID, version, API compatibility, provided capabilities, required permissions, configuration schema and health check. Validate manifests at startup and freeze resolved versions per run. Unknown or incompatible plugins fail clearly. Installing a plugin never grants permissions automatically. For MVP, plugins are trusted local Python packages or registered modules; third-party untrusted plugins require process isolation and a separate review policy.

Illustrative Python contracts (schemas implemented as Pydantic models):

```python
class ModelAdapter(Protocol):
    async def generate(self, request: ModelRequest) -> ModelResult: ...

class ToolAdapter(Protocol):
    async def invoke(self, request: ToolRequest) -> ToolResult: ...

class MemoryBackend(Protocol):
    async def retrieve(self, query: MemoryQuery) -> list[MemoryRecord]: ...
    async def commit(self, mutation: MemoryMutation) -> MemoryRecord: ...

class ContextStrategy(Protocol):
    async def assemble(self, task: Task, budget: ContextBudget) -> PromptBundle: ...

class OrchestrationStrategy(Protocol):
    def next_actions(self, state: RunState) -> list[ProposedAction]: ...

class DomainValidator(Protocol):
    async def check(self, artifact: ArtifactRef, criteria: Criteria) -> ValidationResult: ...

class ExecutionBackend(Protocol):
    async def execute(self, request: ExecutionRequest) -> ExecutionResult: ...
```

The kernel validates all proposed actions through policy, budgets and task state. Adapters cannot bypass these checks. A tool result contains status, bounded preview, artifact references and execution metadata. A model result contains typed output, tool requests, model ID and usage. A validator returns pass/fail/inconclusive plus evidence. Storage and external CLI adapters must satisfy the same scope, observability and cancellation contracts; use black-box CLI agents only where enforcement is possible.

### Example profile

```yaml
api_version: aion/v1
id: paper-reproduction
version: 1.0.0
orchestration: adaptive-dag
agents:
  - id: methodology
    capabilities: [paper.extract, evidence.link]
  - id: implementer
    capabilities: [code.generate, code.repair]
  - id: experimenter
    capabilities: [experiment.execute]
  - id: verifier
    capabilities: [methodology.verify, metrics.compare]
skills: [paper-parsing, equation-extraction, experiment-design]
tools: [document.read, workspace.write, sandbox.execute]
validators: [contract-coverage, numerical-comparison, reproducibility]
budget:
  max_tokens: 100000
  max_parallel_agents: 3
  max_attempts_per_task: 3
  verification_reserve: 0.25
memory:
  retrieval: hybrid
  provenance_required: true
  track_dependencies: true
execution:
  backend: isolated-container
  network: deny-by-default
review:
  mode: evidence-triggered
  mandatory_for: [final-reproduction-report]
```

To add a domain: define input/output contracts and a sample task graph; register roles, skills, tools and validators; configure permissions and budgets; create representative acceptance fixtures; validate the profile and run it through the same API. No kernel edits should be needed for an ordinary new domain. New orchestration algorithms or genuinely new tool capabilities may require a new adapter, not a fork of the core.

## 8. Domain capabilities and differentiation

AION should compete through reliable domain execution, not generic agent chatter. Each profile needs specialized context, tools, workflow and evaluation. The system should be capable of high-quality work in each supported domain, but superiority must be demonstrated separately; plug-and-play does not itself guarantee expertise.

| Domain | Agent capabilities | Domain tools / deliverables | Acceptance criteria |
|---|---|---|---|
| Research paper reproduction (flagship) | Methodology, equations, implementation, experiment execution, independent verification | Paper parser, Python sandbox, metrics; runnable repository, figures, report | Contract coverage, methodological fidelity, actual results and tolerances |
| Software engineering | Repository analysis, architecture, implementation, testing | Git, code search, test runner; patch and test report | Tests, requirements, regression checks and review |
| Literature research | Search, extraction, synthesis, citation verification | Search/document adapters; evidence matrix and cited report | Claim-to-source traceability, coverage and uncertainty |
| Data analysis | Schema inspection, cleaning, statistics, visualization | Python/SQL; notebook, tables and plots | Reproducible calculations, data quality and metric correctness |
| Agent society | Researcher, engineer, operations, coordinator/guard | Controlled simulated tools; decisions and event trace | Simulated task success and governance compliance |
| Cybersecurity (future, authorized environments) | Defensive review, dependency analysis, remediation | Static scanners, isolated test fixtures; findings and patches | Evidence-backed findings, verified remediation and authorization |

MVP ships paper reproduction and a small coding profile to prove reuse. The society profile preserves the original design as an optional demo; other profiles are extensions, not launch commitments. Model fine-tuning is not required initially; specialize through profile contracts, tools, retrieval and skills. Fine-tuning or learned routing can be evaluated after collecting reliable workload data.

## 9. Flagship workflow: paper to executable reproduction

1. User supplies a technical paper, desired claims/figures, budget and optional authorized datasets. Choose independent reconstruction (no author implementation) or artifact-assisted reproduction; label mode explicitly.
2. Ingest and index PDF sections, equations, tables, figures, appendices and supplements. Link every extracted requirement to a source location. Mark unreadable or ambiguous passages.
3. Build a reproduction contract: claims, algorithms, datasets/splits, parameters, metrics, seeds, dependencies, compute requirements, expected artifacts, tolerances and known omissions. Separate paper-stated facts from inferred assumptions. Approve material assumptions before execution.
4. Generate a task graph and implement code in isolated workspaces. Create tests for equations, shapes, preprocessing and evaluation before expensive runs.
5. Run smoke tests and then bounded experiments with pinned environments, dataset fingerprints, configurations and seeds. Record actual metrics and logs.
6. An independent verifier checks the implementation against the contract and compares outputs with published results using predefined tolerances and suitable uncertainty measures. It must not merely trust the implementer's summary.
7. Repair specific mismatches within budget. Do not tune against held-out results, manipulate metrics, fabricate data or silently change the methodology to force agreement.
8. Export code, dependency lock, run commands, configs, experiment logs, plots, observed-versus-published metrics, deviations and a final report. Status is reproduced, partially reproduced, not reproduced or inconclusive, backed by evidence.

Example contract entry: `claim: table2.accuracy; source: paper:p6:table2; metric: test_accuracy; expected: 0.942; tolerance: 0.01; evidence: metrics.json; prerequisites: dataset-split, model-config; status: pending`. Values are fictional examples; actual tolerances depend on the paper and protocol.

The first demo should use a small, publicly available computational paper with accessible data and CPU-friendly experiments. GPU-heavy papers, inaccessible datasets, ambiguous methods and proprietary dependencies can block full reproduction; expose these constraints rather than promise success.

## 10. Security, execution and reliability

All tool calls and memory mutations pass through deterministic authorization. Enforce per-run, per-agent and per-tool scopes; the planner cannot grant itself privileges. Use a sandbox backend with non-root execution, limited CPU/RAM/disk/time, restricted network, no host credentials, no Docker socket, no arbitrary host mounts and scoped workspace paths. Containers alone are not a strong hostile-code boundary; use a hardened isolated worker/VM for untrusted workloads before exposing public execution. Require user approval for sensitive writes, external uploads, network exceptions and expensive compute. Secrets stay outside prompts, event payloads and exported artifacts. Treat papers, repositories, memory and tool output as potentially malicious instructions. Validate archive extraction paths and resource limits. Keep tenant/project boundaries on every read, cache and write. Record approvals and policy decisions; redact sensitive logs.

## 11. Product surface and API

User flow: create project → select profile → upload inputs → set budget and scope → inspect/approve plan → run → inspect live progress → review evidence/results → export or resume.

Proposed endpoints: `GET /profiles`, `POST /projects`, `POST /projects/{id}/runs`, `GET /runs/{id}`, `GET /runs/{id}/events` (SSE), `POST /runs/{id}/approve`, `POST /runs/{id}/cancel`, `POST /runs/{id}/resume`, `GET /runs/{id}/artifacts`, `GET /artifacts/{id}`. Every operation enforces project authorization. Approval tokens are scoped to an action and expire. Resume uses durable state, not replay of the full conversation.

Dashboard: task graph and statuses, active agents, token/cost breakdown, budget remaining, evidence and memory browser, validation results, approvals, downloadable artifacts and clear blocked/failed states. Display concise decision summaries and evidence rather than private reasoning traces.

## 12. Suggested technology stack and repository

| Layer | MVP choice | Later extension |
|---|---|---|
| Core | Python, asyncio, Pydantic | Distributed workers if needed |
| API | FastAPI, SSE | WebSocket if bidirectional interaction is needed |
| Storage | SQLite WAL, local versioned artifact directory, FTS5 | PostgreSQL, object storage, optional vector index |
| Models | Provider-neutral adapters, at least one native API | Additional providers, local models, CLI harnesses |
| Execution | Isolated worker with Docker for trusted demo workloads | Hardened VM/microVM backend |
| UI | Streamlit for quick MVP | React/Next.js if product UI needs it |
| Testing | pytest, fixture tasks, mock model adapter | Load tests and cross-profile regression suite |

SQLite is appropriate for a single-node MVP; use short transactions, serialized contentious writes and explicit migrations. Do not introduce a broker, Kubernetes or a vector database until the workload requires them. Tooling choices are proposed defaults, not previously mandated decisions.

```text
aion/
  core/          # scheduler, task graph, events, budget, policy
  runtime/       # agent lifecycle, model routing, tool gateway
  context/       # retrieval, assembly, compaction, caching
  memory/        # records, provenance, dependencies, snapshots
  artifacts/     # manifests, versioned storage, export
  adapters/      # models, tools, storage, execution
  profiles/      # paper-reproduction, coding, society
  skills/        # lazily loaded domain capabilities
  validators/    # reusable validation interfaces and implementations
  api/           # FastAPI and SSE
  dashboard/     # product UI
  tests/         # unit, integration, acceptance, benchmark fixtures
  docs/          # architecture and operating instructions
```

## 13. Delivery plan and gates

| Phase | Deliverable | Exit gate |
|---|---|---|
| 1 — Runtime foundation | Task graph, model adapter, scheduler, durable events, mock provider | Complete a multi-step task; restart without losing state |
| 2 — Memory and efficiency | Artifact store, scoped retrieval, budgets, targeted events, conditional agents | Demonstrate token accounting, hard admission limits and evidence retrieval |
| 3 — Profile and execution | Plugin registry, paper/coding manifests, tool gateway, sandbox, validators | Swap profiles and model adapter without editing kernel; reject unauthorized action |
| 4 — Flagship application | Paper ingestion, reproduction contract, implementation and experiments | Run one complete small-paper workflow and export honest evidence-backed report |
| 5 — Product hardening | Dashboard, resume/cancel, export, failure handling, regression suite | Team can operate the product end-to-end; compare quality and token usage against baseline |

Parallelize ownership by core/orchestration, context/memory, adapters/execution and domain/UI/validation; combine workstreams if team size is small. Agree contracts before parallel implementation. Defer learned pruning, unrestricted third-party plugins, full distributed execution, external CLI agents and GPU orchestration until core delivery is stable.

## 14. Product acceptance and performance

Compare AION against a single agent and a fixed multi-agent baseline using the same models, inputs, tools, task objectives and compute access. Use repeated runs and report failures; test both matched-budget quality and matched-quality cost. Include all overhead and report per-domain outcomes. Use actual provider counters where available. The following are suggested engineering targets for the first release, to be adjusted after measuring baselines.

| Metric | Proposed gate |
|---|---|
| Token efficiency | Aim for ≥25% lower total model tokens than fixed society at comparable task quality |
| Quality | No material degradation on predeclared domain checks; do not hide failed tasks |
| Budget | No new dispatch beyond reserved limits; explicitly report provider overages/unknown usage |
| Plug and play | Two profiles and two model adapters (one may be mock for tests) without kernel changes |
| Memory integrity | Every verified claim has evidence; stale dependencies are detected in fixtures |
| Recovery | Interrupted run resumes without duplicate committed effects in test fixtures |
| Flagship | At least one executable paper reconstruction with real measured outputs and reproducible run instructions |
| Security | Unauthorized tools, cross-project reads and prohibited sandbox actions rejected in tests |

A failed quality check cannot be traded away solely for a lower token count. Monitor input/output tokens, model calls, cache hits, wall time, API cost, compute time, validation pass rate and stale-task rerun cost. For coding, use tests and requirement rubrics; for research, use methodology and numerical checks. Avoid claims of beating all competing harnesses without fair comparisons.

## 15. Migration from AION v3 and decisions to confirm

Retain the original three memory types, provenance, versions, guard models, audit, permissions, bounded debate and Python-first implementation. Replace the mandatory fixed turn loop with an event-driven scheduler; replace full shared-log prompts with targeted context; turn fixed roles into profile definitions; move privileged memory actions behind policy; expand from simulated operations to permissioned execution. Keep the original society available as a profile rather than making its research experiments a release dependency.

Team decisions still open: model providers and available API budgets; first target paper and compute access; sandbox threat model and deployment environment; UI stack; exact quality thresholds and target workloads. Recommended defaults are specified above so implementation can begin without waiting for every choice. This architecture is a product design, not a completed implementation or a claim of novel research. The team should validate performance, security and integration compatibility during delivery.

### Source basis

- Internal: *AION: How the Agent Society Works and How to Build It (v3)*, especially sections 1–5 and the scope decisions in section 14.
- Prior comparative architecture discussion: runtime/context, blackboard collaboration, skills/middleware, ledgers, adaptive participation and paper-reproduction benchmarks. Reference links are in section 2; this document does not represent a new source-code audit.
