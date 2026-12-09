# AION Backend Team Division

## Four-member development plan

**Project:** AION v4\
**Backend baseline:** Python, FastAPI, asyncio and Pydantic\
**Frontend:** React + TypeScript\
**Purpose:** Divide backend development into four clearly owned
workstreams that can be developed in parallel and integrated through
shared contracts.

------------------------------------------------------------------------

# First-page summary: Who builds what?

AION's backend is divided into four functional workstreams. Each member
owns a subsystem, its implementation, tests and documentation. The
modules work together through agreed interfaces; they are not four
separate backends.

  -----------------------------------------------------------------------
  Team member             Workstream              Responsibility in one
                                                  sentence
  ----------------------- ----------------------- -----------------------
  **Member 1**            Core & Orchestration    Controls the
                                                  application: receives
                                                  runs, creates task
                                                  graphs, schedules work,
                                                  enforces budgets and
                                                  policies, and exposes
                                                  backend APIs.

  **Member 2**            Agent & Intelligence    Builds the agents:
                          Runtime                 manages their
                                                  lifecycle, connects LLM
                                                  providers, routes model
                                                  requests and supports
                                                  agent communication.

  **Member 3**            Memory, Context &       Gives AION persistent,
                          Storage                 traceable knowledge:
                                                  stores and retrieves
                                                  memories, assembles
                                                  efficient context and
                                                  manages artifacts and
                                                  data.

  **Member 4**            Tools, Execution &      Lets AION perform real
                          Validation              work: manages tools and
                                                  plugins, executes code
                                                  in isolation and
                                                  validates outputs and
                                                  research experiments.
  -----------------------------------------------------------------------

### How the four workstreams fit together

1.  **Member 1** receives a user objective and coordinates the run.
2.  **Member 2** supplies agents that reason about assigned tasks and
    request model or tool operations.
3.  **Member 3** supplies relevant memories, context, persisted data and
    artifact references.
4.  **Member 4** executes approved tools and code, then returns results
    and validation evidence.
5.  **Member 1** updates task state, handles dependencies and retries,
    and reports progress to the React frontend.

### Shared technical baseline

-   **Language:** Python
-   **API framework:** FastAPI
-   **Concurrency:** `asyncio`
-   **Contracts and validation:** Pydantic
-   **Frontend integration:** REST APIs and Server-Sent Events (SSE)
-   **Initial persistence:** SQLite WAL and a versioned local artifact
    directory
-   **Execution:** Isolated worker; Docker for trusted development
    workloads, with stronger isolation required for untrusted workloads
-   **Testing:** `pytest`

### Important team rule

Agree on shared schemas, function signatures, event formats, error
handling and ownership boundaries before implementation. Each member
should build against those contracts and provide mocks where another
member's module is not ready.

------------------------------------------------------------------------

# Member 1 --- Core & Orchestration Layer

## 1. Objective

Build AION's control plane: the subsystem responsible for run lifecycle,
task planning and scheduling, dependency management, coordination,
budget enforcement, policy checks and the backend API.

This member has the highest integration responsibility because the
orchestration layer coordinates the other three subsystems.

## 2. Modules owned

-   Orchestration kernel
-   Task graph and dependency manager
-   Async task scheduler
-   Task and run lifecycle management
-   Agent activation and coordination rules
-   Budget manager
-   Policy and permission engine
-   Event coordination
-   FastAPI routes and SSE endpoints

## 3. Main responsibilities

1.  **Run management:** Create, start, pause, cancel, resume and inspect
    runs.
2.  **Task management:** Create tasks with IDs, dependencies, inputs,
    expected artifacts, acceptance checks, budgets and statuses.
3.  **Dependency resolution:** Ensure a task becomes runnable only when
    its dependencies are satisfied; reject cyclic task graphs.
4.  **Scheduling:** Run independent ready tasks concurrently within
    configured limits.
5.  **Agent activation:** Select the smallest suitable set of agent
    capabilities for each task, using explicit rules initially.
6.  **Budget enforcement:** Track and reserve token, cost, time,
    tool-call and compute budgets before dispatch.
7.  **Policy enforcement:** Authorize or reject proposed actions. Agents
    and tools must not bypass these checks.
8.  **Event coordination:** Persist task changes and publish structured
    events for other modules and the frontend.
9.  **API development:** Expose project, run, task, approval,
    cancellation, resume and event endpoints.
10. **Recovery:** Handle expired leases, bounded retries and
    restart/resume from committed state without blindly repeating side
    effects.

## 4. Suggested folder ownership

``` text
core/
    kernel.py
    scheduler.py
    task_graph.py
    task_manager.py
    run_manager.py
    event_bus.py
    budget_manager.py
    policy_engine.py

api/
    main.py
    routes/
        projects.py
        runs.py
        tasks.py
        approvals.py
        events.py
```

## 5. Expected interfaces

The exact signatures should be finalized with the other members before
coding. The following are proposed starting points:

``` python
async def create_run(request: CreateRunRequest) -> Run:
    ...

async def create_task(task: TaskCreate) -> Task:
    ...

async def schedule_ready_tasks(run_id: str) -> None:
    ...

async def update_task_status(
    task_id: str,
    status: TaskStatus
) -> Task:
    ...

async def reserve_budget(request: BudgetReservation) -> Reservation:
    ...

async def authorize_action(
    action: ProposedAction
) -> AuthorizationResult:
    ...
```

## 6. Deliverables

-   A working run and task lifecycle.
-   A validated task DAG and dependency resolver.
-   An asynchronous scheduler with concurrency limits.
-   Budget reservation and reconciliation.
-   Centralized policy checks.
-   FastAPI endpoints and SSE progress events.
-   Restart/recovery tests and integration tests.

## 7. Ownership boundary

Member 1 owns the decision to schedule work and the centralized
authorization and budget rules. Member 1 does **not** implement the
internals of LLM providers, memory retrieval or sandbox execution. Those
belong to Members 2, 3 and 4 respectively.

------------------------------------------------------------------------

# Member 2 --- Agent & Intelligence Runtime Layer

## 1. Objective

Build the intelligence execution subsystem: the agents, their lifecycle,
model-provider integrations, model routing, structured outputs and
targeted agent communication.

The orchestration kernel assigns work. This subsystem executes the
assigned agent task and returns a structured result.

## 2. Modules owned

-   Agent runtime
-   Agent lifecycle and registry
-   Model adapter interfaces
-   LLM provider integrations
-   Model router
-   Prompt construction and templates
-   Agent mailboxes and messaging
-   Structured response parsing
-   Model-call retries and error handling

## 3. Main responsibilities

1.  **Agent creation:** Instantiate agents with defined roles,
    capabilities, model constraints, tools, memory scope and output
    schemas.
2.  **Agent execution:** Accept an assigned task, assemble the model
    request and return a typed result.
3.  **Model integration:** Implement provider-neutral adapters so
    different LLM providers can be connected consistently.
4.  **Model routing:** Select a suitable model based on task capability,
    complexity, constraints and cost.
5.  **Agent communication:** Support targeted messages and mailboxes
    rather than broadcasting complete conversation histories.
6.  **Structured outputs:** Validate model responses against expected
    schemas and handle malformed responses.
7.  **Tool requests:** Let agents propose tool calls through Member 4's
    gateway; agents must not execute privileged operations directly.
8.  **Lifecycle management:** Initialize, run, pause, resume and
    terminate agents as supported by the runtime.
9.  **Usage reporting:** Return provider usage and model metadata so
    Member 1 can reconcile budgets.
10. **Failure handling:** Apply bounded retries and report errors
    without hiding failed or incomplete work.

## 4. Suggested folder ownership

``` text
runtime/
    agent.py
    agent_manager.py
    agent_lifecycle.py
    agent_registry.py

    models/
        base.py
        openai_adapter.py
        anthropic_adapter.py
        local_adapter.py
        model_router.py

    communication/
        mailbox.py
        messaging.py

    prompts/
        prompt_builder.py
        templates.py
```

Provider adapters should be added only for providers the team intends to
support. The names above are examples of possible adapter modules, not a
requirement to integrate every provider in the first release.

## 5. Expected interfaces

``` python
class AgentRuntime:
    async def execute_task(
        self,
        request: AgentRequest
    ) -> AgentResponse:
        ...

class ModelAdapter:
    async def generate(
        self,
        request: ModelRequest
    ) -> ModelResult:
        ...

class ModelRouter:
    async def select_model(
        self,
        task: Task
    ) -> ModelAdapter:
        ...
```

## 6. Deliverables

-   A working agent runtime.
-   Agent definitions and capability registry.
-   At least one functioning LLM provider adapter and a mock adapter for
    tests.
-   Model selection and routing rules.
-   Typed agent and model responses, including usage metadata.
-   Targeted agent messaging.
-   Tests for provider failures, invalid outputs, retries and
    cancellation.

## 7. Ownership boundary

Member 2 owns model calls and agent-level execution. Member 2 does
**not** own global task scheduling, canonical memory storage or direct
tool execution. The kernel schedules tasks, Member 3 provides context
and memory, and Member 4 executes approved tools.

------------------------------------------------------------------------

# Member 3 --- Memory, Context & Storage Layer

## 1. Objective

Build AION's knowledge infrastructure: persistent memory, evidence and
provenance, retrieval, context construction, token-aware context
management, database access and artifact storage.

This subsystem should make relevant information reusable across tasks
and runs without sending the entire history to every agent.

## 2. Modules owned

-   Memory service
-   Working memory
-   Episodic memory
-   Semantic memory
-   Procedural memory
-   Context engine
-   Retrieval system
-   Context compression and token counting
-   Caching and invalidation
-   Database and repository layer
-   Artifact management and versioning

## 3. Main responsibilities

1.  **Memory storage:** Store authorized observations, findings,
    outcomes and reusable knowledge.
2.  **Memory classification:** Keep working, episodic, semantic and
    procedural memory logically distinct.
3.  **Retrieval:** Retrieve information by exact identifiers, full-text
    search and optionally semantic similarity.
4.  **Provenance:** Record source references, authorship, timestamps,
    verification evidence and status.
5.  **Versioning:** Preserve prior versions and mark claims as
    candidate, verified, disputed, stale or revoked as appropriate.
6.  **Context assembly:** Build task-scoped context from mandatory
    instructions, input references, relevant memories and recent state
    changes.
7.  **Context efficiency:** Limit irrelevant history, offload large
    content to artifacts and provide references or bounded excerpts.
8.  **Token accounting support:** Estimate context size and report
    estimation uncertainty to the caller.
9.  **Artifact management:** Store and retrieve uploaded papers,
    datasets, code, figures, logs and generated reports.
10. **Dependency tracking:** Track relationships between evidence,
    memory claims, tasks, code and results so downstream items can be
    marked stale when upstream evidence changes.
11. **Access isolation:** Enforce project and run scopes on memory and
    artifact reads and writes.

## 4. Suggested folder ownership

``` text
memory/
    memory_service.py
    memory_manager.py
    working_memory.py
    episodic_memory.py
    semantic_memory.py
    procedural_memory.py
    provenance.py
    versioning.py

context/
    context_engine.py
    retrieval.py
    context_builder.py
    compression.py
    token_counter.py
    cache.py

storage/
    database.py
    models.py
    repositories.py
    migrations/

artifacts/
    artifact_manager.py
    manifest.py
    version_store.py
```

## 5. Expected interfaces

``` python
class MemoryBackend:
    async def retrieve(
        self,
        query: MemoryQuery
    ) -> list[MemoryRecord]:
        ...

    async def commit(
        self,
        mutation: MemoryMutation
    ) -> MemoryRecord:
        ...

class ContextStrategy:
    async def assemble(
        self,
        task: Task,
        budget: ContextBudget
    ) -> PromptBundle:
        ...

class ArtifactService:
    async def store(
        self,
        request: ArtifactCreate
    ) -> ArtifactRef:
        ...
```

## 6. Deliverables

-   Database schema and migrations.
-   Memory CRUD and retrieval services.
-   Provenance and version tracking.
-   Context assembly and token estimation.
-   Full-text search and optional semantic retrieval.
-   Versioned artifact storage and manifests.
-   Project-scoped access checks.
-   Tests for retrieval, provenance, stale dependencies and access
    boundaries.

## 7. Ownership boundary

Member 3 owns canonical memory, persistence, context assembly and
artifact storage. Member 3 does **not** decide task scheduling or
execute model calls. Other members use the memory and artifact
interfaces to access information.

------------------------------------------------------------------------

# Member 4 --- Tools, Execution & Validation Layer

## 1. Objective

Build AION's action and execution infrastructure: the controlled gateway
through which agents use tools, run code, interact with approved
environments and validate actual outputs.

This subsystem is essential to the flagship research-paper reproduction
workflow because AION must execute experiments and produce evidence, not
merely describe an implementation.

## 2. Modules owned

-   Tool gateway
-   Tool registry
-   Tool adapters
-   Plugin registry and manifests
-   Execution backend
-   Sandbox manager
-   Workspace and resource limits
-   Domain validator registry
-   Scientific experiment runner
-   Paper-reproduction execution workflow

## 3. Main responsibilities

1.  **Tool registry:** Register tools with their capabilities, schemas,
    permission requirements and health checks.
2.  **Tool gateway:** Receive proposed tool requests, validate schemas
    and pass them through the required authorization checks.
3.  **Tool execution:** Execute approved tool operations and return
    structured results.
4.  **Sandboxing:** Run generated code in isolated workspaces with
    restricted resources and access.
5.  **Resource controls:** Enforce CPU, RAM, disk, time and network
    restrictions.
6.  **Plugin system:** Load compatible, registered plugins with explicit
    permissions and version information.
7.  **Domain validation:** Implement validators for code, numerical
    results, methodology and reproducibility.
8.  **Experiment execution:** Run bounded research experiments and
    collect configurations, logs and metrics.
9.  **Evidence generation:** Return validation outcomes and evidence
    references rather than unsubstantiated success messages.
10. **Artifact integration:** Store outputs through Member 3's artifact
    service and return artifact references.
11. **Failure handling:** Report execution failures, timeouts,
    resource-limit violations and inconclusive validation clearly.

## 4. Suggested folder ownership

``` text
tools/
    tool_gateway.py
    tool_registry.py
    tool_manager.py
    tool_permissions.py

plugins/
    plugin_registry.py
    plugin_loader.py
    plugin_manifest.py

execution/
    execution_engine.py
    sandbox_manager.py
    docker_backend.py
    resource_limits.py
    workspace.py

validators/
    base.py
    code_validator.py
    numerical_validator.py
    reproducibility_validator.py

domains/
    paper_reproduction/
        paper_workflow.py
        experiment_runner.py
        metrics.py
        report_generator.py
```

## 5. Expected interfaces

``` python
class ToolAdapter:
    async def invoke(
        self,
        request: ToolRequest
    ) -> ToolResult:
        ...

class ExecutionBackend:
    async def execute(
        self,
        request: ExecutionRequest
    ) -> ExecutionResult:
        ...

class DomainValidator:
    async def check(
        self,
        artifact: ArtifactRef,
        criteria: Criteria
    ) -> ValidationResult:
        ...
```

## 6. Deliverables

-   Tool and plugin registries.
-   Validated tool gateway.
-   Isolated code execution backend.
-   Resource and network restrictions.
-   Execution logs and structured results.
-   Code and numerical validators.
-   A basic paper-reproduction experiment runner.
-   Tests for unauthorized requests, sandbox restrictions, timeouts and
    validation failures.

## 7. Ownership boundary

Member 4 owns tool execution, sandboxing and domain validation. Member 4
must enforce the permissions supplied by the central policy layer and
must not grant agents additional privileges. Member 4 does not own
global scheduling or canonical artifact persistence.

**Security note:** Docker is suitable for trusted development
demonstrations with appropriate restrictions. Containers alone should
not be treated as a strong security boundary for hostile, untrusted
code. A public or multi-tenant execution service needs hardened
isolation, such as a dedicated VM or microVM backend, before accepting
untrusted workloads.

------------------------------------------------------------------------

# 5. Integration and shared contracts

The four members should agree on the following shared data contracts
before building their integrations.

  -----------------------------------------------------------------------
  Contract                Purpose                 Primary coordination
  ----------------------- ----------------------- -----------------------
  `Task`                  Describes a unit of     M1 + M2
                          work, dependencies and  
                          expected outputs        

  `TaskStatus`            Standard task lifecycle M1 + all
                          states                  

  `AgentRequest`          Sends an assigned task  M1 + M2
                          to an agent             

  `AgentResponse`         Returns structured      M2 + M1
                          agent output and usage  

  `ToolRequest`           Describes a proposed    M2 + M4
                          tool operation          

  `ToolResult`            Returns execution       M4 + M2
                          status, metadata and    
                          output references       

  `MemoryRecord`          Represents a scoped,    M3 + all
                          versioned knowledge     
                          item                    

  `ArtifactRef`           Identifies a stored     M3 + M4
                          file or generated       
                          artifact                

  `ValidationResult`      Returns pass, fail or   M4 + M1
                          inconclusive with       
                          evidence                

  `RunEvent`              Reports run and task    M1 + all
                          state changes           
  -----------------------------------------------------------------------

### Proposed integration interfaces

``` python
# Member 1 -> Member 2
await agent_runtime.execute_task(agent_request)

# Member 2 -> Member 3
await context_engine.assemble(task, context_budget)
await memory_service.retrieve(memory_query)

# Member 2 -> Member 4
await tool_gateway.invoke(tool_request)

# Member 4 -> Member 3
await artifact_service.store(artifact_request)

# Member 4 -> Member 1
await kernel.receive_validation(validation_result)

# Member 1 -> React frontend
GET /runs/{id}/events
```

These are illustrative contracts. The team should finalize request and
response schemas, error types, cancellation behavior and authorization
requirements together.

### Shared rules

-   Use Pydantic models for cross-module request and response contracts.
-   Use stable IDs for runs, tasks, agents, events and artifacts.
-   Use structured status and error fields rather than relying on
    free-text messages.
-   Use asynchronous interfaces for potentially long-running I/O
    operations.
-   Make retries bounded and design side-effecting operations around
    idempotency and reconciliation.
-   Do not allow agents or plugins to bypass the kernel's policy and
    budget checks.
-   Keep large files and logs in artifact storage; pass references and
    bounded previews between modules.
-   Add unit tests to each module and integration tests at subsystem
    boundaries.

------------------------------------------------------------------------

# 6. End-to-end example: Research-paper reproduction

The following illustrates how ownership is distributed when a user asks
AION to reproduce a research paper.

  -----------------------------------------------------------------------
  Step                    Owner                   Operation
  ----------------------- ----------------------- -----------------------
  1                       Member 1                Accepts the request and
                                                  creates a run.

  2                       Member 1                Creates a task graph
                                                  with dependencies and
                                                  budgets.

  3                       Member 2                Activates methodology
                                                  and implementation
                                                  agents.

  4                       Member 3                Retrieves paper
                                                  content, evidence and
                                                  relevant project
                                                  memory.

  5                       Member 2                Agents analyze the
                                                  methodology and
                                                  generate structured
                                                  implementation work.

  6                       Member 4                Executes approved code
                                                  in the isolated
                                                  environment.

  7                       Member 3                Stores code, experiment
                                                  logs and findings as
                                                  versioned artifacts and
                                                  memory records.

  8                       Member 4                Runs numerical and
                                                  reproducibility
                                                  validators.

  9                       Member 1                Updates task states and
                                                  schedules bounded
                                                  repairs if necessary.

  10                      Member 2                Produces the final
                                                  structured explanation
                                                  and result summary.

  11                      Member 1                Exposes progress and
                                                  final status to the
                                                  React frontend.
  -----------------------------------------------------------------------

The final outcome should distinguish reproduced, partially reproduced,
not reproduced and inconclusive results, supported by actual execution
evidence.

------------------------------------------------------------------------

# 7. Development roadmap

The team can work in parallel after agreeing on common contracts.

  -----------------------------------------------------------------------
  Phase                   Work                    Expected outcome
  ----------------------- ----------------------- -----------------------
  **Phase 1 ---           All members agree on    Shared contracts and
  Contracts**             schemas, interfaces,    mock implementations.
                          event formats and       
                          errors.                 

  **Phase 2 ---           Each member builds      Four independently
  Independent             their assigned          testable modules.
  development**           subsystem and unit      
                          tests.                  

  **Phase 3 ---           Connect kernel, agent   One end-to-end task can
  Integration**           runtime, memory/context execute.
                          and tool execution.     

  **Phase 4 --- Flagship  Integrate paper         A working
  workflow**              ingestion,              research-paper
                          implementation,         reproduction workflow.
                          experiments and         
                          validation.             

  **Phase 5 --- Product   Connect React           Complete user-facing
  integration**           dashboard, SSE,         AION application.
                          approvals, budget       
                          display and artifacts.  

  **Phase 6 ---           Test recovery,          Stable release
  Hardening**             security, budgets,      candidate.
                          quality and             
                          performance.            
  -----------------------------------------------------------------------

## Suggested individual development milestones

-   **Member 1:** First milestone --- create and schedule a multi-step
    task graph. Final milestone --- recover and expose a complete run
    through the API.
-   **Member 2:** First milestone --- execute a task using a mock model
    adapter. Final milestone --- run multiple role-based agents with
    model routing and structured communication.
-   **Member 3:** First milestone --- save and retrieve a versioned
    memory record. Final milestone --- provide scoped context with
    provenance and artifact references.
-   **Member 4:** First milestone --- execute a simple approved tool
    request in an isolated environment. Final milestone --- run and
    validate a research experiment with stored evidence.

------------------------------------------------------------------------

# 8. Final responsibility matrix

  -------------------------------------------------------------------------------
  Area               Member 1        Member 2        Member 3        Member 4
  --------------- --------------- --------------- --------------- ---------------
  Task graph          Primary           ---             ---             ---

  Scheduler           Primary           ---             ---             ---

  Run lifecycle       Primary         Support           ---             ---

  Budget              Primary     Usage reporting      Token          Compute
  enforcement                                       estimation       reporting

  Policy engine       Primary       Integrates     Enforces data     Enforces
                                                       scope         execution
                                                                   restrictions

  Agent runtime         ---           Primary         Context          Tool
                                                    integration     integration

  LLM providers         ---           Primary           ---             ---

  Agent            Coordination       Primary           ---             ---
  communication                                                   

  Memory                ---          Consumer         Primary        Consumer

  Context engine        ---          Consumer         Primary           ---

  Database and          ---             ---           Primary       Integration
  artifacts                                                       

  Tool gateway        Policy         Consumer           ---           Primary
                    integration                                   

  Sandbox               ---             ---             ---           Primary

  Plugins             Policy        Agent/model       Storage       Tool/plugin
                    integration     adapters as     adapters as      registry
                                    applicable      applicable    

  Domain            Scheduling     Agent support     Evidence         Primary
  validation        integration                       storage     

  FastAPI and SSE     Primary           ---             ---             ---

  React             Primary API         ---             ---             ---
  integration        ownership                                    
  -------------------------------------------------------------------------------

------------------------------------------------------------------------

# 9. Final implementation principles

1.  **One backend, four subsystems:** Build a modular Python application
    first, not four independently deployed microservices.
2.  **Clear ownership:** Each member owns implementation, tests and
    documentation for their assigned subsystem.
3.  **Shared contracts:** Keep common schemas in a shared package and
    review changes with affected members.
4.  **Centralized control:** Scheduling, budgets and authorization
    remain under the orchestration kernel.
5.  **Controlled execution:** Agents propose operations; the tool
    gateway validates and executes only authorized requests.
6.  **Evidence-based results:** Validation must rely on actual artifacts
    and checks, not agent assertions alone.
7.  **Integration throughout development:** Merge and test small working
    increments rather than waiting until all four modules are finished.
8.  **Performance based on measurement:** Optimize bottlenecks
    identified by profiling; do not add additional languages or
    distributed infrastructure without a demonstrated need.

**Final team structure:**

-   **Member 1:** Controls AION.
-   **Member 2:** Makes AION intelligent.
-   **Member 3:** Gives AION memory and context.
-   **Member 4:** Gives AION execution and verification capabilities.

Together, these four subsystems form the backend foundation of AION.
