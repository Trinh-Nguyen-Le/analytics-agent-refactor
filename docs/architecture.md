# Architecture

How the analytics agent fleet is wired. Runtime-agnostic — the same specs run under Claude Code,
CrewAI, LangGraph, the OpenAI Agents SDK, or the Microsoft Agent Framework.

## Topology — orchestrator-workers + evaluator-optimizer

```
                         ┌──────────────────┐
            request ───▶ │   ORCHESTRATOR   │  decompose · route · loop
                         └───────┬──────────┘
        ┌───────────┬───────────┬───────────┬───────────┬───────────┐
        ▼           ▼           ▼           ▼           ▼           ▼
   domain-     metric-     data-       data-       model-      report-
   analyst     architect   profiler    engineer    engineer    designer
    (1)         (2)         (3)         (4)*        (5)*        (6)*
        │           │           │           │           │           │
        └───────────┴───────► qa-validator (gate) ◄─────┴───────────┘
                       pass → next stage · fail → iterate
      * stages 4-6 delegate to skills-for-fabric via the analytics-brief
```

- **Orchestrator-workers** (Anthropic): the orchestrator decomposes a request and delegates each of
  the six stages to its specialist worker(s); stages 4-6 delegate execution to skills-for-fabric.
- **Prompt chaining**: stages run in order with a programmatic gate between each.
- **Evaluator-optimizer**: each worker pairs with `qa-validator`; failed gates loop the worker with
  specific findings (especially DAX ↔ BPA).
- **Parallelization**: stage 3 may profile N source tables concurrently.

## Shared state

A typed "work bag" passes between stages:

| Produced by | Key artifact | Consumed by |
|-------------|--------------|-------------|
| domain-analyst | logic tree + canvas | metric-architect |
| metric-architect | metric tree + catalog (+ data deps) | data-profiler |
| data-profiler | data profile + field→entity map + quality flags | data-engineer |
| data-engineer | cleaned/Gold data + transforms log (→ analytics-brief) | model-engineer |
| model-engineer | TMDL star schema + measures | report-designer |
| report-designer | PBIR report | (delivered) |
| qa-validator | pass/fail + findings | the failing worker |

The shared work bag is carried by the validated `analytics-brief.yaml` for stages 4-6.

## Standards as the control plane

Agents don't carry best practices in prompts — they **load standards on demand**
([framework/standards/](../framework/standards/)) via progressive-disclosure skills. This keeps
context small and makes the rules diff-reviewable and independently updatable.

## Quality gates

| Gate | Mechanism |
|------|-----------|
| Metric schema | JSON Schema validation |
| Star schema | review + BPA topology rules |
| DAX | SQLBI 10 + BPA severity ≥ 3 block |
| Report | `check_geometry.py` + `check_bindings.py` |

## Why framework-agnostic Markdown (for now)

Phase 0 ships portable specs (Markdown/YAML/`SKILL.md`) rather than a single hard-coded runtime, so
the fleet can be driven by whichever agent platform the team standardizes on. Wiring a concrete
runtime (LangGraph or CrewAI) is a tracked follow-up — see [roadmap.md](roadmap.md).
