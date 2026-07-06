# Pipeline

The analytics product is built in **six sequential stages**, each owned by a specialist agent and
each gated by the QA/evaluator before the next stage starts. The `orchestrator` runs the loop.
Stages 1-3 are authored in this repo (the consulting layer); stages 4-6 are thin **delegators**
that validate the [analytics-brief](../standards/analytics-brief-schema.json) and hand execution to
Microsoft's `skills-for-fabric` (see [docs/integration-skills-for-fabric.md](../../docs/integration-skills-for-fabric.md)).

```
1 Domain Analysis → 2 Metric Definition → 3 Data Profiling → 4 Clean & Transform → 5 Semantic Model → 6 Report & Visual
   └──────── consulting layer (authored here) ────────┘   └────────── delegators → skills-for-fabric ──────────┘
                              QA / Evaluator gate runs after every stage
```

| # | Stage | Owner agent(s) | Input | Output | Gate |
|---|-------|----------------|-------|--------|------|
| 1 | [Domain Analysis](01-domain-analysis.md) | `domain-analyst` | Business question, context | Logic/issue tree, business-model canvas | MECE check |
| 2 | [Metric Definition](02-metric-definition.md) | `metric-architect` | Logic tree | Metric tree + metric catalog (schema-valid) | Schema valid + MECE drivers |
| 3 | [Data Profiling](03-data-profiling.md) | `data-profiler` | Source data, metric catalog | Data profile, field→entity map, quality flags | Coverage of catalog inputs |
| 4 | Clean & Transform *(via `transform-handoff`)* | `data-engineer` → skills-for-fabric | Profile + quality flags | Cleaned/Gold data + transforms log | ERR flags resolved; grain matches |
| 5 | Semantic Model *(via `model-handoff`)* | `model-engineer` → skills-for-fabric | analytics-brief (metrics + source_model) | TMDL star schema + measures | Star-schema rules + BPA ≥3 clean |
| 6 | Report & Visual *(via `report-handoff`)* | `report-designer` → skills-for-fabric | analytics-brief (narrative + metrics) | PBIR pages, visuals, theme | Geometry + binding validators clean |

*Reference specs for what stages 5-6 produce (retained from Phase 0): [04-semantic-model-dax.md](04-semantic-model-dax.md), [05-report-visual.md](05-report-visual.md).*

## The QA / evaluator gate

After each stage, `qa-validator` checks the output against the relevant
[standards](../standards/) and, for stage 4, runs the
[BPA quality gate](../standards/tabular-editor-bpa-rules.md). On failure it returns specific,
actionable findings and the stage loops (evaluator-optimizer pattern). A stage is **done** only when
the gate passes.

## Design pattern

This mirrors Anthropic's *Building Effective Agents* canonical patterns:

- **Prompt chaining** — the 6 stages are a chain with programmatic gates between them.
- **Orchestrator-workers** — the orchestrator decomposes and delegates each stage.
- **Evaluator-optimizer** — generator (e.g., a `*-handoff` skill) + critic (`qa-validator`) loop.
- **Parallelization** — stage 3 can profile N source tables concurrently.

Each stage spec below documents: **Trigger · Inputs · Steps · Output artifact · Standards · Done-when.**
