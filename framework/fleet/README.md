# Fleet

One spec per agent. Each spec describes the agent's **job, inputs, outputs, tools, standards, and
failure modes** so it can be run by any agent runtime (Claude Code, CrewAI, LangGraph, MAF).

| Agent | Stage | Job |
|-------|-------|-----|
| [orchestrator](orchestrator.md) | all | Decompose request, route stages, run the evaluator loop |
| [domain-analyst](domain-analyst.md) | 1 | MECE logic tree + business-model canvas |
| [metric-architect](metric-architect.md) | 2 | Driver/metric tree + validated metric catalog |
| [data-profiler](data-profiler.md) | 3 | Profile sources, map fields to entities, flag quality |
| [data-engineer](data-engineer.md) | 4 | Clean & transform (delegates to skills-for-fabric dataflows/spark/medallion) |
| [model-engineer](model-engineer.md) | 5 | Build semantic model (delegates to skills-for-fabric semantic-model-authoring) |
| [report-designer](report-designer.md) | 6 | Build report (delegates to skills-for-fabric powerbi-report-planning) |
| [qa-validator](qa-validator.md) | × | Enforce standards + BPA; pass/fail gate |

## Topology

`orchestrator` is the supervisor. It decomposes a request, dispatches to the stage worker(s), and
after each stage invokes `qa-validator`. If the gate fails, the worker iterates
(evaluator-optimizer). Workers never skip the gate. See [../../docs/architecture.md](../../docs/architecture.md).

## Role-spec format

Each file follows: **Mission · Inputs · Outputs · Tools · Standards it enforces · Hand-off ·
Failure modes.**
