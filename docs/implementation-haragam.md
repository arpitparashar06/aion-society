# Haragam · Tool gateway, isolated execution and validation

Advance independently when your local gate passes. Use contract fixtures for partner services that are still in development. Record the fixture and observed result. The team meets after Phases 3 and 6 for the joint exercises in [technical.md](technical.md).

## Phase 1 · Define execution evidence

**Gate evidence.** Passed on 2026-12-12. `python -m pytest -q tests/test_execution_contracts.py` accepted the scoped proposal and returned distinct invalid_schema, denied and incompatible_plugin failures. One test passed.

**Prerequisites.** Read the release brief and shared contracts for your subsystem.

**Build.** Specify manifest schema, capabilities, typed tool requests/results, resource accounting, validator outcomes and operation keys.

**Local test.** Parse a sample proposal, grant and artifact reference without launching the worker.

**Local gate.** Invalid schema, missing grant and incompatible plugin each produce distinguishable failures.

## Phase 2 · Build the restricted worker

**Gate evidence.** Passed on 2026-12-12. Four live Docker cases in `python -m pytest -p no:cacheprovider -q tests/test_worker.py` verified non-root execution, read-only root, loopback-only networking, cgroup limits, tmpfs exhaustion, bounded log capture, exit 7 and timeout exit 137. Container lookup after every case was empty.

**Prerequisites.** Your Phase 1 local gate passed.

**Build.** Register versioned trusted plugins, validate startup health, launch non-root isolated workspaces with time, network, disk, CPU and memory limits. Capture bounded logs.

**Local test.** Execute a reviewed smoke command against a test artifact sink and exercise worker limits.

**Local gate.** Timeout cleans up the worker, prohibited access fails and actual exit status, logs and resource usage are recorded.

## Phase 3 · Ship the coding profile

**Gate evidence.** Passed on 2026-12-12. The live coding fixture produced the expected two-record result. Denial launched zero executions. Reopening the SQLite file and retrying returned the identical receipt with a single worker invocation overall. The [paper protocol](../profiles/paper/protocol.md) pins the source, scoped input and exact tolerance. Its input test passed. Recheck with `python -m pytest -p no:cacheprovider -q tests` using a running Linux Docker engine and a local alpine:latest image.

**Prerequisites.** Your Phase 2 local gate passed.

**Build.** Declare roles, allowed tools, budgets, task graph and code checks. Persist operation receipts for replay. Select paper, claim, accessible data and tolerance using scoped input fixtures.

**Local test.** Execute approved, denied and replayed versions of the same coding operation using policy fixtures.

**Local gate.** Tests validate the expected artifact, denial starts zero workers and replay returns the original receipt. Paper inputs and protocol are recorded.

## Team integration after Phase 3

Wait until all four backend owners close Phase 3. Run the shared coding, restart and denial exercises in [technical.md](technical.md). Start Phase 4 once the joint evidence passes.

## Phase 4 · Run and validate the paper

**Prerequisites.** Team integration after Phase 3 passed.

**Build.** Implement paper profile, seeded smoke and experiment runs, environment pinning, comparison logic and bundle assembly. Record independent versus artifact-assisted mode.

**Local test.** Compare measured and published values and exercise mismatch and missing-evidence fixtures.

**Local gate.** Bundle reruns on a clean worker. All required claims passing yields reproduced, mixed verified outcomes yield partial, decisive failure with no passing claims yields not reproduced, insufficient evidence yields inconclusive. Explain mixed or incomplete coverage per claim.

## Phase 5 · Expose experiment results

**Prerequisites.** Your Phase 4 local gate passed.

**Build.** Provide bounded log previews, validator evidence, result summaries and export manifests to Arpit. Include every command, seed, dependency and input fingerprint needed to rerun.

**Local test.** Resolve a failed criterion to the export entry and compare preview values with file contents.

**Local gate.** Displayed metric and tolerance match the file in the downloaded bundle. Export contains no worker secrets.

## Phase 6 · Qualify isolation and reproducibility

**Prerequisites.** Your Phase 5 local gate passed.

**Build.** Exercise interrupted effects, worker cleanup, plugin incompatibility, resource exhaustion and denied permissions. Run numerical and code rubrics for both baselines.

**Local test.** Recover a lost acknowledgement and rerun exported instructions in a clean worker.

**Local gate.** A single operation receipt survives recovery. Rerun meets declared reproducibility bounds or records a discrepancy. Every reported score links to actual output.

## Team integration after Phase 6

Once all four backend owners close Phase 6, run the flagship, client handoff and release exercises in [technical.md](technical.md). Record the results together before release.
