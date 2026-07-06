# AGENTS.md — Agent contract for `datapot-analytics-agent`

This file is the **ground-truth contract** for any AI agent (or human) operating in this repo. It is
runtime-agnostic: it works with Claude Code, CrewAI, LangGraph, the OpenAI Agents SDK, or the
Microsoft Agent Framework. Claude Code users: see [CLAUDE.md](CLAUDE.md) for tool/MCP specifics —
it defers to this file for everything else.

---

## 1. Policies & mandatory rules

1. **Spec before action.** Before working a pipeline stage, read its spec in
   [framework/pipeline/](framework/pipeline/) and the owning agent's role spec in
   [framework/fleet/](framework/fleet/).
2. **Standards are non-negotiable.** Every artifact must pass the relevant doc in
   [framework/standards/](framework/standards/). DAX must follow
   [dax-conventions.md](framework/standards/dax-conventions.md); models must follow
   [star-schema-rules.md](framework/standards/star-schema-rules.md); metrics must validate against
   [metric-definition-schema.json](framework/standards/metric-definition-schema.json).
3. **TMDL is canonical.** Semantic models are authored as TMDL and committed. Live (MCP) edits are
   transient until saved back to TMDL. Never hand-edit auto-generated date tables.
4. **Progressive disclosure.** Load a skill's `SKILL.md` only when its trigger matches; load its
   `references/` and `scripts/` only on demand. Keep context lean.
5. **Evaluator gate.** No stage output is "done" until `qa-validator` confirms it passes the
   standards (and, for models, the BPA severity ≥ 3 rules).
6. **Don't fake it.** No mock data, stubbed measures, or skipped validations to "make it pass."
   If blocked, say so and open an issue.
7. **Propose before destroying.** Deleting tables, dropping measures, or schema-altering changes
   require explicit confirmation.

---

## 2. ExecPlan protocol

For any multi-step task (more than ~3 actions, or spanning ≥ 2 pipeline stages), maintain a living
plan before executing:

- **Milestones** — the stages/outputs you'll produce.
- **Progress** — update as each milestone completes.
- **Surprises** — anything that contradicted an assumption.
- **Decision log** — choices made and why (esp. metric definitions, schema shape, visual layout).
- **Retrospective** — what to codify back into `framework/standards/` for next time.

Use the templates in [framework/templates/](framework/templates/) for the artifacts each stage emits.

---

## 3. Project structure guide

| Path | What lives here | When to read it |
|------|-----------------|-----------------|
| [framework/pipeline/](framework/pipeline/) | The 6 stage specs + QA gate | Start of any stage |
| [framework/fleet/](framework/fleet/) | One role spec per agent | When acting *as* that agent |
| [framework/skills/](framework/skills/) | `SKILL.md` skills + references/scripts | When a skill trigger matches |
| [framework/standards/](framework/standards/) | Codified best practices | Before producing any artifact |
| [framework/templates/](framework/templates/) | Artifact templates | When emitting a stage output |
| [domains/](domains/) | Per-domain working folders | When working a specific domain |
| [tooling/validators/](tooling/validators/) | Deterministic PBIR/TMDL checks | Before declaring a stage done |
| [tooling/mcp/](tooling/mcp/) | `powerbi-modeling` MCP setup | When editing a live model |

---

## 4. Operation guide

- **Validate geometry:** `python tooling/validators/check_geometry.py <Report>/definition/pages`
- **Validate bindings:** `python tooling/validators/check_bindings.py <SemanticModel>/definition <Report>/definition/pages`
- **Add a new domain:** copy `domains/_template/` → `domains/<name>/`, open a `new-domain` issue.
- **Add a new agent/skill:** add a role spec in `framework/fleet/`, a `SKILL.md` in
  `framework/skills/<skill>/`, and reference it from the relevant pipeline stage.
- **Commit style:** Conventional Commits (`feat:`, `fix:`, `docs:`, `perf:`, `chore:`).

---

## 5. The fleet (quick reference)

| Agent | Stage | One-line job |
|-------|-------|--------------|
| `orchestrator` | all | Decompose request, route stages, run evaluator loop |
| `domain-analyst` | 1 | MECE logic tree + business-model canvas |
| `metric-architect` | 2 | Driver/metric tree + validated metric catalog |
| `data-profiler` | 3 | Profile sources, map fields to entities, flag quality |
| `data-engineer` | 4 | Clean & transform via `transform-handoff` → skills-for-fabric (dataflows/spark/medallion) |
| `model-engineer` | 5 | Build semantic model via `model-handoff` → skills-for-fabric `semantic-model-authoring` |
| `report-designer` | 6 | Build report via `report-handoff` → skills-for-fabric `powerbi-report-planning` |
| `qa-validator` | × | Enforce standards + BPA; pass/fail gate |

**Delegation rule (stages 4-6):** Stages 1-3 are authored in this repo (the consulting layer).
Stages 4-6 are DELEGATED to skills-for-fabric via a validated `analytics-brief.yaml` (see
[framework/standards/analytics-brief-schema.json](framework/standards/analytics-brief-schema.json)
and [docs/integration-skills-for-fabric.md](docs/integration-skills-for-fabric.md)). If the brief
does not validate, do not hand off. Never author TMDL/DAX/PBIR by hand when the execution skills are available.

Full specs in [framework/fleet/](framework/fleet/).
