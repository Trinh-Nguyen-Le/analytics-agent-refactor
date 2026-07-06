---
name: transform-handoff
description: >-
  Clean & transform the raw data before modeling, by delegating to the
  skills-for-fabric data-engineering skills (`dataflows-authoring-cli` for Power
  Query, `spark-authoring-cli`, or `e2e-medallion-architecture` for a full
  Bronze→Silver→Gold pipeline). Use at Stage 4, after `data-profiling` has raised
  quality flags and before `model-handoff`. This skill does NOT write M/Spark
  itself — it turns the profiler's quality flags into a transform plan, invokes
  the execution skill, and records what was done. Triggers: "clean the data",
  "transform the source", "fix the data quality issues", "build the Gold table".
---

# Transform Handoff — Stage 4 (clean & transform) delegator

> **Design principle:** we do **not** rebuild data cleaning/ETL. Microsoft's
> `dataflows-authoring-cli` (Power Query M) and `e2e-medallion-architecture`
> already own that. Our job is to decide *what* must be cleaned (from the
> profiler's findings) and delegate the *how*. Collect/ingest is intentionally
> out of scope — this stage assumes the raw data already exists.

## When to use

At Stage 4, after `data-profiling` emitted `source_model` (including
`quality_flags`) into `analytics-brief.yaml`, and before `model-handoff`. Use it
whenever the profiler raised any `ERR`/`WARN` flag, or the raw grain does not yet
match `source_model.grain`.

If profiling raised **no** issues and the raw data is already model-ready, this
stage may be skipped — record that decision in the brief (`transforms: []`).

## Instructions

1. **Load + validate the brief** against
   [analytics-brief-schema.json](../../standards/analytics-brief-schema.json).
   Read `source_model.quality_flags` — these are the issues to fix.
2. **Build a transform plan.** For each flag (and any grain mismatch), decide the
   fix: trim/normalize, cast types, dedupe on keys, filter test/orphan rows,
   conform dimensions, derive the modelling grain. Do **not** write M/Spark yet.
3. **Pick the execution skill** and delegate (do not hand-author transforms):
   - Low-code / tabular cleaning → `dataflows-authoring-cli` (Power Query M).
   - Large-scale / notebook logic → `spark-authoring-cli`.
   - Full Bronze→Silver→Gold layering → `e2e-medallion-architecture`.
   Prefer the lightest tool that resolves the flags.
4. **Run the delegated transform** to produce clean, model-ready output (e.g. a
   Gold lakehouse table or a cleaned CSV/dataflow).
5. **Record what was done** — write a `transforms:` entry per action into the
   brief (`target`, `action`, `resolves_flag`, `tool`, `output`) so the run is
   reproducible. Update `source_model.facts[].source` (and grain, if changed) to
   point at the cleaned output so `model-handoff` builds on clean data.

## Done-when

- Every `ERR`-severity `quality_flag` is resolved (or explicitly waived with a
  reason in the brief).
- The cleaned data matches `source_model.grain` and the declared keys.
- A `transforms:` entry exists for each fix (reproducible).
- `source_model` now points at the cleaned/Gold output, ready for Stage 5
  (`model-handoff`).

## Resources

- Contract: [analytics-brief-schema.json](../../standards/analytics-brief-schema.json)
  (`transforms` + `source_model.quality_flags`)
- Execution skills:
  `vendor/skills-for-fabric/skills/dataflows-authoring-cli/SKILL.md`,
  `vendor/skills-for-fabric/skills/spark-authoring-cli/SKILL.md`,
  `vendor/skills-for-fabric/skills/e2e-medallion-architecture/SKILL.md`
- Integration + mapping: [docs/integration-skills-for-fabric.md](../../../docs/integration-skills-for-fabric.md)
- Upstream: [data-profiling](../data-profiling/SKILL.md) (raises the flags this stage fixes)
