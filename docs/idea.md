# AION Society · release brief

Trace a request in the [project data flow](flow.md) and record contributor choices in the [decision log](decisions.md).

A researcher gives AION a paper, a claim worth checking, authorized inputs and a spending limit. AION turns that request into a reviewable plan, coordinates the people or agents needed for each step, runs a bounded experiment and delivers evidence the researcher can inspect and rerun. A credible result can be a measured mismatch or an explicit account of missing evidence.

## The broader idea

AION is a reusable environment for evidence-backed agent work. A profile describes which capabilities, tools, memories, checks and budgets a domain needs. A shared kernel schedules dependent tasks, records decisions and asks for approval when necessary. Agents receive the evidence relevant to their assignment. If a source changes, the system traces which results depend on it and rechecks those results. The original simulated society is one possible profile. Paper reproduction gives the platform a concrete first customer and test of usefulness.

## What ships this time

| User action | Observable result |
|---|---|
| Create a local project, choose a profile and upload inputs | Inputs receive scoped version references. The user can set budget, allowed actions and reproduction mode. |
| Select a claim from one accessible, CPU-friendly paper | A source-linked contract records the metric, split, parameters, assumptions, tolerance and required evidence. The user approves material assumptions before execution. |
| Start and supervise the run | A dashboard shows dependencies, active work, approvals, remaining budget and failures. A user can pause, resume or cancel. |
| Inspect the experiment | The worker produces real measurements. An independent check compares them with the approved contract. The report distinguishes reproduced, partially reproduced, not reproduced and inconclusive outcomes. |
| Export and rerun | A bundle contains source locators, code, dependency lock, commands, configuration, seeds, dataset fingerprints, logs, figures, comparisons and deviations. |
| Select the small coding profile | The same kernel turns a bounded coding request into an artifact, runs fixture tests and returns evidence. Switching profiles requires configuration alone. |

## Release boundary

Plan for a single-node, trusted-team demonstration with one real model adapter plus a deterministic test adapter. Support one end-to-end paper and one coding fixture. Accept additional papers as inputs while reporting missing data, unreadable methods and compute limits explicitly. Public execution of untrusted code, distributed workers, GPU orchestration, learned routing, vector infrastructure, a plugin marketplace and a full society simulation belong to later releases.

## What counts as delivery

From a fresh project a teammate can complete both workflows, recover an interrupted run, inspect a rejected action and rerun an exported experiment. Record matched-budget quality and matched-quality cost against single-agent and fixed-team baselines. The proposed 25% token saving is a measurement target. Publish observed values and failures even when savings fall short.

The [technical plan](technical.md) defines interfaces and shared checkpoints. The source vision and responsibility matrix are in [the architecture](architecture.md) and [the team division](AION_Backend_Team_Division.md).
