---
name: task-lifecycle
description: Manage substantial software, research, planning or workspace work with one bounded task packet, approved execution and evidence-based closeout. Use for file-changing or multi-step outcomes.
---

# Task lifecycle

The driver owns one Codex chat and one project-local task packet. Core authority/data rules live in the nearest AGENTS.md; do not repeat them in every plan.

## Route and size

Read the relevant `/Users/laraib.siddiqui/pers/docs/harness/projects/<id>.json`, nearest instructions and necessary source evidence. Profiles are routing hints, not permission or current runtime proof. Simple factual answers need no packet. For substantial/file-changing work use [the packet template](assets/task-packet-template.md); keep a small fix compact and link a spec only when complexity warrants it.

Route the main task and any delegated slices using [model routing](../../../docs/harness/model-routing.md). For independent, bounded slices, prefer a subagent on the cheapest suitable available model with low reasoning when the host supports a per-agent override and delegation is likely to save total usage. Keep sequential or small tasks with the driver. Record the driver model, delegated roles/model tiers, and escalation trigger in substantial packets. Model availability and overrides depend on the host; do not claim savings without comparing actual usage.

## Plan and execute

Record outcome, bounded paths, material assumptions, acceptance, checks, named external actions, stop/rollback conditions and the next step. Ask only questions that change scope or correctness. Present the plan and obtain approval; respect authorization already given in the conversation. A request for a planning artifact authorizes writing that artifact, not executing its proposal.

After approval, finish named actions without repeated approval loops. A new consequential action or data/provider destination requires an amendment. For software practices load `engineering-workflow` only when applicable. Delegate only disjoint, bounded slices; do not use subagents for sequential steps or parallel review of tiny changes. The driver integrates and verifies every delegated result.

Use explicit states: `proposed`, `approved`, `executing`, `verifying`, `complete`, or `blocked`. Record an activation gate or partial result honestly. On restart, read the approved action list and reconcile existing effects before retries; do not infer a failed external action had no effect.

## Verify and close

Load only the matching reference: [software](references/software.md), [research](references/research.md), [planning](references/planning.md), or [workspace support](references/workspace-support.md). Run only authorized, relevant checks. Record actual results, source dates, changed paths, remaining risks and next actions. Keep chat concise; link detailed evidence.

Task packets own progress. Project knowledge owns durable rationale. Agentmemory may receive only profile-approved summaries under `/Users/laraib.siddiqui/pers/docs/harness/policies/memory.md`; never silently update native memory. Outages fall back to source documents.
