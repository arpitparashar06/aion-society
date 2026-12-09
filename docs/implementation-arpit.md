# Arpit · Core, orchestration and backend API

Advance independently when your local gate passes. Use contract fixtures for partner services that are still in development. Record the fixture and observed result. The team meets after Phases 3 and 6 for the joint exercises in [technical.md](technical.md).

## Phase 1 · Freeze the kernel boundary

**Prerequisites.** Read the release brief and shared contracts for your subsystem.

**Build.** Define task and run states, action-scoped approvals, event sequences and budget reservations. Publish FastAPI examples and injectable ports.

**Local test.** Round-trip task and event IDs through consumer fixtures and decode a denied action.

**Local gate.** The same IDs survive dispatch and replay. Each consumer fixture decodes the rejection.

## Phase 2 · Build durable scheduling

**Prerequisites.** Your Phase 1 local gate passed.

**Build.** Validate DAGs, lease ready work, cap parallelism and reserve resources transactionally. Commit transitions and outbox records together.

**Local test.** Run a fork/join graph against a mock repository and restart the scheduler.

**Local gate.** Cycle rejected, join waits for both parents, restart preserves committed work and simultaneous reservations cannot overspend.

## Phase 3 · Admit real actions

**Prerequisites.** Your Phase 2 local gate passed.

**Build.** Bind execution permission to project, action, version and expiry. Reconcile usage, cancellation and uncertain effects.

**Local test.** Replay one coding operation against a counting worker stub.

**Local gate.** One authorized effect and one charge are recorded. Expired approvals and exhausted budgets start zero workers.

## Team integration after Phase 3

Wait until all four backend owners close Phase 3. Run the shared coding, restart and denial exercises in [technical.md](technical.md). Start Phase 4 once the joint evidence passes.

## Phase 4 · Coordinate paper reproduction

**Prerequisites.** Team integration after Phase 3 passed.

**Build.** Schedule ingestion, contract approval, implementation, smoke run, experiment, independent verification and bounded repairs.

**Local test.** Inject an unapproved assumption, failed criterion and stale evidence event.

**Local gate.** Approval blocks compute until granted. Repair exhaustion leaves evidence and a truthful terminal reason.

## Phase 5 · Deliver the API to the frontend member

**Prerequisites.** Your Phase 4 local gate passed.

**Build.** Publish OpenAPI, upload and export routes, snapshots, task statuses, budget and approval payloads, SSE replay and lifecycle actions.

**Local test.** Use an API test client to reconnect, pause, resume, cancel and request a foreign artifact.

**Local gate.** Client rebuilds the same final state from snapshot plus replay. Denied cross-project reads expose no artifact bytes.

## Phase 6 · Qualify recovery and budgets

**Prerequisites.** Your Phase 5 local gate passed.

**Build.** Prepare the two-profile benchmark aggregator using runtime usage fixtures. Record limits, failures and operating instructions.

**Local test.** Simulate a lost acknowledgement after a committed effect and reconcile reservations from recorded usage.

**Local gate.** No duplicate committed effect, no new dispatch past limits and both baseline comparisons include failed runs.

## Team integration after Phase 6

Once all four backend owners close Phase 6, run the flagship, client handoff and release exercises in [technical.md](technical.md). Record the results together before release.
