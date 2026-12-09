# Ansh · Agents, model routing and communication

Advance independently when your local gate passes. Use contract fixtures for partner services that are still in development. Record the fixture and observed result. The team meets after Phases 3 and 6 for the joint exercises in [technical.md](technical.md).

## Phase 1 · Define agent and model contracts

**Prerequisites.** Read the release brief and shared contracts for your subsystem.

**Build.** Declare role capabilities, model constraints, memory scope, tool proposals and structured output schemas. Implement a deterministic adapter fixture.

**Local test.** Decode a sample task and context bundle and serialize a tool proposal.

**Local gate.** Valid responses carry model identity and usage. Malformed output returns a typed failure.

## Phase 2 · Build the agent runtime

**Prerequisites.** Your Phase 1 local gate passed.

**Build.** Implement role registry, lifecycle, capability routing, targeted mailboxes and cancellation. Connect one native provider adapter with configurable credentials.

**Local test.** Inject malformed JSON, throttling, unknown usage and cancellation into a two-task sequence.

**Local gate.** Retries respect the shared attempt limit. Only the intended agent receives each message and all attempts report usage state.

## Phase 3 · Connect context and actions

**Prerequisites.** Your Phase 2 local gate passed.

**Build.** Assemble each call from scoped evidence and deltas. Propose tools through the gateway and consume artifact references. Record model/config versions.

**Local test.** Switch adapters by configuration, capture one live structured response and exercise a denied tool fixture.

**Local gate.** Both adapters run through the same kernel interface. Denied tools yield no fabricated outputs. The response carries usage in the kernel’s ledger format.

## Team integration after Phase 3

Wait until all four backend owners close Phase 3. Run the shared coding, restart and denial exercises in [technical.md](technical.md). Start Phase 4 once the joint evidence passes.

## Phase 4 · Implement paper roles

**Prerequisites.** Team integration after Phase 3 passed.

**Build.** Define methodology extraction, implementation and independent review roles. Preserve exact citations and distinguish inferred assumptions. Generate report narrative from measured evidence.

**Local test.** Generate a report from a contract fixture with a seeded metric mismatch.

**Local gate.** The reviewer flags the mismatch and the report identifies its metric, tolerance, source and evidence file.

## Phase 5 · Expose runtime progress

**Prerequisites.** Your Phase 4 local gate passed.

**Build.** Emit concise role, model, call state, usage and error summaries for Arpit’s API. Redact secrets and private reasoning.

**Local test.** Inspect progress payloads for active work, unknown usage and provider failure.

**Local gate.** Client fixtures distinguish estimated and actual usage, identify failed roles and contain no credentials.

## Phase 6 · Measure quality and cost

**Prerequisites.** Your Phase 5 local gate passed.

**Build.** Prepare and exercise the harness for repeated matched-input evaluations using single-agent, fixed-team and selective activation modes. Include routing, repair and review overhead.

**Local test.** Calculate both baseline comparisons from recorded call and quality fixtures.

**Local gate.** Report per-profile tokens, costs, latency, quality and failures with model IDs and run IDs. Mark unknown costs explicitly.

## Team integration after Phase 6

Once all four backend owners close Phase 6, run the flagship, client handoff and release exercises in [technical.md](technical.md). Record the results together before release.
