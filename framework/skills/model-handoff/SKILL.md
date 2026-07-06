---
name: model-handoff
description: >-
  Delegate semantic-model + DAX construction to the skills-for-fabric
  `semantic-model-authoring` skill. Use at Stage 4, once an approved
  analytics-brief (Stage 1-3 output) exists and the star schema + metric catalog
  are locked. This skill does NOT author TMDL or DAX itself — it maps the
  analytics-brief onto the execution skill's inputs, invokes it, and gates the
  result against our standards. Triggers: "build the semantic model",
  "author the measures", "turn the metric catalog into TMDL".
---

# Model Handoff — Stage 4 delegator

> **Design principle:** we do **not** rebuild semantic-model/DAX authoring.
> Microsoft's `semantic-model-authoring` is deeper and actively maintained.
> Our job is the *consulting layer above it*: hand over a clean, validated brief
> and enforce our standards on the output. This skill replaces the former
> `dax-authoring` skill.

## When to use

At Stage 4, after Stage 3 has emitted an `analytics-brief.yaml` that validates
against [analytics-brief-schema.json](../../standards/analytics-brief-schema.json).
Use this to produce a TMDL star schema + measures for the report.

## Prerequisites

- A valid `analytics-brief.yaml` (see [Done-when] of `data-profiling`).
- The `skills-for-fabric` execution layer is available (git submodule at
  `vendor/skills-for-fabric/` or a sibling clone). See
  [docs/integration-skills-for-fabric.md](../../../docs/integration-skills-for-fabric.md).

## Instructions

1. **Load + validate the brief.** Read `analytics-brief.yaml`; confirm it
   validates against `analytics-brief-schema.json`. If it does not, STOP and
   return to the owning consulting stage — never hand off an invalid brief.
2. **Map the brief onto the execution skill's inputs** (see the mapping table in
   [docs/integration-skills-for-fabric.md](../../../docs/integration-skills-for-fabric.md)):
   - `source_model.facts` / `dimensions` / `relationships` → tables + relationships to author.
   - `source_model.grain` → fact grain and star-schema shape.
   - `metrics[]` → measures to create (each carries `formula`, `format_string`,
     `category`→`displayFolder`, `definition`→`description`).
   - `locale.currency_format` / `number_format` → measure `format_string`
     defaults where a metric does not override.
3. **Invoke** `vendor/skills-for-fabric/skills/semantic-model-authoring/SKILL.md`
   with the *create* workflow. Let it own TMDL mechanics, the modeling MCP /
   `az rest` tool selection, and DAX performance patterns. Do not hand-author
   TMDL yourself.
4. **Enforce our overlay standards** (things the brief guarantees that the
   execution skill will not re-check):
   - Every metric in `metrics[]` exists as an explicit measure — no implicit
     aggregation, fact columns hidden.
   - Bilingual display names, if `locale.bilingual: true`.
   - Naming per [naming-conventions.md](../../standards/naming-conventions.md).
5. **Gate.** Run the execution layer's own checks (BPA severity >= 3, and
   `check_bindings.py`). Only then mark Stage 4 done.

## Done-when

- TMDL model exists and opens; star schema matches `source_model`.
- Every metric in the brief is an explicit, formatted measure (100% coverage).
- No BPA rule of severity >= 3 fires (delegated to the execution skill's gate).
- `qa-validator` confirms the model against our standards.

## Resources

- Contract: [analytics-brief-schema.json](../../standards/analytics-brief-schema.json)
- Execution skill: `vendor/skills-for-fabric/skills/semantic-model-authoring/SKILL.md`
- Integration + mapping: [docs/integration-skills-for-fabric.md](../../../docs/integration-skills-for-fabric.md)
- Our standards: [star-schema-rules.md](../../standards/star-schema-rules.md),
  [dax-conventions.md](../../standards/dax-conventions.md),
  [naming-conventions.md](../../standards/naming-conventions.md)
